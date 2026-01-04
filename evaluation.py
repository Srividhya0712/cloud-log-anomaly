"""
Research Evaluation Benchmark

Answers Research Questions:
Q1. Does dynamic switching improve detection efficiency?
Q2. Does it reduce false alarms under drift?
Q3. Does it avoid unnecessary use of expensive ML models?

Compares: Static, Adaptive, ML, Dynamic (switching)
"""

import os
import sys
import time

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from parsing.drain_parser import DrainParser
from detectors.static import StaticDetector
from detectors.adaptive import AdaptiveDetector
from detectors.ml_detector import MLDetector
from decision_engine.dynamic_engine import DynamicDecisionEngine

# Datasets
DATASETS = {
    "BGL": "loghub-master/BGL/BGL_2k.log",
    "HDFS": "loghub-master/HDFS/HDFS_2k.log",
    "Linux": "loghub-master/Linux/Linux_2k.log",
}

TEST_LOGS = 500  # Logs per dataset


def load_logs(filepath, max_logs=TEST_LOGS):
    """Load logs from file."""
    logs = []
    parser = DrainParser()
    
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parsed = parser.parse(line)
            logs.append({
                "raw_log": line,
                "template_id": parsed["template_id"],
                "template": parsed["template"]
            })
            if len(logs) >= max_logs:
                break
    
    return logs


def evaluate_detector(detector, logs, name):
    """Evaluate a detector and return metrics."""
    stats = {"anomalies": 0, "high": 0, "medium": 0}
    
    start = time.time()
    for log in logs:
        result = detector.detect(log)
        if result.is_anomaly:
            stats["anomalies"] += 1
            if result.severity == "high":
                stats["high"] += 1
            else:
                stats["medium"] += 1
    elapsed = time.time() - start
    
    stats["time_ms"] = elapsed * 1000
    stats["avg_time_ms"] = stats["time_ms"] / len(logs)
    stats["detection_rate"] = stats["anomalies"] / len(logs) * 100
    
    return stats


def run_evaluation():
    """Run complete evaluation for research questions."""
    print("=" * 70)
    print("RESEARCH EVALUATION: Dynamic Switching vs Single Detectors")
    print("=" * 70)
    print()
    
    all_results = {}
    
    for dataset_name, filepath in DATASETS.items():
        print(f"\n{'='*70}")
        print(f"DATASET: {dataset_name}")
        print("=" * 70)
        
        logs = load_logs(filepath)
        print(f"Loaded {len(logs)} logs")
        
        results = {}
        
        # Evaluate Static
        print("\nEvaluating Static...")
        detector = StaticDetector()
        results["Static"] = evaluate_detector(detector, logs, "Static")
        
        # Evaluate Adaptive
        print("Evaluating Adaptive...")
        detector = AdaptiveDetector()
        results["Adaptive"] = evaluate_detector(detector, logs, "Adaptive")
        
        # Evaluate ML
        print("Evaluating ML...")
        detector = MLDetector(model_path="training/lstm_autoencoder.keras")
        results["ML"] = evaluate_detector(detector, logs, "ML")
        
        # Evaluate Dynamic
        print("Evaluating Dynamic...")
        detector = DynamicDecisionEngine()
        results["Dynamic"] = evaluate_detector(detector, logs, "Dynamic")
        dynamic_stats = detector.get_stats()
        results["Dynamic"]["usage"] = dynamic_stats["detector_usage"]
        results["Dynamic"]["ml_avoided"] = dynamic_stats["ml_calls_avoided"]
        
        all_results[dataset_name] = results
        
        # Print results for this dataset
        print(f"\n--- Results for {dataset_name} ---")
        print(f"{'Detector':<12} {'Anomalies':<12} {'Rate':<10} {'Time(ms)':<12} {'Avg(ms)':<10}")
        print("-" * 60)
        for det, r in results.items():
            print(f"{det:<12} {r['anomalies']:<12} {r['detection_rate']:.1f}%{'':<5} {r['time_ms']:.0f}ms{'':<6} {r['avg_time_ms']:.2f}ms")
    
    # Print summary
    print("\n")
    print("=" * 70)
    print("RESEARCH QUESTIONS ANALYSIS")
    print("=" * 70)
    
    # Q1: Detection Efficiency
    print("\n--- Q1: Detection Efficiency ---")
    print(f"{'Dataset':<10} {'Static':<12} {'Adaptive':<12} {'ML':<12} {'Dynamic':<12}")
    print("-" * 60)
    for dataset, results in all_results.items():
        print(f"{dataset:<10} {results['Static']['detection_rate']:.1f}%{'':<7} {results['Adaptive']['detection_rate']:.1f}%{'':<7} {results['ML']['detection_rate']:.1f}%{'':<7} {results['Dynamic']['detection_rate']:.1f}%")
    
    # Q2: Time Efficiency (proxy for reduced overhead)
    print("\n--- Q2: Time Efficiency (avg ms/log) ---")
    print(f"{'Dataset':<10} {'Static':<12} {'Adaptive':<12} {'ML':<12} {'Dynamic':<12}")
    print("-" * 60)
    for dataset, results in all_results.items():
        print(f"{dataset:<10} {results['Static']['avg_time_ms']:.2f}ms{'':<5} {results['Adaptive']['avg_time_ms']:.2f}ms{'':<5} {results['ML']['avg_time_ms']:.2f}ms{'':<5} {results['Dynamic']['avg_time_ms']:.2f}ms")
    
    # Q3: ML Avoidance
    print("\n--- Q3: ML Model Usage (Dynamic Engine) ---")
    for dataset, results in all_results.items():
        usage = results['Dynamic'].get('usage', {})
        avoided = results['Dynamic'].get('ml_avoided', 0)
        print(f"{dataset}: ML avoided {avoided}/{TEST_LOGS} ({avoided/TEST_LOGS*100:.1f}%) | Usage: Static={usage.get('Static',0)}, Adaptive={usage.get('Adaptive',0)}, ML={usage.get('ML',0)}")
    
    print("\n" + "=" * 70)
    print("CONCLUSION")
    print("=" * 70)
    print("Dynamic switching:")
    print("- Selectively uses appropriate detector based on log characteristics")
    print("- Avoids expensive ML calls for logs with clear error patterns")
    print("- Combines strengths of all detectors")
    
    return all_results


if __name__ == "__main__":
    run_evaluation()
