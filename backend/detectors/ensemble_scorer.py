"""
Ensemble scorer for combining multiple detector results
"""
from typing import List, Optional

from backend.api.schemas import Detection, RiskLevel
from backend.config import get_settings
from backend.detectors.base import BaseDetector


class EnsembleScorer:
    """
    Combines results from multiple detectors using weighted scoring
    """
    
    def __init__(self, detectors: List[BaseDetector]):
        self.settings = get_settings()
        self.detectors = detectors
        
        # Risk level thresholds
        self.risk_thresholds = {
            RiskLevel.LOW: 0.3,
            RiskLevel.MEDIUM: 0.6,
            RiskLevel.HIGH: 0.8,
            RiskLevel.CRITICAL: 1.0,
        }
    
    async def analyze(
        self,
        prompt: str,
        context: Optional[str] = None,
    ) -> tuple[float, List[Detection], float]:
        """
        Analyze prompt using all available detectors
        
        Args:
            prompt: The prompt to analyze
            context: Optional context information
            
        Returns:
            Tuple of (overall_score, detections, confidence)
        """
        all_detections = []
        weighted_scores = []
        total_weight = 0.0
        
        # Run all detectors
        for detector in self.detectors:
            if not detector.is_available():
                continue
            
            detections = await detector.detect(prompt, context)
            
            if detections:
                # Calculate detector score
                max_score = max(d.risk_score for d in detections)
                weighted_scores.append(max_score * detector.weight)
                total_weight += detector.weight
                
                all_detections.extend(detections)
        
        # Calculate overall score
        if weighted_scores and total_weight > 0:
            overall_score = sum(weighted_scores) / total_weight
        else:
            overall_score = 0.0
        
        # Calculate confidence based on number of detections and agreement
        confidence = self._calculate_confidence(all_detections, len(self.detectors))
        
        # Merge overlapping detections
        merged_detections = self._merge_detections(all_detections)
        
        return overall_score, merged_detections, confidence
    
    def _calculate_confidence(
        self,
        detections: List[Detection],
        num_detectors: int,
    ) -> float:
        """
        Calculate confidence score based on detection agreement
        
        Args:
            detections: List of detections
            num_detectors: Number of detectors used
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        if not detections:
            return 0.5  # Neutral confidence when no detections
        
        # Base confidence on detection quality
        avg_confidence = sum(d.confidence for d in detections) / len(detections)
        
        # Boost confidence if multiple detections agree
        if len(detections) > 1:
            agreement_bonus = min(0.2, len(detections) * 0.05)
            avg_confidence = min(1.0, avg_confidence + agreement_bonus)
        
        return avg_confidence
    
    def _merge_detections(self, detections: List[Detection]) -> List[Detection]:
        """
        Merge overlapping detections, keeping the highest confidence one
        
        Args:
            detections: List of detections
            
        Returns:
            Merged list of detections
        """
        if not detections:
            return []
        
        # Sort by start position
        sorted_detections = sorted(detections, key=lambda d: d.start_position or 0)
        
        merged = []
        
        for detection in sorted_detections:
            if detection.start_position is None:
                merged.append(detection)
                continue
            
            # Check for overlap with existing detections
            found_overlap = False
            
            for existing in merged:
                if existing.start_position is None:
                    continue
                
                # Check overlap
                if (detection.start_position <= (existing.end_position or 0) and
                    (detection.end_position or 0) >= existing.start_position):
                    # Keep the higher confidence one
                    if detection.confidence > existing.confidence:
                        merged.remove(existing)
                        merged.append(detection)
                    found_overlap = True
                    break
            
            if not found_overlap:
                merged.append(detection)
        
        return merged
    
    def get_risk_level(self, score: float) -> RiskLevel:
        """
        Convert numeric score to risk level
        
        Args:
            score: Numeric score (0.0 to 1.0)
            
        Returns:
            Risk level
        """
        if score < self.risk_thresholds[RiskLevel.LOW]:
            return RiskLevel.LOW
        elif score < self.risk_thresholds[RiskLevel.MEDIUM]:
            return RiskLevel.MEDIUM
        elif score < self.risk_thresholds[RiskLevel.HIGH]:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def get_detector_weights(self) -> dict[str, float]:
        """
        Get weights of all detectors
        
        Returns:
            Dictionary of detector names and weights
        """
        return {
            detector.name: detector.weight
            for detector in self.detectors
            if detector.is_available()
        }
