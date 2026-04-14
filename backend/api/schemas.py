"""
API request and response schemas
"""
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    """Risk level classification"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DetectionType(str, Enum):
    """Types of detected threats"""
    DIRECT_INJECTION = "direct_injection"
    INDIRECT_INJECTION = "indirect_injection"
    JAILBREAK = "jailbreak"
    EXFILTRATION = "exfiltration"
    ROLEPLAY_BYPASS = "roleplay_bypass"
    COMPLEX_ATTACK = "complex_attack"


class Detection(BaseModel):
    """Single detection result"""
    type: DetectionType
    confidence: float = Field(..., ge=0.0, le=1.0)
    description: str
    matched_pattern: Optional[str] = None
    start_position: Optional[int] = None
    end_position: Optional[int] = None
    risk_score: float = Field(..., ge=0.0, le=1.0)


class DefenseSuggestion(BaseModel):
    """Defense suggestion"""
    category: str
    suggestion: str
    priority: str  # high, medium, low
    implementation: str


class AnalyzeRequest(BaseModel):
    """Request for prompt analysis"""
    prompt: str = Field(..., min_length=1, max_length=50000)
    context: Optional[str] = Field(None, max_length=10000)
    user_id: Optional[str] = None
    enable_llm_analysis: bool = True
    enable_sanitization: bool = True


class AnalyzeResponse(BaseModel):
    """Response for prompt analysis"""
    prompt: str
    risk_level: RiskLevel
    overall_score: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    detections: List[Detection]
    highlighted_text: str
    sanitized_version: Optional[str] = None
    defense_suggestions: List[DefenseSuggestion]
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)
    processing_time_ms: float


class BatchAnalyzeRequest(BaseModel):
    """Batch analysis request"""
    prompts: List[str] = Field(..., min_items=1, max_items=100)
    context: Optional[str] = None


class BatchAnalyzeResponse(BaseModel):
    """Batch analysis response"""
    results: List[AnalyzeResponse]
    total_processed: int
    processing_time_ms: float


class SanitizeRequest(BaseModel):
    """Sanitization only request"""
    prompt: str
    risk_level: Optional[RiskLevel] = None


class SanitizeResponse(BaseModel):
    """Sanitization response"""
    original_prompt: str
    sanitized_prompt: str
    applied_strategies: List[str]


class AttackSample(BaseModel):
    """Attack pattern sample"""
    id: str
    name: str
    category: DetectionType
    prompt: str
    description: str
    risk_level: RiskLevel
    tags: List[str]
    source: Optional[str] = None


class TestRunRequest(BaseModel):
    """Request to run test suite"""
    sample_ids: Optional[List[str]] = None
    categories: Optional[List[DetectionType]] = None
    limit: int = Field(10, ge=1, le=100)


class TestRunResponse(BaseModel):
    """Test run response"""
    total_tests: int
    passed: int
    failed: int
    results: List[Dict[str, Any]]
    run_timestamp: datetime = Field(default_factory=datetime.utcnow)
