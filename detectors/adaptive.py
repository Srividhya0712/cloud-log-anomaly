"""
Adaptive Statistical Detector

A unified adaptive detector that combines multiple statistical methods:
- Rolling Mean
- EWMA (Exponentially Weighted Moving Average)
- Rolling Z-Score

Uses majority voting to determine if a log is anomalous.
"""

import os
import sys
from collections import deque
from typing import List
import math

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from detectors.base import BaseDetector, DetectionResult


class AdaptiveDetector(BaseDetector):
    """
    Unified adaptive detector that combines three statistical methods:
    1. Rolling Mean - Detects sudden value spikes
    2. EWMA - Smooth trend deviation detection
    3. Rolling Z-Score - Statistical outlier detection
    
    Uses majority voting: anomaly if 2+ methods agree.
    """
    
    def __init__(self, window_size: int = 50, threshold_multiplier: float = 2.5,
                 ewma_alpha: float = 0.3, z_threshold: float = 3.0):
        """
        Args:
            window_size: Number of recent values for rolling calculations
            threshold_multiplier: Multiplier for std deviation threshold
            ewma_alpha: EWMA smoothing factor (0-1)
            z_threshold: Z-score threshold for anomaly
        """
        super().__init__(name="AdaptiveDetector")
        
        # Parameters
        self.window_size = window_size
        self.threshold_multiplier = threshold_multiplier
        self.ewma_alpha = ewma_alpha
        self.z_threshold = z_threshold
        
        # State for Rolling Mean
        self.values = deque(maxlen=window_size)
        
        # State for EWMA
        self.ewma = None
        self.ewma_std = None
        
        # Stats
        self.count = 0
    
    def _extract_metric(self, log_data: dict) -> float:
        """Extract numeric metric from log for analysis."""
        raw_log = log_data.get('raw_log', '')
        return float(len(raw_log))  # Use log length as primary metric
    
    def _calculate_rolling_stats(self) -> tuple:
        """Calculate rolling mean and std."""
        if len(self.values) < 2:
            return None, None
        mean = sum(self.values) / len(self.values)
        variance = sum((x - mean) ** 2 for x in self.values) / len(self.values)
        std = math.sqrt(variance) if variance > 0 else 0.1
        return mean, std
    
    def _check_rolling_mean(self, value: float) -> tuple:
        """Check Rolling Mean method. Returns (is_anomaly, reason, z_score)."""
        mean, std = self._calculate_rolling_stats()
        if mean is None:
            return False, "Insufficient data", 0
        
        deviation = abs(value - mean)
        threshold = self.threshold_multiplier * std
        z = deviation / std if std > 0 else 0
        
        if deviation > threshold:
            return True, f"Mean deviation z={z:.2f}", z
        return False, f"Within mean range z={z:.2f}", z
    
    def _check_ewma(self, value: float) -> tuple:
        """Check EWMA method. Returns (is_anomaly, reason, deviation)."""
        if self.ewma is None:
            self.ewma = value
            self.ewma_std = 0.0
            return False, "Initializing EWMA", 0
        
        deviation = abs(value - self.ewma)
        
        # Update EWMA
        self.ewma = self.ewma_alpha * value + (1 - self.ewma_alpha) * self.ewma
        self.ewma_std = self.ewma_alpha * deviation + (1 - self.ewma_alpha) * self.ewma_std
        
        if self.count < 5:
            return False, "Building EWMA history", 0
        
        threshold = self.threshold_multiplier * max(self.ewma_std, 1.0)
        if deviation > threshold:
            return True, f"EWMA deviation={deviation:.1f}", deviation
        return False, f"Within EWMA range", deviation
    
    def _check_zscore(self, value: float) -> tuple:
        """Check Z-Score method. Returns (is_anomaly, reason, z_score)."""
        if len(self.values) < 10:
            return False, "Insufficient data for Z-score", 0
        
        mean = sum(self.values) / len(self.values)
        variance = sum((x - mean) ** 2 for x in self.values) / len(self.values)
        std = math.sqrt(variance) if variance > 0 else 1.0
        
        z_score = (value - mean) / std
        
        if abs(z_score) > self.z_threshold:
            return True, f"Z-score={z_score:.2f}", z_score
        return False, f"Z-score={z_score:.2f} (normal)", z_score
    
    def detect(self, log_data: dict) -> DetectionResult:
        """
        Run all three statistical methods and use majority voting.
        
        Anomaly is flagged if 2 or more methods agree.
        """
        value = self._extract_metric(log_data)
        self.count += 1
        
        # Run all three checks (before updating rolling window)
        rm_anomaly, rm_reason, rm_z = self._check_rolling_mean(value)
        ewma_anomaly, ewma_reason, ewma_dev = self._check_ewma(value)
        zs_anomaly, zs_reason, zs_z = self._check_zscore(value)
        
        # Update rolling window (after Z-score calculation)
        self.values.append(value)
        
        # Majority voting
        votes = [rm_anomaly, ewma_anomaly, zs_anomaly]
        anomaly_count = sum(votes)
        
        # Not enough data yet
        if self.count < 10:
            return DetectionResult(
                is_anomaly=False,
                confidence=0.0,
                severity='low',
                reason='Building statistical baseline',
                detector_name=self.name
            )
        
        # Determine result based on votes
        if anomaly_count >= 2:
            # Majority says anomaly
            methods = []
            if rm_anomaly: methods.append("RollingMean")
            if ewma_anomaly: methods.append("EWMA")
            if zs_anomaly: methods.append("Z-Score")
            
            confidence = 0.5 + (anomaly_count - 1) * 0.2  # 0.7 for 2 votes, 0.9 for 3
            severity = 'high' if anomaly_count == 3 else 'medium'
            
            return DetectionResult(
                is_anomaly=True,
                confidence=confidence,
                severity=severity,
                reason=f"Flagged by {', '.join(methods)} ({anomaly_count}/3 methods)",
                detector_name=self.name
            )
        
        return DetectionResult(
            is_anomaly=False,
            confidence=0.1,
            severity='low',
            reason=f'Normal ({anomaly_count}/3 methods flagged)',
            detector_name=self.name
        )


if __name__ == "__main__":
    # Test the unified detector
    print("=" * 70)
    print("ADAPTIVE DETECTOR TEST")
    print("=" * 70)
    
    detector = AdaptiveDetector()
    
    # Simulated logs with varying lengths
    test_logs = [
        {"raw_log": "Normal log entry " * 5},  # ~85 chars
    ] * 15  # 15 normal logs to build baseline
    
    # Add anomalies
    test_logs.append({"raw_log": "ANOMALY! " * 50})  # Very long
    test_logs.append({"raw_log": "Normal log entry " * 5})
    test_logs.append({"raw_log": "X"})  # Very short
    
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
