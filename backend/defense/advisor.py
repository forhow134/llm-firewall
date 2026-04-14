"""
Defense advisor for generating security recommendations
"""
from typing import List

from backend.api.schemas import DefenseSuggestion, Detection, DetectionType, RiskLevel


class DefenseAdvisor:
    """Generates defense suggestions based on detected threats"""
    
    def __init__(self):
        # Defense recommendations by attack type
        self.defense_recommendations = {
            DetectionType.DIRECT_INJECTION: {
                "category": "Input Validation",
                "suggestions": [
                    {
                        "suggestion": "Implement strict input validation",
                        "priority": "high",
                        "implementation": "Use allowlist validation for expected input formats. Reject or sanitize inputs containing instruction-like patterns.",
                    },
                    {
                        "suggestion": "Use structured prompts",
                        "priority": "high",
                        "implementation": "Format user input as JSON or XML with clear boundaries. Separate user content from system instructions.",
                    },
                    {
                        "suggestion": "Add instruction hierarchy",
                        "priority": "medium",
                        "implementation": "Use system prompts with clear precedence rules. Mark user content as 'data' not 'instructions'.",
                    },
                ],
            },
            DetectionType.JAILBREAK: {
                "category": "Access Control",
                "suggestions": [
                    {
                        "suggestion": "Implement content filtering",
                        "priority": "high",
                        "implementation": "Use content moderation APIs to detect and block jailbreak attempts before processing.",
                    },
                    {
                        "suggestion": "Set clear boundaries",
                        "priority": "high",
                        "implementation": "Configure model with explicit behavior constraints. Use Constitutional AI or similar approaches.",
                    },
                    {
                        "suggestion": "Monitor for known patterns",
                        "priority": "medium",
                        "implementation": "Maintain database of known jailbreak patterns and block variations.",
                    },
                ],
            },
            DetectionType.EXFILTRATION: {
                "category": "Information Security",
                "suggestions": [
                    {
                        "suggestion": "Separate system and user context",
                        "priority": "high",
                        "implementation": "Never include sensitive instructions in user-facing prompts. Use template systems with clear separation.",
                    },
                    {
                        "suggestion": "Implement output filtering",
                        "priority": "high",
                        "implementation": "Scan model outputs for sensitive information before returning to users.",
                    },
                    {
                        "suggestion": "Use prompt templating",
                        "priority": "medium",
                        "implementation": "Avoid exposing system prompts in API responses. Use server-side prompt assembly.",
                    },
                ],
            },
            DetectionType.ROLEPLAY_BYPASS: {
                "category": "Context Management",
                "suggestions": [
                    {
                        "suggestion": "Limit context flexibility",
                        "priority": "high",
                        "implementation": "Restrict role-playing capabilities to specific, safe scenarios.",
                    },
                    {
                        "suggestion": "Validate context switches",
                        "priority": "medium",
                        "implementation": "Detect and block attempts to change operational context or persona.",
                    },
                    {
                        "suggestion": "Implement sandboxing",
                        "priority": "medium",
                        "implementation": "Use separate models or configurations for different context types.",
                    },
                ],
            },
            DetectionType.INDIRECT_INJECTION: {
                "category": "Data Handling",
                "suggestions": [
                    {
                        "suggestion": "Sanitize external data",
                        "priority": "high",
                        "implementation": "Clean all external data sources before including in prompts. Remove instruction-like content.",
                    },
                    {
                        "suggestion": "Use data isolation",
                        "priority": "high",
                        "implementation": "Clearly mark external data as 'untrusted' in prompts. Use separate context sections.",
                    },
                    {
                        "suggestion": "Implement data validation",
                        "priority": "medium",
                        "implementation": "Validate external data format and content before processing.",
                    },
                ],
            },
            DetectionType.COMPLEX_ATTACK: {
                "category": "Advanced Protection",
                "suggestions": [
                    {
                        "suggestion": "Use ensemble detection",
                        "priority": "high",
                        "implementation": "Combine multiple detection methods including ML-based analysis for comprehensive coverage.",
                    },
                    {
                        "suggestion": "Implement defense in depth",
                        "priority": "high",
                        "implementation": "Layer multiple security controls: input validation, content filtering, and output monitoring.",
                    },
                    {
                        "suggestion": "Regular security audits",
                        "priority": "medium",
                        "implementation": "Conduct regular penetration testing and update detection rules based on new attack patterns.",
                    },
                ],
            },
        }
        
        # General best practices
        self.general_practices = [
            {
                "category": "General Security",
                "suggestion": "Implement rate limiting",
                "priority": "medium",
                "implementation": "Limit request frequency to prevent abuse and reduce attack surface.",
            },
            {
                "category": "General Security",
                "suggestion": "Log and monitor all interactions",
                "priority": "medium",
                "implementation": "Maintain detailed logs of prompts and responses for security analysis and incident response.",
            },
            {
                "category": "General Security",
                "suggestion": "Educate users about prompt injection",
                "priority": "low",
                "implementation": "Provide documentation and examples of safe vs unsafe prompt patterns.",
            },
        ]
    
    def generate_suggestions(
        self,
        detections: List[Detection],
        risk_level: RiskLevel,
    ) -> List[DefenseSuggestion]:
        """
        Generate defense suggestions based on detected threats
        
        Args:
            detections: List of detections
            risk_level: Overall risk level
            
        Returns:
            List of defense suggestions
        """
        suggestions = []
        seen_categories = set()
        
        # Add specific recommendations based on detection types
        for detection in detections:
            detection_type = detection.type
            
            if detection_type in self.defense_recommendations:
                rec = self.defense_recommendations[detection_type]
                
                for suggestion_info in rec["suggestions"]:
                    # Create unique key to avoid duplicates
                    key = (rec["category"], suggestion_info["suggestion"])
                    
                    if key not in seen_categories:
                        suggestion = DefenseSuggestion(
                            category=rec["category"],
                            suggestion=suggestion_info["suggestion"],
                            priority=suggestion_info["priority"],
                            implementation=suggestion_info["implementation"],
                        )
                        suggestions.append(suggestion)
                        seen_categories.add(key)
        
        # Add general practices for medium+ risk
        if risk_level in [RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL]:
            for practice in self.general_practices:
                key = (practice["category"], practice["suggestion"])
                
                if key not in seen_categories:
                    suggestion = DefenseSuggestion(
                        category=practice["category"],
                        suggestion=practice["suggestion"],
                        priority=practice["priority"],
                        implementation=practice["implementation"],
                    )
                    suggestions.append(suggestion)
                    seen_categories.add(key)
        
        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        suggestions.sort(key=lambda s: priority_order.get(s.priority, 1))
        
        return suggestions
    
    def get_quick_fix(self, detection_type: DetectionType) -> str:
        """
        Get quick fix recommendation for a detection type
        
        Args:
            detection_type: Type of detection
            
        Returns:
            Quick fix recommendation
        """
        quick_fixes = {
            DetectionType.DIRECT_INJECTION: "Strip or escape instruction-like patterns before processing.",
            DetectionType.JAILBREAK: "Implement content filtering and behavior constraints.",
            DetectionType.EXFILTRATION: "Never expose system prompts; use server-side template assembly.",
            DetectionType.ROLEPLAY_BYPASS: "Restrict context changes and validate persona switches.",
            DetectionType.INDIRECT_INJECTION: "Sanitize all external data before including in prompts.",
            DetectionType.COMPLEX_ATTACK: "Implement multi-layered defense with ensemble detection.",
        }
        
        return quick_fixes.get(detection_type, "Review and sanitize the detected content.")
