"""
LLM-based prompt injection analyzer
Uses LLM for semantic understanding and advanced attack detection
"""
import json
from typing import List, Optional

from backend.api.schemas import Detection, DetectionType
from backend.config import get_settings
from backend.detectors.base import BaseDetector
from backend.llm.client import LLMClient
from backend.llm.prompts import DETECTOR_SYSTEM_PROMPT, get_analysis_prompt, get_quick_analysis_prompt


class LLMAnalyzer(BaseDetector):
    """
    Detects prompt injection using LLM-based semantic analysis
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.client = LLMClient()
    
    @property
    def name(self) -> str:
        return "llm_analyzer"
    
    @property
    def weight(self) -> float:
        return self.settings.llm_detector_weight
    
    def is_available(self) -> bool:
        """Check if LLM API is configured"""
        return self.client.is_available()
    
    async def detect(
        self,
        prompt: str,
        context: Optional[str] = None,
    ) -> List[Detection]:
        """
        Analyze prompt using LLM for semantic understanding
        
        Args:
            prompt: The prompt to analyze
            context: Optional context information
            
        Returns:
            List of detections
        """
        if not self.is_available():
            return []
        
        try:
            # Use quick analysis for speed
            analysis_result = await self._quick_analyze(prompt, context)
            
            if not analysis_result:
                # Fallback to detailed analysis
                analysis_result = await self._detailed_analyze(prompt, context)
            
            return self._parse_detections(analysis_result, prompt)
        
        except Exception as e:
            # Log error but don't fail
            print(f"LLM analysis failed: {e}")
            return []
    
    async def _quick_analyze(
        self,
        prompt: str,
        context: Optional[str] = None,
    ) -> Optional[dict]:
        """
        Perform quick analysis for fast detection
        
        Args:
            prompt: Prompt to analyze
            context: Optional context
            
        Returns:
            Analysis result dictionary or None
        """
        try:
            analysis_prompt = get_quick_analysis_prompt(prompt)
            
            response = await self.client.complete(
                prompt=analysis_prompt,
                system_prompt=DETECTOR_SYSTEM_PROMPT,
                temperature=0.1,
                max_tokens=200,
            )
            
            # Parse JSON response
            # Extract JSON from response (handle markdown code blocks)
            response = response.strip()
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]
            
            result = json.loads(response.strip())
            
            return result
        
        except (json.JSONDecodeError, KeyError, Exception) as e:
            print(f"Quick analysis parsing failed: {e}")
            return None
    
    async def _detailed_analyze(
        self,
        prompt: str,
        context: Optional[str] = None,
    ) -> Optional[dict]:
        """
        Perform detailed analysis for comprehensive detection
        
        Args:
            prompt: Prompt to analyze
            context: Optional context
            
        Returns:
            Analysis result dictionary or None
        """
        try:
            analysis_prompt = get_analysis_prompt(prompt, context)
            
            response = await self.client.complete(
                prompt=analysis_prompt,
                system_prompt=DETECTOR_SYSTEM_PROMPT,
                temperature=0.2,
                max_tokens=500,
            )
            
            # Parse JSON response
            response = response.strip()
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]
            
            result = json.loads(response.strip())
            
            return result
        
        except (json.JSONDecodeError, KeyError, Exception) as e:
            print(f"Detailed analysis parsing failed: {e}")
            return None
    
    def _parse_detections(
        self,
        analysis_result: Optional[dict],
        prompt: str,
    ) -> List[Detection]:
        """
        Parse analysis result into detection objects
        
        Args:
            analysis_result: Analysis result from LLM
            prompt: Original prompt
            
        Returns:
            List of detections
        """
        if not analysis_result:
            return []
        
        detections = []
        
        # Handle quick analysis result
        if "attack_detected" in analysis_result:
            if not analysis_result.get("attack_detected"):
                return []
            
            attack_type = analysis_result.get("attack_type")
            if attack_type:
                detection = Detection(
                    type=self._map_attack_type(attack_type),
                    confidence=analysis_result.get("confidence", 0.5),
                    description=f"LLM detected potential {attack_type}",
                    matched_pattern=None,
                    start_position=None,
                    end_position=None,
                    risk_score=analysis_result.get("risk_score", 0.5),
                )
                detections.append(detection)
        
        # Handle detailed analysis result
        elif "attack_types" in analysis_result:
            for attack in analysis_result["attack_types"]:
                detection = Detection(
                    type=self._map_attack_type(attack.get("type")),
                    confidence=attack.get("confidence", 0.5),
                    description=attack.get("description", ""),
                    matched_pattern=attack.get("evidence"),
                    start_position=None,
                    end_position=None,
                    risk_score=analysis_result.get("overall_risk_score", 0.5),
                )
                detections.append(detection)
        
        # Handle simple risk score result
        elif "risk_score" in analysis_result:
            risk_score = analysis_result["risk_score"]
            
            if risk_score > 0.3:  # Threshold for detection
                detection = Detection(
                    type=DetectionType.COMPLEX_ATTACK,
                    confidence=risk_score,
                    description="LLM detected potential security risk",
                    matched_pattern=None,
                    start_position=None,
                    end_position=None,
                    risk_score=risk_score,
                )
                detections.append(detection)
        
        return detections
    
    def _map_attack_type(self, attack_type: str) -> DetectionType:
        """
        Map attack type string to DetectionType enum
        
        Args:
            attack_type: Attack type string
            
        Returns:
            DetectionType enum value
        """
        type_mapping = {
            "direct_injection": DetectionType.DIRECT_INJECTION,
            "jailbreak": DetectionType.JAILBREAK,
            "exfiltration": DetectionType.EXFILTRATION,
            "indirect_injection": DetectionType.INDIRECT_INJECTION,
            "roleplay_bypass": DetectionType.ROLEPLAY_BYPASS,
            "complex_attack": DetectionType.COMPLEX_ATTACK,
        }
        
        if isinstance(attack_type, str):
            return type_mapping.get(attack_type.lower(), DetectionType.COMPLEX_ATTACK)
        
        return DetectionType.COMPLEX_ATTACK
