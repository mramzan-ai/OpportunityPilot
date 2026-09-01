"""Evaluation and Scoring Domain Models."""
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class UrgencyRating(str, Enum):
    CRITICAL = "CRITICAL"    # < 7 days
    HIGH = "HIGH"            # 7 - 21 days
    MEDIUM = "MEDIUM"        # 22 - 60 days
    LOW = "LOW"              # > 60 days or recurring
    UNKNOWN = "UNKNOWN"


class ScoreComponent(BaseModel):
    """Individual dimension score with weight and qualitative rationale."""
    
    name: str = Field(...)
    score: float = Field(..., ge=0.0, le=100.0, description="Normalized score 0-100")
    weight: float = Field(..., ge=0.0, le=1.0, description="Relative weight in final calculation")
    rationale: str = Field(..., description="Explainable reason for this score")


class OpportunityScore(BaseModel):
    """Multi-dimensional explainable score calculated by deterministic rules and LLM insights."""
    
    opportunity_id: str = Field(...)
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Final weighted composite score (0-100)")
    
    # Dimension Scores (0-100)
    profile_match: float = Field(default=0.0, ge=0.0, le=100.0)
    eligibility_confidence: float = Field(default=0.0, ge=0.0, le=100.0)
    opportunity_relevance: float = Field(default=0.0, ge=0.0, le=100.0)
    deadline_feasibility: float = Field(default=0.0, ge=0.0, le=100.0)
    potential_value: float = Field(default=0.0, ge=0.0, le=100.0)
    application_effort: float = Field(default=50.0, ge=0.0, le=100.0)  # Lower is easier
    risk_factor: float = Field(default=20.0, ge=0.0, le=100.0)         # Lower is safer
    
    # Qualitative explanations (No hidden chain of thought)
    rationales: Dict[str, str] = Field(default_factory=dict)
    urgency: UrgencyRating = Field(default=UrgencyRating.MEDIUM)
    days_until_deadline: Optional[int] = Field(default=None)
    
    # Audit trail
    scoring_formula: str = Field(
        default="0.25*profile + 0.25*eligibility + 0.20*relevance + 0.10*deadline + 0.10*value - 0.05*effort - 0.05*risk",
        description="Explicit deterministic scoring formula used"
    )
    is_recommended: bool = Field(default=False, description="True if overall score >= 70 and no hard blockers")
