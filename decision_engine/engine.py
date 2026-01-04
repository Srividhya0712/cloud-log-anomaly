"""
Decision Engine - Combines multiple detectors for robust anomaly detection

Strategies:
- Majority Voting: Anomaly if 2+ detectors agree
- Weighted Voting: Weighted sum of detector scores
- Any: Anomaly if ANY detector flags
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from detectors.base import BaseDetector, DetectionResult
from detectors.static import StaticDetector
from detectors.adaptive import AdaptiveDetector
from detectors.ml_detector import MLDetector


class DecisionEngine(BaseDetector):
    """
    Combines Static, Adaptive, and ML detectors using configurable strategies.
    """
    
    # Detector weights for weighted voting
    WEIGHTS = {
        "StaticDetector": 0.4,
        "AdaptiveDetector": 0.2,
        "MLDetector": 0.4,
    }
    
    def __init__(self, strategy: str = "majority", ml_model_path: str = None):
        """
        Args:
            strategy: 'majority', 'weighted', 'any', or 'all'
            ml_model_path: Path to trained ML model
        """
        super().__init__(name="DecisionEngine")
        self.strategy = strategy
        
        # Initialize all detectors
        self.static = StaticDetector()
        self.adaptive = AdaptiveDetector()
        
        # ML detector with optional model path
        if ml_model_path is None:
            ml_model_path = "training/lstm_autoencoder.keras"
        self.ml = MLDetector(model_path=ml_model_path if os.path.exists(ml_model_path) else None)
        
        self.detectors = [self.static, self.adaptive, self.ml]
        print(f"[DecisionEngine] Strategy: {strategy}")
        print(f"[DecisionEngine] Detectors: Static, Adaptive, ML")
    
    def detect(self, log_data: dict) -> DetectionResult:
        """
        Run all detectors and combine results based on strategy.
        """
        # Get results from all detectors
        results = {}
        for detector in self.detectors:
            results[detector.name] = detector.detect(log_data)
        
        # Apply strategy
        if self.strategy == "majority":
            return self._majority_voting(results)
        elif self.strategy == "weighted":
            return self._weighted_voting(results)
        elif self.strategy == "any":
            return self._any_voting(results)
        elif self.strategy == "all":
            return self._all_voting(results)
        else:
            return self._majority_voting(results)
    
    def _majority_voting(self, results: dict) -> DetectionResult:
        """Anomaly if 2+ detectors agree."""
        votes = sum(1 for r in results.values() if r.is_anomaly)
        
        if votes >= 2:
            # Get reasons from agreeing detectors
            agreeing = [name for name, r in results.items() if r.is_anomaly]
            
            # Use highest confidence and severity
            max_conf = max(r.confidence for r in results.values() if r.is_anomaly)
            severities = [r.severity for r in results.values() if r.is_anomaly]
            max_sev = 'high' if 'high' in severities else ('medium' if 'medium' in severities else 'low')
            
            return DetectionResult(
                is_anomaly=True,
                confidence=max_conf,
                severity=max_sev,
                reason=f"Majority ({votes}/3): {', '.join(agreeing)}",
                detector_name=self.name
            )
        
        return DetectionResult(
            is_anomaly=False,
            confidence=0.1,
            severity='low',
            reason=f"No majority ({votes}/3 agree)",
            detector_name=self.name
        )
    
    def _weighted_voting(self, results: dict) -> DetectionResult:
        """Weighted sum of detector scores."""
        weighted_score = 0.0
        
        for name, result in results.items():
            weight = self.WEIGHTS.get(name, 0.33)
            if result.is_anomaly:
                weighted_score += weight * result.confidence
        
        # Threshold for weighted voting
        threshold = 0.35
        
        if weighted_score >= threshold:
            agreeing = [name for name, r in results.items() if r.is_anomaly]
            severities = [r.severity for r in results.values() if r.is_anomaly]
            max_sev = 'high' if 'high' in severities else ('medium' if 'medium' in severities else 'low')
            
            return DetectionResult(
                is_anomaly=True,
                confidence=min(0.95, weighted_score),
                severity=max_sev,
                reason=f"Weighted score: {weighted_score:.2f} ({', '.join(agreeing)})",
                detector_name=self.name
            )
        
        return DetectionResult(
            is_anomaly=False,
            confidence=weighted_score,
            severity='low',
            reason=f"Weighted score: {weighted_score:.2f} (below threshold)",
            detector_name=self.name
        )
    
    def _any_voting(self, results: dict) -> DetectionResult:
        """Anomaly if ANY detector flags."""
        for name, result in results.items():
            if result.is_anomaly:
                return DetectionResult(
                    is_anomaly=True,
                    confidence=result.confidence,
                    severity=result.severity,
                    reason=f"Any: {name} flagged",
                    detector_name=self.name
                )
        
        return DetectionResult(
            is_anomaly=False,
            confidence=0.1,
            severity='low',
            reason="No detector flagged",
            detector_name=self.name
        )
    
    def _all_voting(self, results: dict) -> DetectionResult:
        """Anomaly only if ALL detectors agree."""
        all_agree = all(r.is_anomaly for r in results.values())
        
        if all_agree:
            max_conf = max(r.confidence for r in results.values())
            return DetectionResult(
                is_anomaly=True,
                confidence=max_conf,
                severity='high',
                reason="All 3 detectors agree",
                detector_name=self.name
            )
        
        votes = sum(1 for r in results.values() if r.is_anomaly)
        return DetectionResult(
            is_anomaly=False,
            confidence=0.1,
            severity='low',
            reason=f"Not all agree ({votes}/3)",
            detector_name=self.name
        )


if __name__ == "__main__":
    print("Testing Decision Engine")
    print("=" * 60)
    
    engine = DecisionEngine(strategy="majority")
    
    # Test logs
    test_logs = [
        {"raw_log": "ERROR: Connection failed", "template_id": 1},
        {"raw_log": "Normal log entry", "template_id": 2},
        {"raw_log": "FATAL: System crash", "template_id": 3},
    ]
    
    for i, log in enumerate(test_logs):
        result = engine.detect(log)
        status = "🚨 ANOMALY" if result.is_anomaly else "✓ Normal"
        print(f"Log #{i}: {status} - {result.reason}")
