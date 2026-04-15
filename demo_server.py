"""
Standalone Dashboard Demo Server

Runs without Kafka - uses real BGL logs for demonstration.
Shows the dashboard UI with live anomaly detection.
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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

# Demo thread
demo_thread = None
running = False


def load_bgl_logs():
    """Load logs from BGL dataset."""
    logs = []
    bgl_path = "loghub-master/BGL/BGL_2k.log"
    
    if os.path.exists(bgl_path):
        with open(bgl_path, 'r', encoding='utf-8') as f:
            for line in f:
                logs.append(line.strip())
    else:
        # Fallback sample logs
        logs = [
            "- 1117838570 2005.06.03 R02-M1-N0-C:J12-U11 RAS KERNEL INFO instruction cache parity error corrected",
            "- 1117838573 2005.06.03 R02-M1-N0-C:J12-U11 RAS KERNEL INFO generating core.2275",
            "KERNDTLB 1118536327 2005.06.11 R30-M0-N9-C:J16-U01 RAS KERNEL FATAL data TLB error interrupt",
            "- 1118709403 2005.06.13 R10-M1-N5-C:J15-U11 RAS KERNEL FATAL data storage interrupt",
            "081109 203518 148 INFO dfs.DataNode: Receiving block blk_123456789",
            "081109 203519 149 ERROR dfs.DataNode: Failed to receive block",
            "FATAL: Out of memory error in process manager",
        ] * 50
    
    return logs


def demo_loop():
    """Process logs and emit to dashboard."""
    global stats, running
    
    print("[Demo] Loading BGL logs...")
    logs = load_bgl_logs()
    print(f"[Demo] Loaded {len(logs)} logs")
    
    parser = DrainParser()
    detector = DynamicDecisionEngine()
    
    log_count = 0
    last_time = time.time()
    last_detector = None
    log_index = 0
    
    print("[Demo] Starting demo - processing logs...")
    
    while running:
        try:
            # Get next log (loop through dataset)
            raw_log = logs[log_index % len(logs)]
            log_index += 1
            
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
            
            # Determine active detector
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
            
            # Calculate logs per second and emit every second
            now = time.time()
            if now - last_time >= 1.0:
                stats["logs_per_sec"] = log_count
                stats["volume_history"].append(log_count)
                stats["volume_history"] = stats["volume_history"][-20:]
                log_count = 0
                last_time = now
                
                # Emit update to dashboard
                socketio.emit('update', stats)
            
            # Control processing speed (simulate ~10 logs/sec)
            time.sleep(0.1)
            
        except Exception as e:
            print(f"[Demo] Error: {e}")
            time.sleep(1)
    
    print("[Demo] Stopped")


@app.route('/')
def index():
    """Serve the dashboard."""
    return send_from_directory('dashboard', 'live.html')


@socketio.on('connect')
def handle_connect():
    """Handle new WebSocket connection."""
    print("[Demo] Dashboard connected")
    socketio.emit('update', stats)


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection."""
    print("[Demo] Dashboard disconnected")


def start_demo():
    """Start the demo thread."""
    global demo_thread, running
    running = True
    demo_thread = threading.Thread(target=demo_loop, daemon=True)
    demo_thread.start()


def stop_demo():
    """Stop the demo thread."""
    global running
    running = False


if __name__ == '__main__':
    print("=" * 60)
    print("STANDALONE DASHBOARD DEMO")
    print("=" * 60)
    print()
    print("This demo runs WITHOUT Kafka!")
    print("Uses real BGL logs for demonstration.")
    print()
    print("Dashboard URL: http://localhost:5000")
    print()
    print("=" * 60)
    
    start_demo()
    
    try:
        socketio.run(app, host='0.0.0.0', port=5000, debug=False)
    finally:
        stop_demo()
