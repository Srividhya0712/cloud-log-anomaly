"""
Test Decision Engine with Real BGL Logs

Tests all detectors with actual log data from the BGL dataset.
Reads logs directly from the BGL_2k.log file.
Selects a mix of normal and anomalous logs.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from decision_engine.engine import DecisionEngine


def load_bgl_logs_range(filepath: str, start: int, end: int):
    """Load logs from BGL dataset file in a specific range."""
    logs = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if i < start:
                continue
            if i >= end:
                break
            logs.append(line.strip())
    return logs


def main():
    print("=" * 70)
    print("TESTING DECISION ENGINE WITH REAL BGL LOGS")
    print("=" * 70)
    print()
    
    # Load real logs from BGL dataset
    bgl_path = "loghub-master/BGL/BGL_2k.log"
    
    if not os.path.exists(bgl_path):
        print(f"Error: BGL dataset not found at {bgl_path}")
        return
    
    # Load logs 100-130 (contains mix of INFO and FATAL logs)
    real_logs = load_bgl_logs_range(bgl_path, start=100, end=130)
    
    print(f"Loaded {len(real_logs)} logs from BGL dataset (lines 101-130)\n")
    
    # Initialize decision engine with majority voting
    engine = DecisionEngine(strategy="majority")
    
    print("\n" + "-" * 70)
    print("Processing logs...")
    print("-" * 70 + "\n")
    
    anomaly_count = 0
    
    for i, log in enumerate(real_logs, 1):
        log_data = {"raw_log": log, "template_id": i}
        result = engine.detect(log_data)
        
        if result.is_anomaly:
            anomaly_count += 1
            status = "🚨 ANOMALY"
        else:
            status = "✓ NORMAL"
        
        # Truncate long logs for display
        display_log = log[:60] + "..." if len(log) > 60 else log
        
        print(f"Log #{i:2d}: {status}")
        print(f"  Content:  {display_log}")
        print(f"  Reason:   {result.reason}")
        print(f"  Severity: {result.severity} | Confidence: {result.confidence:.2f}")
        print("-" * 70)
    
    print()
    print("=" * 70)
    print(f"SUMMARY: {anomaly_count}/{len(real_logs)} logs detected as anomalies")
    print("=" * 70)


if __name__ == "__main__":
    main()
