"""
ML-Based Detector using LSTM Autoencoder

Detects anomalies by measuring reconstruction error.
Logs that can't be reconstructed well are flagged as anomalies.
"""

import os
import sys
import numpy as np

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from detectors.base import BaseDetector, DetectionResult

# TensorFlow imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Suppress TF warnings
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


class FeatureExtractor:
    """
    Extracts numeric features from logs for the LSTM model.
    """
    
    def __init__(self, sequence_length: int = 10):
        self.sequence_length = sequence_length
        self.feature_buffer = []
    
    def extract_features(self, log_data: dict) -> np.ndarray:
        """
        Extract features from a single log.
        
        Features:
        - Log length (normalized)
        - Template ID (normalized)
        - Character diversity (unique chars / total chars)
        """
        raw_log = log_data.get('raw_log', '')
        template_id = log_data.get('template_id', 0)
        
        # Feature 1: Normalized log length (0-1, assuming max 500 chars)
        log_length = min(len(raw_log) / 500.0, 1.0)
        
        # Feature 2: Normalized template ID (0-1, assuming max 100 templates)
        norm_template = min(template_id / 100.0, 1.0)
        
        # Feature 3: Character diversity
        unique_chars = len(set(raw_log)) if raw_log else 0
        char_diversity = unique_chars / max(len(raw_log), 1)
        
        # Feature 4: Digit ratio
        digit_count = sum(c.isdigit() for c in raw_log)
        digit_ratio = digit_count / max(len(raw_log), 1)
        
        # Feature 5: Uppercase ratio
        upper_count = sum(c.isupper() for c in raw_log)
        upper_ratio = upper_count / max(len(raw_log), 1)
        
        return np.array([log_length, norm_template, char_diversity, digit_ratio, upper_ratio])
    
    def add_to_buffer(self, features: np.ndarray):
        """Add features to buffer for sequence creation."""
        self.feature_buffer.append(features)
        if len(self.feature_buffer) > self.sequence_length:
            self.feature_buffer.pop(0)
    
    def get_sequence(self) -> np.ndarray:
        """Get current sequence for model input."""
        if len(self.feature_buffer) < self.sequence_length:
            # Pad with zeros if not enough data
            padding = [np.zeros(5) for _ in range(self.sequence_length - len(self.feature_buffer))]
            sequence = padding + self.feature_buffer
        else:
            sequence = self.feature_buffer[-self.sequence_length:]
        return np.array(sequence)


def create_autoencoder(sequence_length: int = 10, n_features: int = 5, latent_dim: int = 16):
    """
    Create LSTM Autoencoder model.
    
    Architecture:
    Input -> LSTM Encoder -> Latent Space -> LSTM Decoder -> Output
    """
    # Encoder
    inputs = keras.Input(shape=(sequence_length, n_features))
    encoded = layers.LSTM(32, activation='relu', return_sequences=True)(inputs)
    encoded = layers.LSTM(latent_dim, activation='relu', return_sequences=False)(encoded)
    
    # Latent space
    latent = layers.RepeatVector(sequence_length)(encoded)
    
    # Decoder
    decoded = layers.LSTM(latent_dim, activation='relu', return_sequences=True)(latent)
    decoded = layers.LSTM(32, activation='relu', return_sequences=True)(decoded)
    outputs = layers.TimeDistributed(layers.Dense(n_features))(decoded)
    
    model = keras.Model(inputs, outputs)
    model.compile(optimizer='adam', loss='mse')
    
    return model


class MLDetector(BaseDetector):
    """
    ML-Based detector using LSTM Autoencoder.
    
    Detects anomalies based on reconstruction error.
    """
    
    def __init__(self, model_path: str = None, threshold: float = 0.1,
                 sequence_length: int = 10):
        """
        Args:
            model_path: Path to pre-trained model (None = create new)
            threshold: Reconstruction error threshold for anomaly
            sequence_length: Number of logs in sequence
        """
        super().__init__(name="MLDetector")
        
        self.sequence_length = sequence_length
        self.threshold = threshold
        self.feature_extractor = FeatureExtractor(sequence_length)
        
        # Load or create model
        if model_path and os.path.exists(model_path):
            self.model = keras.models.load_model(model_path)
            print(f"[MLDetector] Loaded model from {model_path}")
        else:
            self.model = create_autoencoder(sequence_length)
            print(f"[MLDetector] Created new model (untrained)")
        
        self.is_trained = model_path is not None and os.path.exists(model_path)
        self.count = 0
        
        # For adaptive thresholding
        self.errors = []
        self.error_mean = 0
        self.error_std = 0.1
    
    def _update_threshold_stats(self, error: float):
        """Update running statistics for adaptive thresholding."""
        self.errors.append(error)
        if len(self.errors) > 100:
            self.errors.pop(0)
        
        if len(self.errors) >= 10:
            self.error_mean = np.mean(self.errors)
            self.error_std = np.std(self.errors) + 0.001  # Avoid zero
    
    def detect(self, log_data: dict) -> DetectionResult:
        """
        Detect anomaly using reconstruction error.
        """
        self.count += 1
        
        # Extract features
        features = self.feature_extractor.extract_features(log_data)
        self.feature_extractor.add_to_buffer(features)
        
        # Need enough data for sequence
        if self.count < self.sequence_length:
            return DetectionResult(
                is_anomaly=False,
                confidence=0.0,
                severity='low',
                reason='Building sequence buffer',
                detector_name=self.name
            )
        
        # Get sequence and predict
        sequence = self.feature_extractor.get_sequence()
        sequence_input = np.expand_dims(sequence, axis=0)  # Add batch dimension
        
        reconstructed = self.model.predict(sequence_input, verbose=0)
        
        # Calculate reconstruction error (MSE)
        error = np.mean((sequence - reconstructed[0]) ** 2)
        
        # Update adaptive threshold
        self._update_threshold_stats(error)
        
        # Calculate z-score of error
        z_score = (error - self.error_mean) / self.error_std if self.error_std > 0 else 0
        
        # Use lower thresholds - errors are small (0.001-0.01 range)
        # Anomaly if error > 0.005 (fixed) OR z-score > 1.0 (relative)
        fixed_threshold = 0.005
        z_threshold = 1.0
        
        if error > fixed_threshold or (self.count > 20 and z_score > z_threshold):
            confidence = min(0.95, 0.5 + z_score * 0.15)
            severity = 'high' if z_score > 2.0 or error > 0.01 else 'medium'
            return DetectionResult(
                is_anomaly=True,
                confidence=confidence,
                severity=severity,
                reason=f'Reconstruction error: {error:.4f} (z={z_score:.2f})',
                detector_name=self.name
            )
        
        return DetectionResult(
            is_anomaly=False,
            confidence=0.1,
            severity='low',
            reason=f'Reconstruction error: {error:.4f} (normal)',
            detector_name=self.name
        )
    
    def train(self, log_data_list: list, epochs: int = 50, batch_size: int = 32, validation_split: float = 0.1):
        """
        Train the autoencoder on a list of normal logs.
        
        Args:
            log_data_list: List of log_data dicts
            epochs: Training epochs
            batch_size: Batch size
            validation_split: Fraction of data to use for validation (default: 0.1 = 90:10 split)
        """
        print(f"[MLDetector] Preparing training data from {len(log_data_list)} logs...")
        
        # Extract features for all logs
        all_features = []
        for log_data in log_data_list:
            features = self.feature_extractor.extract_features(log_data)
            all_features.append(features)
        
        # Create sequences
        sequences = []
        for i in range(len(all_features) - self.sequence_length):
            seq = all_features[i:i + self.sequence_length]
            sequences.append(seq)
        
        if len(sequences) == 0:
            print("[MLDetector] ERROR: Not enough data for training")
            return
        
        X = np.array(sequences)
        print(f"[MLDetector] Training on {len(X)} sequences...")
        
        # Train (autoencoder: input = output)
        self.model.fit(X, X, epochs=epochs, batch_size=batch_size, 
                       validation_split=validation_split, verbose=1)
        
        self.is_trained = True
        print("[MLDetector] Training complete!")
    
    def save_model(self, path: str):
        """Save trained model."""
        self.model.save(path)
        print(f"[MLDetector] Model saved to {path}")


if __name__ == "__main__":
    # Quick test
    print("=" * 70)
    print("ML DETECTOR TEST (LSTM Autoencoder)")
    print("=" * 70)
    
    # Use trained model if available
    model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                               "training", "lstm_autoencoder.keras")
    if os.path.exists(model_path):
        print(f"\n✓ Loading trained model: {model_path}")
        detector = MLDetector(model_path=model_path)
    else:
        print(f"\n⚠ No trained model found, using untrained model")
        print(f"  Train with: python training/train_autoencoder.py")
        detector = MLDetector()
    
    # Simulated logs
    test_logs = [
        {"raw_log": "Normal log entry " * 5, "template_id": 1},
    ] * 20
    
    test_logs.append({"raw_log": "ANOMALY ERROR FATAL " * 20, "template_id": 99})
    
    anomaly_count = 0
    print(f"\nProcessing {len(test_logs)} logs...\n")
    print("-" * 70)
    
    for i, log in enumerate(test_logs):
        result = detector.detect(log)
        status = "🚨 ANOMALY" if result.is_anomaly else "✓ NORMAL"
        if result.is_anomaly:
            anomaly_count += 1
        
        print(f"Log #{i+1}: {status}")
        print(f"  Content:    {log['raw_log'][:55]}...")
        print(f"  Severity:   {result.severity:<8} | Confidence: {result.confidence:.2f}")
        print(f"  Reason:     {result.reason}")
        print("-" * 70)
    
    print(f"\n{'=' * 70}")
    print(f"SUMMARY: {anomaly_count}/{len(test_logs)} anomalies detected")
    print(f"{'=' * 70}")
