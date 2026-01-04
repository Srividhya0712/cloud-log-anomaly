"""
Dynamic Decision Engine - Intelligently switches between detectors

Research Questions:
Q1. Does dynamic switching improve detection efficiency?
Q2. Does it reduce false alarms under drift?
Q3. Does it avoid unnecessary use of expensive ML models?

Goal: Prove that dynamic switching outperforms any single detector alone.
"""

import os
import sys
import re
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from detectors.base import BaseDetector, DetectionResult
from detectors.static import StaticDetector
from detectors.adaptive import AdaptiveDetector
from detectors.ml_detector import MLDetector


class DynamicDecisionEngine(BaseDetector):
    """
    Dynamically selects the best detector based on log characteristics.
    
    Selection Logic:
    1. If log contains known error keywords → Use Static (fast, accurate)
    2. If log format is unfamiliar/novel → Use ML (complex patterns)
    3. Otherwise → Use Adaptive (baseline, statistical)
    
    Tracks:
    - Which detector was used for each log
    - Execution time per detector
    - Detection rate by detector
    """
    
    # Known error keywords for Static detector
    ERROR_KEYWORDS = re.compile(
        r'\b(ERROR|FATAL|WARN|WARNING|Exception|failed|timeout|crash|corrupt)\b',
        re.IGNORECASE
    )
    
    def __init__(self, ml_model_path: str = None):
        super().__init__(name="DynamicDecisionEngine")
        
        # Initialize detectors
        self.static = StaticDetector()
        self.adaptive = AdaptiveDetector()
        
        if ml_model_path is None:
            ml_model_path = "training/lstm_autoencoder.keras"
        self.ml = MLDetector(model_path=ml_model_path if os.path.exists(ml_model_path) else None)
        
        # Track known templates (for novelty detection)
        self.known_templates = set()
        self.template_counts = {}
        
        # Statistics for research questions
        self.stats = {
            "total_logs": 0,
            "detector_usage": {"Static": 0, "Adaptive": 0, "ML": 0},
            "detector_anomalies": {"Static": 0, "Adaptive": 0, "ML": 0},
            "detector_time_ms": {"Static": 0.0, "Adaptive": 0.0, "ML": 0.0},
            "ml_calls_avoided": 0,
        }
        
        print("[DynamicEngine] Initialized with dynamic detector switching")
    
    def _has_error_keywords(self, raw_log: str) -> bool:
        """Check if log contains known error keywords."""
        return bool(self.ERROR_KEYWORDS.search(raw_log))
    
    def _is_novel_template(self, template_id: int) -> bool:
        """Check if template is novel (rarely seen)."""
        if template_id not in self.template_counts:
            self.template_counts[template_id] = 0
        
        self.template_counts[template_id] += 1
        
        # First 3 occurrences of a template are considered novel
        return self.template_counts[template_id] <= 3
    
    def _select_detector(self, log_data: dict) -> tuple:
        """
        Dynamically select the best detector for this log.
        
        Returns: (detector, detector_name, selection_reason)
        """
        raw_log = log_data.get('raw_log', '')
        template_id = log_data.get('template_id', 0)
        
        # Rule 1: Known error patterns → Static (fast, reliable)
        if self._has_error_keywords(raw_log):
            self.stats["ml_calls_avoided"] += 1
            return self.static, "Static", "Contains error keywords"
        
        # Rule 2: Novel template → ML (detect unknown patterns)
        if self._is_novel_template(template_id):
            return self.ml, "ML", "Novel template detected"
        
        # Rule 3: Default → Adaptive (efficient baseline)
        self.stats["ml_calls_avoided"] += 1
        return self.adaptive, "Adaptive", "Standard log pattern"
    
    def detect(self, log_data: dict) -> DetectionResult:
        """
        Dynamically select detector and run detection.
        """
        self.stats["total_logs"] += 1
        
        # Select appropriate detector
        detector, det_name, reason = self._select_detector(log_data)
        
        # Track usage
        self.stats["detector_usage"][det_name] += 1
        
        # Time the detection
        start_time = time.time()
        result = detector.detect(log_data)
        elapsed_ms = (time.time() - start_time) * 1000
        
        self.stats["detector_time_ms"][det_name] += elapsed_ms
        
        # Track anomalies by detector
        if result.is_anomaly:
            self.stats["detector_anomalies"][det_name] += 1
        
        # Enhance result with switching info
        return DetectionResult(
            is_anomaly=result.is_anomaly,
            confidence=result.confidence,
            severity=result.severity,
            reason=f"[{det_name}] {result.reason}",
            detector_name=self.name
        )
    
    def get_stats(self) -> dict:
        """Get detailed statistics for research analysis."""
        stats = self.stats.copy()
        
        # Calculate derived metrics
        total = stats["total_logs"] or 1
        
        stats["detector_usage_pct"] = {
            k: f"{v/total*100:.1f}%" 
            for k, v in stats["detector_usage"].items()
        }
        
        stats["ml_avoidance_rate"] = f"{stats['ml_calls_avoided']/total*100:.1f}%"
        
        stats["avg_time_ms"] = {
            k: f"{v/(stats['detector_usage'][k] or 1):.2f}ms"
            for k, v in stats["detector_time_ms"].items()
        }
        
        return stats
    
    def print_stats(self):
        """Print formatted statistics."""
        stats = self.get_stats()
        
        print("\n" + "=" * 60)
        print("DYNAMIC DECISION ENGINE - STATISTICS")
        print("=" * 60)
        print(f"Total logs processed: {stats['total_logs']}")
        print()
        print("Detector Usage:")
        for det, count in stats["detector_usage"].items():
            pct = stats["detector_usage_pct"][det]
            anomalies = stats["detector_anomalies"][det]
            avg_time = stats["avg_time_ms"][det]
            print(f"  {det:10} | Used: {count:4} ({pct:5}) | Anomalies: {anomalies:3} | Avg time: {avg_time}")
        print()
        print(f"ML calls avoided (Q3): {stats['ml_calls_avoided']} ({stats['ml_avoidance_rate']})")
        print("=" * 60)


if __name__ == "__main__":
    print("Testing Dynamic Decision Engine")
    print("=" * 60)
    
    engine = DynamicDecisionEngine()
    
    # Test various log types
    test_logs = [
        {"raw_log": "ERROR: Connection failed to database", "template_id": 1},
        {"raw_log": "User login successful", "template_id": 2},
        {"raw_log": "FATAL: Out of memory exception", "template_id": 3},
        {"raw_log": "Request processed in 50ms", "template_id": 4},
        {"raw_log": "New template never seen before xyz", "template_id": 99},
        {"raw_log": "Normal operation completed", "template_id": 2},
        {"raw_log": "Normal operation completed", "template_id": 2},
        {"raw_log": "Normal operation completed", "template_id": 2},
        {"raw_log": "WARNING: Disk space low", "template_id": 5},
    ]
    
    for i, log in enumerate(test_logs):
        result = engine.detect(log)
        status = "🚨 ANOMALY" if result.is_anomaly else "✓ Normal"
        print(f"Log #{i}: {status} - {result.reason}")
    
    engine.print_stats()
