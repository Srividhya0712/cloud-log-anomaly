"""
Static Rule-Based Detector

Detects anomalies using predefined keyword patterns and rules.
Fast, interpretable, and effective for known error patterns.

"""

import os
import sys
import re
from typing import List, Tuple

# Add project root to path for standalone execution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from detectors.base import BaseDetector, DetectionResult


class StaticDetector(BaseDetector):
    """
    Static detector using keyword matching and pattern rules.
    
    Detection rules:
    - High severity: ERROR, FATAL, Exception, failed, timeout
    - Medium severity: WARN, WARNING
    - HDFS-specific: missing, corrupt, invalid block
    """
    
    # Rule definitions: (pattern, severity, reason_template)
    HIGH_SEVERITY_PATTERNS: List[Tuple[str, str]] = [
        (r'\bERROR\b', 'Error keyword detected'),
        (r'\bFATAL\b', 'Fatal error detected'),
        (r'\bException\b', 'Exception detected'),
        (r'\bfailed\b', 'Failure detected'),
        (r'\btimeout\b', 'Timeout detected'),
        (r'\brefused\b', 'Connection refused'),
        (r'\bcorrupt\b', 'Data corruption detected'),
        (r'\bmissing\b', 'Missing resource detected'),
        (r'\binvalid\b', 'Invalid state detected'),
    ]
    
    MEDIUM_SEVERITY_PATTERNS: List[Tuple[str, str]] = [
        (r'\bWARN\b', 'Warning detected'),
        (r'\bWARNING\b', 'Warning detected'),
        (r'\bretry\b', 'Retry operation detected'),
        (r'\bslow\b', 'Slow operation detected'),
    ]
    
    def __init__(self):
        super().__init__(name="StaticDetector")
        # Compile patterns for efficiency
        self.high_patterns = [
            (re.compile(p, re.IGNORECASE), reason) 
            for p, reason in self.HIGH_SEVERITY_PATTERNS
        ]
        self.medium_patterns = [
            (re.compile(p, re.IGNORECASE), reason) 
            for p, reason in self.MEDIUM_SEVERITY_PATTERNS
        ]
    
    def detect(self, log_data: dict) -> DetectionResult:
        """
        Check log against static rules.
        
        Args:
            log_data: Dict with 'raw_log', 'template_id', 'template'
            
        Returns:
            DetectionResult with anomaly status
        """
        raw_log = log_data.get('raw_log', '')
        
        # Check high severity patterns first
        for pattern, reason in self.high_patterns:
            if pattern.search(raw_log):
                return DetectionResult(
                    is_anomaly=True,
                    confidence=0.9,
                    severity='high',
                    reason=reason,
                    detector_name=self.name
                )
        
        # Check medium severity patterns
        for pattern, reason in self.medium_patterns:
            if pattern.search(raw_log):
                return DetectionResult(
                    is_anomaly=True,
                    confidence=0.7,
                    severity='medium',
                    reason=reason,
                    detector_name=self.name
                )
        
        # No anomaly detected
        return DetectionResult(
            is_anomaly=False,
            confidence=0.1,
            severity='low',
            reason='No anomaly patterns matched',
            detector_name=self.name
        )


if __name__ == "__main__":
    # Quick test
    print("=" * 70)
    print("STATIC DETECTOR TEST")
    print("=" * 70)
    
    detector = StaticDetector()
    
    test_logs = [
        {"raw_log": "081109 203518 148 INFO dfs.DataNode: Receiving block blk_123"},
        {"raw_log": "081109 203519 149 ERROR dfs.DataNode: Failed to receive block"},
        {"raw_log": "081109 203520 150 WARN dfs.FSNamesystem: Block missing"},
        {"raw_log": "081109 203521 151 FATAL dfs.NameNode: Exception in namenode"},
    ]
    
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
