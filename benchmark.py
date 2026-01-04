"""
Benchmark Script - Compare All Detectors on All Datasets

Tests Static, Adaptive, and ML detectors on BGL, HDFS, and Linux datasets.
Produces comparable metrics for research paper.
"""

import os
import sys

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from parsing.drain_parser import DrainParser
from detectors.static import StaticDetector
from detectors.adaptive import AdaptiveDetector
from detectors.ml_detector import MLDetector

# Dataset paths - 3 datasets for comparison
DATASETS = {
    "BGL": "loghub-master/BGL/BGL_2k.log",
    "HDFS": "loghub-master/HDFS/HDFS_2k.log",
    "Linux": "loghub-master/Linux/Linux_2k.log",
}

# Number of logs to test per dataset
TEST_LOGS = 1000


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
    
    return logs, parser.get_template_count()


def run_detector(detector, logs):
    """Run detector on logs and collect stats."""
    stats = {
        "total": 0,
        "anomalies": 0,
        "high": 0,
        "medium": 0,
        "low": 0
    }
    
    for log in logs:
        result = detector.detect(log)
        stats["total"] += 1
        
        if result.is_anomaly:
            stats["anomalies"] += 1
            if result.severity == "high":
                stats["high"] += 1
            elif result.severity == "medium":
                stats["medium"] += 1
            else:
                stats["low"] += 1
    
    return stats


def benchmark_all():
    """Run complete benchmark."""
    print("=" * 70)
    print("ANOMALY DETECTION BENCHMARK")
    print("Testing all detectors on all datasets")
    print("=" * 70)
    print()
    
    # Results storage
    results = {}
    
    for dataset_name, filepath in DATASETS.items():
        print(f"\n{'='*70}")
        print(f"DATASET: {dataset_name}")
        print(f"Path: {filepath}")
        print("="*70)
        
        # Load logs
        logs, template_count = load_logs(filepath)
        print(f"Loaded {len(logs)} logs, {template_count} unique templates")
        
        results[dataset_name] = {"templates": template_count}
        
        # Test each detector
        detectors = {
            "Static": StaticDetector(),
            "Adaptive": AdaptiveDetector(),
            "ML": MLDetector(model_path="training/lstm_autoencoder.keras")
        }
        
        for det_name, detector in detectors.items():
            print(f"\n--- {det_name} Detector ---")
            stats = run_detector(detector, logs)
            results[dataset_name][det_name] = stats
            
            print(f"  Total logs: {stats['total']}")
            print(f"  Anomalies: {stats['anomalies']} ({stats['anomalies']/stats['total']*100:.1f}%)")
            print(f"  - High: {stats['high']}")
            print(f"  - Medium: {stats['medium']}")
    
    # Print comparison table
    print("\n")
    print("=" * 70)
    print("COMPARISON TABLE")
    print("=" * 70)
    print()
    print(f"{'Dataset':<10} {'Templates':<10} {'Static':<15} {'Adaptive':<15} {'ML':<15}")
    print("-" * 70)
    
    for dataset_name in DATASETS.keys():
        r = results[dataset_name]
        static = f"{r['Static']['anomalies']} ({r['Static']['anomalies']/TEST_LOGS*100:.0f}%)"
        adaptive = f"{r['Adaptive']['anomalies']} ({r['Adaptive']['anomalies']/TEST_LOGS*100:.0f}%)"
        ml = f"{r['ML']['anomalies']} ({r['ML']['anomalies']/TEST_LOGS*100:.0f}%)"
        print(f"{dataset_name:<10} {r['templates']:<10} {static:<15} {adaptive:<15} {ml:<15}")
    
    print()
    print("=" * 70)
    print("SEVERITY BREAKDOWN")
    print("=" * 70)
    print()
    print(f"{'Dataset':<10} {'Detector':<12} {'High':<8} {'Medium':<8} {'Total':<8}")
    print("-" * 50)
    
    for dataset_name in DATASETS.keys():
        r = results[dataset_name]
        for det_name in ["Static", "Adaptive", "ML"]:
            d = r[det_name]
            print(f"{dataset_name:<10} {det_name:<12} {d['high']:<8} {d['medium']:<8} {d['anomalies']:<8}")
        print("-" * 50)
    
    return results


if __name__ == "__main__":
    benchmark_all()
