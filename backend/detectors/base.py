"""
Base detector interface
"""
from abc import ABC, abstractmethod
from typing import List

from backend.api.schemas import Detection


class BaseDetector(ABC):
    """Abstract base class for all detectors"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Detector name"""
        pass
    
    @property
    @abstractmethod
    def weight(self) -> float:
        """Detector weight in ensemble scoring (0.0 to 1.0)"""
        pass
    
    @abstractmethod
    async def detect(self, prompt: str, context: str = None) -> List[Detection]:
        """
        Analyze prompt for potential threats
        
        Args:
            prompt: The prompt to analyze
            context: Optional context information
            
        Returns:
            List of detections
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if detector is available and properly configured
        
        Returns:
            True if detector can be used
        """
        pass
