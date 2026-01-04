"""
Kafka Producer - Streams logs to Kafka topic

This module reads log files line by line and publishes them
to the 'raw-logs' Kafka topic for downstream processing.
"""

import time
import json
from datetime import datetime
from kafka import KafkaProducer

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import KAFKA_BROKER, KAFKA_TOPIC_RAW_LOGS, ACTIVE_LOG_FILE, PRODUCER_DELAY_MS, MAX_LOGS_DEFAULT


def create_producer(retries=5, retry_delay=2):
    """Create and return a Kafka producer instance with retry logic."""
    import time as t
    
    for attempt in range(retries):
        try:
            producer = KafkaProducer(
                bootstrap_servers=KAFKA_BROKER,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                request_timeout_ms=5000,
                api_version_auto_timeout_ms=5000
            )
            print(f"[Producer] Connected to Kafka broker: {KAFKA_BROKER}")
            return producer
        except Exception as e:
            if attempt < retries - 1:
                print(f"[Producer] Connection attempt {attempt + 1} failed. Retrying in {retry_delay}s...")
                t.sleep(retry_delay)
            else:
                print(f"[Producer] ERROR: Could not connect to Kafka at {KAFKA_BROKER}")
                print(f"[Producer] Make sure Kafka is running:")
                print(f"           1. Start Zookeeper first")
                print(f"           2. Then start Kafka server")
                raise e


def stream_logs(log_file_path=ACTIVE_LOG_FILE, max_logs=MAX_LOGS_DEFAULT):
    """
    Stream logs from file to Kafka topic.
    
    Args:
        log_file_path: Path to the log file
        max_logs: Maximum number of logs to stream (None = all)
    """
    producer = create_producer()
    
    print(f"[Producer] Starting to stream logs from: {log_file_path}")
    print(f"[Producer] Publishing to topic: {KAFKA_TOPIC_RAW_LOGS}")
    print(f"[Producer] Max logs: {max_logs if max_logs else 'ALL'}")
    print("-" * 50)
    
    try:
        with open(log_file_path, 'r', encoding='utf-8', errors='ignore') as f:
            count = 0
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                # Create message with metadata
                message = {
                    "timestamp": datetime.now().isoformat(),
                    "log_id": count,
                    "raw_log": line
                }
                
                # Send to Kafka
                producer.send(
                    KAFKA_TOPIC_RAW_LOGS,
                    key=str(count),
                    value=message
                )
                
                count += 1
                
                # Progress update every 100 logs
                if count % 100 == 0:
                    print(f"[Producer] Sent {count} logs...")
                
                # Check max limit
                if max_logs and count >= max_logs:
                    break
                
                # Small delay to simulate real-time streaming
                time.sleep(PRODUCER_DELAY_MS / 1000)
        
        producer.flush()
        print("-" * 50)
        print(f"[Producer] Completed! Total logs sent: {count}")
        
    except FileNotFoundError:
        print(f"[Producer] ERROR: Log file not found: {log_file_path}")
    except Exception as e:
        print(f"[Producer] ERROR: {e}")
    finally:
        producer.close()


if __name__ == "__main__":
    # Stream logs using config defaults
    stream_logs()

