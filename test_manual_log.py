"""
Interactive Log Tester

Test any manual log against all three detectors:
- Static Detector
- Adaptive Detector
- ML Detector (LSTM Autoencoder)
"""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from detectors.static import StaticDetector
from detectors.adaptive import AdaptiveDetector
from detectors.ml_detector import MLDetector


def test_log(log_text: str):
    """Test a log against all three detectors."""
    print("\n" + "=" * 70)
    print("TESTING LOG")
    print("=" * 70)
    print(f"\nLog: {log_text}\n")
    print("-" * 70)
    
    # Prepare log data
    log_data = {
        "raw_log": log_text,
        "template_id": 1  # Placeholder for ML detector
    }
    
    # Test with each detector
    detectors = {
        "Static": StaticDetector(),
        "Adaptive": AdaptiveDetector(),
        "ML (LSTM)": MLDetector(model_path="training/lstm_autoencoder.keras")
    }
    
    results = {}
    for name, detector in detectors.items():
        result = detector.detect(log_data)
        results[name] = result
        
        status = "🚨 ANOMALY" if result.is_anomaly else "✓ NORMAL"
        print(f"\n{name} Detector: {status}")
        print(f"  Severity:   {result.severity}")
        print(f"  Confidence: {result.confidence:.2f}")
        print(f"  Reason:     {result.reason}")
        print("-" * 70)
    
    # Summary
    print(f"\n{'=' * 70}")
    anomaly_count = sum(1 for r in results.values() if r.is_anomaly)
    print(f"SUMMARY: {anomaly_count}/{len(results)} detectors flagged as anomaly")
    print(f"{'=' * 70}\n")


def interactive_mode():
    """Run in interactive mode."""
    print("=" * 70)
    print("INTERACTIVE LOG ANOMALY DETECTOR")
    print("=" * 70)
    print("\nTest any log message against all three detection models.")
    print("Type 'quit' or 'exit' to stop.\n")
    
    while True:
        try:
            log_input = input("\nEnter log to test: ").strip()
            
            if log_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if not log_input:
                print("⚠️  Please enter a log message.")
                continue
            
            test_log(log_input)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except EOFError:
            break


def batch_mode(logs: list):
    """Test multiple logs in batch mode."""
    print("=" * 70)
    print("BATCH LOG TESTING")
    print("=" * 70)
    print(f"\nTesting {len(logs)} logs...\n")
    
    for i, log in enumerate(logs, 1):
        print(f"\n{'#' * 70}")
        print(f"Log {i}/{len(logs)}")
        print(f"{'#' * 70}")
        test_log(log)


if __name__ == "__main__":
    # Example usage
    if len(sys.argv) > 1:
        # Test single log from command line
        log_text = " ".join(sys.argv[1:])
        test_log(log_text)
    else:
        # Examples to demonstrate
        print("\n📝 Quick Examples:\n")
        
        example_logs = [
            "081109 203518 148 INFO dfs.DataNode: Receiving block blk_123",
            "081109 203519 149 ERROR dfs.DataNode: Failed to receive block",
            "System running normally with no issues detected"
        ]
        
        print("1. Normal log:")
        test_log(example_logs[0])
        
        print("\n2. Error log:")
        test_log(example_logs[1])
        
        print("\n3. Custom log:")
        test_log(example_logs[2])
        
        # Ask if user wants interactive mode
        print("\n" + "=" * 70)
        print("Want to test your own logs?")
        print("=" * 70)
        response = input("\nStart interactive mode? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            interactive_mode()
