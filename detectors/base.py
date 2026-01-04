"""
Base Detector Interface

Abstract base class that all detectors must implement.
This ensures consistent interface across static, adaptive, and ML detectors.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class DetectionResult:
    """
    Standard result returned by all detectors.
    
    Attributes:
        is_anomaly: Whether the log is detected as anomalous
        confidence: Confidence score (0.0 to 1.0)
        severity: Severity level ('low', 'medium', 'high')
        reason: Human-readable explanation of detection
        detector_name: Name of the detector that made this detection
    """
    is_anomaly: bool
    confidence: float
    severity: str  # 'low', 'medium', 'high'
    reason: str
    detector_name: str


class BaseDetector(ABC):
    """
    Abstract base class for all anomaly detectors.
    
    All detectors (static, adaptive, ML) must inherit from this class
    and implement the detect() method.
    """
    
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def detect(self, log_data: dict) -> DetectionResult:
        """
        Analyze a log entry and determine if it's anomalous.
        
        Args:
            log_data: Dictionary containing:
                - raw_log: Original log string
                - template_id: Drain3 template ID
                - template: Extracted template pattern
                
        Returns:
            DetectionResult with anomaly information
        """
        pass
    
    def __repr__(self):
        return f"{self.__class__.__name__}(name='{self.name}')"
