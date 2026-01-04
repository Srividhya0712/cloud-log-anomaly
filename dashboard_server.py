"""
Dashboard Backend Server - Real-time Kafka to WebSocket

Connects to Kafka, runs dynamic detection, and streams results to dashboard.
"""

import os
import sys
import json
import time
import threading
from datetime import datetime

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

from flask import Flask, send_from_directory
from flask_socketio import SocketIO
from kafka import KafkaConsumer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import KAFKA_BROKER, KAFKA_TOPIC_RAW_LOGS, KAFKA_CONSUMER_GROUP
from parsing.drain_parser import DrainParser
from decision_engine.dynamic_engine import DynamicDecisionEngine

app = Flask(__name__, static_folder='dashboard', template_folder='dashboard')
socketio = SocketIO(app, cors_allowed_origins="*")

# Global stats
stats = {
    "logs_per_sec": 0,
    "templates": 0,
    "drift": "None",
    "anomalies": 0,
    "high": 0,
    "medium": 0,
    "active_detector": "Static",
    "detector_reason": "Waiting for logs...",
    "detector_usage": {"Static": 0, "Adaptive": 0, "ML": 0},
    "recent_anomalies": [],
    "timeline": [],
    "volume_history": [],
    "anomaly_scores": []
}

# Kafka consumer thread
consumer_thread = None
running = False


def kafka_consumer_loop():
    """Consume from Kafka and emit via WebSocket."""
    global stats, running
    
    print("[Backend] Starting Kafka consumer...")
    
    try:
        consumer = KafkaConsumer(
            KAFKA_TOPIC_RAW_LOGS,
            bootstrap_servers=KAFKA_BROKER,
            auto_offset_reset='latest',
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            consumer_timeout_ms=1000
        )
    except Exception as e:
        print(f"[Backend] Kafka connection failed: {e}")
        return
    
    parser = DrainParser()
    detector = DynamicDecisionEngine()
    
    log_count = 0
    last_time = time.time()
    last_detector = None
    
    print("[Backend] Connected! Waiting for logs...")
    
    while running:
        try:
            messages = consumer.poll(timeout_ms=500)
            
            for tp, msgs in messages.items():
                for message in msgs:
                    data = message.value
                    raw_log = data.get('raw_log', '')
                    
                    # Parse log
                    parsed = parser.parse(raw_log)
                    log_data = {
                        "raw_log": raw_log,
                        "template_id": parsed["template_id"],
                        "template": parsed["template"]
                    }
                    
                    # Run detection
                    result = detector.detect(log_data)
                    log_count += 1
                    
                    # Update stats
                    stats["templates"] = parser.get_template_count()
                    
                    # Get detector info
                    det_stats = detector.get_stats()
                    stats["detector_usage"] = det_stats["detector_usage"]
                    
                    # Determine active detector from last log
                    if "[Static]" in result.reason:
                        stats["active_detector"] = "Static"
                        stats["detector_reason"] = "Error keywords detected"
                    elif "[ML]" in result.reason:
                        stats["active_detector"] = "LSTM"
                        stats["detector_reason"] = "Novel pattern detected"
                    elif "[Adaptive]" in result.reason:
                        stats["active_detector"] = "Adaptive"
                        stats["detector_reason"] = "Statistical analysis"
                    
                    # Update timeline on detector change
                    if stats["active_detector"] != last_detector:
                        stats["timeline"].insert(0, {
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "detector": stats["active_detector"]
                        })
                        stats["timeline"] = stats["timeline"][:5]
                        last_detector = stats["active_detector"]
                    
                    # Handle anomalies
                    if result.is_anomaly:
                        stats["anomalies"] += 1
                        if result.severity == "high":
                            stats["high"] += 1
                        else:
                            stats["medium"] += 1
                        
                        # Add to recent anomalies
                        stats["recent_anomalies"].insert(0, {
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "log": raw_log[:50] + "...",
                            "detector": stats["active_detector"],
                            "severity": result.severity
                        })
                        stats["recent_anomalies"] = stats["recent_anomalies"][:10]
                        
                        # Track anomaly score
                        stats["anomaly_scores"].append(result.confidence)
                        stats["anomaly_scores"] = stats["anomaly_scores"][-20:]
            
            # Calculate logs per second
            now = time.time()
            if now - last_time >= 1.0:
                stats["logs_per_sec"] = log_count
                stats["volume_history"].append(log_count)
                stats["volume_history"] = stats["volume_history"][-20:]
                log_count = 0
                last_time = now
                
                # Emit update to dashboard
                socketio.emit('update', stats)
            
        except Exception as e:
            print(f"[Backend] Error: {e}")
            time.sleep(1)
    
    consumer.close()
    print("[Backend] Consumer stopped")


@app.route('/')
def index():
    """Serve the dashboard."""
    return send_from_directory('dashboard', 'live.html')


@socketio.on('connect')
def handle_connect():
    """Handle new WebSocket connection."""
    print("[Backend] Dashboard connected")
    socketio.emit('update', stats)


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection."""
    print("[Backend] Dashboard disconnected")


def start_consumer():
    """Start the Kafka consumer thread."""
    global consumer_thread, running
    running = True
    consumer_thread = threading.Thread(target=kafka_consumer_loop, daemon=True)
    consumer_thread.start()


def stop_consumer():
    """Stop the Kafka consumer thread."""
    global running
    running = False


if __name__ == '__main__':
    print("=" * 60)
    print("Dashboard Backend Server")
    print("=" * 60)
    print(f"Kafka: {KAFKA_BROKER}")
    print(f"Topic: {KAFKA_TOPIC_RAW_LOGS}")
    print("=" * 60)
    print()
    print("Starting server at http://localhost:5000")
    print()
    
    start_consumer()
    
    try:
        socketio.run(app, host='0.0.0.0', port=5000, debug=False)
    finally:
        stop_consumer()
