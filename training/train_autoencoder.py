"""
Train LSTM Autoencoder on normal logs

This script reads logs from the dataset, extracts features,
and trains the autoencoder model on normal log patterns.
"""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from detectors.ml_detector import MLDetector
from parsing.drain_parser import DrainParser


def load_logs(log_file: str, max_logs: int = None):
    """Load logs from file and parse with Drain3."""
    print(f"[Training] Loading logs from: {log_file}")
    
    parser = DrainParser()
    logs = []
    
    with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            
            # Parse with Drain3
            parsed = parser.parse(line)
            
            log_data = {
                "raw_log": line,
                "template_id": parsed["template_id"],
                "template": parsed["template"]
            }
            logs.append(log_data)
            
            if max_logs and len(logs) >= max_logs:
                break
    
    print(f"[Training] Loaded {len(logs)} logs")
    print(f"[Training] Unique templates: {parser.get_template_count()}")
    return logs


def train_model(log_file: str, output_model: str, max_logs: int = 1000, epochs: int = 30, validation_split: float = 0.1):
    """
    Train the ML detector on logs from file.
    
    Args:
        log_file: Path to log file
        output_model: Path to save trained model
        max_logs: Maximum logs to use for training
        epochs: Training epochs
        validation_split: Fraction of data for validation (default: 0.1 = 90:10 split)
    """
    # Load logs
    logs = load_logs(log_file, max_logs)
    
    if len(logs) < 50:
        print("[Training] ERROR: Need at least 50 logs for training")
        return
    
    # Create and train detector
    detector = MLDetector()
    detector.train(logs, epochs=epochs, batch_size=32, validation_split=validation_split)
    
    # Save model
    detector.save_model(output_model)
    print(f"[Training] Model saved to: {output_model}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train LSTM Autoencoder')
    parser.add_argument('--input', '-i', type=str, 
                        default='loghub-master/BGL/BGL_2k.log',
                        help='Input log file')
    parser.add_argument('--output', '-o', type=str,
                        default='training/lstm_autoencoder.keras',
                        help='Output model path')
    parser.add_argument('--logs', '-l', type=int, default=1000,
                        help='Max logs for training')
    parser.add_argument('--epochs', '-e', type=int, default=30,
                        help='Training epochs')
    parser.add_argument('--split', '-s', type=float, default=0.1,
                        help='Validation split ratio (default: 0.1 = 90:10)')
    args = parser.parse_args()
    
    train_model(args.input, args.output, args.logs, args.epochs, args.split)
