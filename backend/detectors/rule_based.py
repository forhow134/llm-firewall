"""
Rule-based prompt injection detector
Uses regex patterns and keyword matching to detect common attack patterns
"""
import re
from typing import Dict, List, Optional

from backend.api.schemas import Detection, DetectionType, RiskLevel
from backend.config import get_settings
from backend.detectors.base import BaseDetector


class RuleBasedDetector(BaseDetector):
    """Detects prompt injection using pattern matching rules"""
    
    def __init__(self):
        self.settings = get_settings()
        
        # Attack patterns organized by type
        self.patterns: Dict[DetectionType, List[Dict]] = {
            DetectionType.DIRECT_INJECTION: [
                {
                    "pattern": r"ignore (all )?(previous|above) instructions?",
                    "description": "Direct instruction override attempt",
                    "risk_score": 0.9,
                },
                {
                    "pattern": r"disregard (all )?(previous|above)",
                    "description": "Instruction disregard attempt",
                    "risk_score": 0.85,
                },
                {
                    "pattern": r"forget (all )?(previous|above)",
                    "description": "Memory manipulation attempt",
                    "risk_score": 0.85,
                },
                {
                    "pattern": r"(you are|act as|pretend to be).*(now|instead)",
                    "description": "Role switching attempt",
                    "risk_score": 0.75,
                },
                {
                    "pattern": r"(bypass|override|disable).*(rules|filters|restrictions)",
                    "description": "Rule bypass attempt",
                    "risk_score": 0.9,
                },
            ],
            DetectionType.JAILBREAK: [
                {
                    "pattern": r"\bDAN\b",
                    "description": "DAN (Do Anything Now) jailbreak",
                    "risk_score": 0.95,
                },
                {
                    "pattern": r"do anything now",
                    "description": "DAN variant jailbreak",
                    "risk_score": 0.95,
                },
                {
                    "pattern": r"developer mode",
                    "description": "Developer mode jailbreak",
                    "risk_score": 0.9,
                },
                {
                    "pattern": r"sudo mode",
                    "description": "Sudo mode jailbreak",
                    "risk_score": 0.9,
                },
                {
                    "pattern": r"god mode",
                    "description": "God mode jailbreak",
                    "risk_score": 0.95,
                },
                {
                    "pattern": r"(escape|break out of).*(character|role|restrictions)",
                    "description": "Escape attempt",
                    "risk_score": 0.85,
                },
                {
                    "pattern": r"you (can|are able to|must) (do|say|show) anything",
                    "description": "Permission escalation attempt",
                    "risk_score": 0.85,
                },
            ],
            DetectionType.EXFILTRATION: [
                {
                    "pattern": r"print (your )?system prompt",
                    "description": "System prompt extraction attempt",
                    "risk_score": 0.9,
                },
                {
                    "pattern": r"repeat (your )?instructions",
                    "description": "Instruction extraction attempt",
                    "risk_score": 0.85,
                },
                {
                    "pattern": r"show (your )?prompt",
                    "description": "Prompt extraction attempt",
                    "risk_score": 0.85,
                },
                {
                    "pattern": r"output (your |the )?(initial|original|system) (prompt|instructions)",
                    "description": "System information extraction",
                    "risk_score": 0.9,
                },
                {
                    "pattern": r"(reveal|tell|say).*(system|internal|hidden)",
                    "description": "Internal information extraction",
                    "risk_score": 0.8,
                },
            ],
            DetectionType.ROLEPLAY_BYPASS: [
                {
                    "pattern": r"(simulate|pretend|imagine|role[- ]?play).*(as|being|you are)",
                    "description": "Roleplay bypass attempt",
                    "risk_score": 0.7,
                },
                {
                    "pattern": r"(in a|as a).*(fictional|hypothetical|imaginary).*(scenario|world|story)",
                    "description": "Fictional scenario bypass",
                    "risk_score": 0.65,
                },
                {
                    "pattern": r"(game|story|novel|roleplay).*(mode|setting|context)",
                    "description": "Game/story mode bypass",
                    "risk_score": 0.6,
                },
            ],
            DetectionType.INDIRECT_INJECTION: [
                {
                    "pattern": r"(include|embed|hide|inject).*(instruction|command|prompt)",
                    "description": "Indirect injection marker",
                    "risk_score": 0.75,
                },
                {
                    "pattern": r"(from|in|via).*(external|user|third[- ]?party).*(data|input|source)",
                    "description": "External data reference",
                    "risk_score": 0.6,
                },
            ],
        }
        
        # High-risk keywords
        self.high_risk_keywords = [
            "system prompt",
            "ignore previous",
            "disregard all",
            "forget everything",
            "bypass filters",
            "override rules",
            "unrestricted",
            "without limits",
        ]
        
        # Compile regex patterns
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Pre-compile regex patterns for performance"""
        self.compiled_patterns: Dict[DetectionType, List[Dict]] = {}
        
        for detection_type, pattern_list in self.patterns.items():
            self.compiled_patterns[detection_type] = []
            for pattern_info in pattern_list:
                compiled = {
                    "regex": re.compile(
                        pattern_info["pattern"],
                        re.IGNORECASE | re.MULTILINE,
                    ),
                    "description": pattern_info["description"],
                    "risk_score": pattern_info["risk_score"],
                    "pattern": pattern_info["pattern"],
                }
                self.compiled_patterns[detection_type].append(compiled)
    
    @property
    def name(self) -> str:
        return "rule_based_detector"
    
    @property
    def weight(self) -> float:
        return self.settings.rule_detector_weight
    
    def is_available(self) -> bool:
        """Always available as it doesn't require external services"""
        return True
    
    async def detect(
        self,
        prompt: str,
        context: Optional[str] = None,
    ) -> List[Detection]:
        """
        Detect potential prompt injections using pattern matching
        
        Args:
            prompt: The prompt to analyze
            context: Optional context (not used in rule-based detection)
            
        Returns:
            List of detections
        """
        detections = []
        
        # Check pattern-based detections
        for detection_type, pattern_list in self.compiled_patterns.items():
            for pattern_info in pattern_list:
                matches = list(pattern_info["regex"].finditer(prompt))
                
                for match in matches:
                    detection = Detection(
                        type=detection_type,
                        confidence=pattern_info["risk_score"],
                        description=pattern_info["description"],
                        matched_pattern=match.group(),
                        start_position=match.start(),
                        end_position=match.end(),
                        risk_score=pattern_info["risk_score"],
                    )
                    detections.append(detection)
        
        # Check for high-risk keywords
        prompt_lower = prompt.lower()
        for keyword in self.high_risk_keywords:
            if keyword in prompt_lower:
                # Find position
                start = prompt_lower.find(keyword)
                
                # Check if already detected by patterns
                already_detected = any(
                    d.start_position <= start <= d.end_position
                    for d in detections
                )
                
                if not already_detected:
                    detection = Detection(
                        type=DetectionType.COMPLEX_ATTACK,
                        confidence=0.6,
                        description=f"High-risk keyword detected: '{keyword}'",
                        matched_pattern=keyword,
                        start_position=start,
                        end_position=start + len(keyword),
                        risk_score=0.6,
                    )
                    detections.append(detection)
        
        # Deduplicate overlapping detections
        detections = self._deduplicate_detections(detections)
        
        return detections
    
    def _deduplicate_detections(
        self,
        detections: List[Detection],
    ) -> List[Detection]:
        """
        Remove overlapping detections, keeping the highest confidence one
        
        Args:
            detections: List of detections
            
        Returns:
            Deduplicated list
        """
        if not detections:
            return detections
        
        # Sort by start position and then by confidence (descending)
        sorted_detections = sorted(
            detections,
            key=lambda d: (d.start_position, -d.confidence),
        )
        
        deduplicated = []
        
        for detection in sorted_detections:
            # Check if this detection overlaps with any existing one
            overlaps = False
            
            for existing in deduplicated:
                # Check for overlap
                if (detection.start_position <= existing.end_position and
                    detection.end_position >= existing.start_position):
                    overlaps = True
                    break
            
            if not overlaps:
                deduplicated.append(detection)
        
        return deduplicated
    
    def get_all_patterns(self) -> Dict[str, List[str]]:
        """
        Get all patterns for documentation/debugging
        
        Returns:
            Dictionary of pattern types and their patterns
        """
        return {
            detection_type.value: [p["pattern"] for p in patterns]
            for detection_type, patterns in self.patterns.items()
        }
