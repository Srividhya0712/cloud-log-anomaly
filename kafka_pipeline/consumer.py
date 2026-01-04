"""
Kafka Consumer - Consumes, parses, and detects anomalies from Kafka topic

This module subscribes to the 'raw-logs' topic, parses each log
using Drain3, runs detection, and outputs results.

Supports 3 detectors:
- Static: Rule-based keyword matching
- Adaptive: Combined statistical methods (Rolling Mean + EWMA + Z-Score)
- ML: LSTM Autoencoder (Phase 4)
"""

import json
import argparse
from kafka import KafkaConsumer

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import KAFKA_BROKER, KAFKA_TOPIC_RAW_LOGS, KAFKA_CONSUMER_GROUP
from parsing.drain_parser import DrainParser
from detectors.static import StaticDetector
from detectors.adaptive import AdaptiveDetector
from detectors.ml_detector import MLDetector
from decision_engine.engine import DecisionEngine
from decision_engine.dynamic_engine import DynamicDecisionEngine

# Path to trained model
MODEL_PATH = "training/lstm_autoencoder.keras"


def get_detector(detector_type: str):
    """Factory function to create detector by type."""
    if detector_type == 'static':
        return StaticDetector()
    elif detector_type == 'adaptive':
        return AdaptiveDetector()
    elif detector_type == 'ml':
        import os
        model_path = MODEL_PATH if os.path.exists(MODEL_PATH) else None
        return MLDetector(model_path=model_path)
    elif detector_type == 'decision':
        return DecisionEngine(strategy='majority')
    elif detector_type == 'dynamic':
        return DynamicDecisionEngine()
    else:
        raise ValueError(f"Unknown detector: {detector_type}. Available: static, adaptive, ml, decision, dynamic")


def create_consumer():
    """Create and return a Kafka consumer instance."""
    consumer = KafkaConsumer(
        KAFKA_TOPIC_RAW_LOGS,
        bootstrap_servers=KAFKA_BROKER,
        group_id=KAFKA_CONSUMER_GROUP,
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        auto_offset_reset='earliest',
        enable_auto_commit=True
    )
    return consumer


def consume_and_detect(detector_type='static', max_logs=None):
    """
    Consume logs from Kafka, parse with Drain3, and run detection.
    
    Args:
        detector_type: Type of detector ('static', 'adaptive', 'ml')
        max_logs: Maximum number of logs to consume (None = infinite)
    """
    consumer = create_consumer()
    parser = DrainParser()
    detector = get_detector(detector_type)
    
    print(f"[Consumer] Subscribing to topic: {KAFKA_TOPIC_RAW_LOGS}")
    print(f"[Consumer] Detector: {detector.name}")
    print(f"[Consumer] Waiting for messages...")
    print("=" * 60)
    
    stats = {"total": 0, "anomalies": 0, "high": 0, "medium": 0}
    
    try:
        for message in consumer:
            data = message.value
            raw_log = data.get("raw_log", "")
            log_id = data.get("log_id", stats["total"])
            
            # Parse the log
            parsed = parser.parse(raw_log)
            
            # Prepare log data for detection
            log_data = {
                "raw_log": raw_log,
                "template_id": parsed["template_id"],
                "template": parsed["template"]
            }
            
            # Run detection
            result = detector.detect(log_data)
            
            # Update stats
            stats["total"] += 1
            if result.is_anomaly:
                stats["anomalies"] += 1
                if result.severity == "high":
                    stats["high"] += 1
                elif result.severity == "medium":
                    stats["medium"] += 1
            
            # Output result
            if result.is_anomaly:
                icon = "🚨" if result.severity == "high" else "⚠️"
                print(f"{icon} [Log #{log_id}] ANOMALY DETECTED")
                print(f"   Severity: {result.severity.upper()} | Confidence: {result.confidence:.2f}")
                print(f"   Reason: {result.reason}")
                print(f"   Log: {raw_log[:70]}...")
                print("-" * 60)
            else:
                # Print normal logs less verbosely
                if stats["total"] % 10 == 0:
                    print(f"✓ Processed {stats['total']} logs... ({stats['anomalies']} anomalies found)")
            
            # Check max limit
            if max_logs and stats["total"] >= max_logs:
                break
        
        # Final summary
        print("=" * 60)
        print(f"[Consumer] SUMMARY")
        print(f"   Detector: {detector.name}")
        print(f"   Total logs processed: {stats['total']}")
        print(f"   Anomalies detected: {stats['anomalies']}")
        print(f"   - High severity: {stats['high']}")
        print(f"   - Medium severity: {stats['medium']}")
        print(f"   Unique templates: {parser.get_template_count()}")
        
    except KeyboardInterrupt:
        print("\n[Consumer] Interrupted by user")
    finally:
        consumer.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Kafka Log Anomaly Consumer')
    parser.add_argument('--detector', '-d', type=str, default='static',
                        choices=['static', 'adaptive', 'ml', 'decision', 'dynamic'],
                        help='Detector type: static, adaptive, ml, decision, or dynamic')
    parser.add_argument('--max', '-m', type=int, default=100,
                        help='Maximum logs to process')
    args = parser.parse_args()
    
    consume_and_detect(detector_type=args.detector, max_logs=args.max)
