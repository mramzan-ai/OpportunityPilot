"""Eligibility Domain Models and Enums."""
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from src.models.evidence import EvidenceItem, EvidenceStatus


class EligibilityStatus(str, Enum):
    ELIGIBLE = "ELIGIBLE"
    PROBABLY_ELIGIBLE = "PROBABLY_ELIGIBLE"
    UNCERTAIN = "UNCERTAIN"
    NOT_ELIGIBLE = "NOT_ELIGIBLE"


class RequirementCategory(str, Enum):
    GEOGRAPHY = "GEOGRAPHY"
    ENTITY_TYPE = "ENTITY_TYPE"
    FINANCIAL_LIMIT = "FINANCIAL_LIMIT"
    TEAM_SIZE = "TEAM_SIZE"
    EXPERIENCE = "EXPERIENCE"
    CERTIFICATION = "CERTIFICATION"
    CONSORTIUM = "CONSORTIUM"
    TRL_LEVEL = "TRL_LEVEL"
    THEMATIC_FIT = "THEMATIC_FIT"
    SUBMISSION_TIMELINE = "SUBMISSION_TIMELINE"
    OTHER = "OTHER"


class Requirement(BaseModel):
    """An individual eligibility criterion evaluated against the applicant profile."""
    
    name: str = Field(..., description="Short name of requirement (e.g., 'EU Legal Entity')")
    category: RequirementCategory = Field(default=RequirementCategory.OTHER)
    mandatory: bool = Field(default=True, description="True if requirement is hard blocker")
    status: EvidenceStatus = Field(
        default=EvidenceStatus.UNKNOWN,
        description="CONFIRMED (proven), INFERRED (likely), UNKNOWN (unverified)"
    )
    is_satisfied: bool = Field(
        default=False,
        description="True if applicant meets the requirement based on current evidence"
    )
    evidence: Optional[EvidenceItem] = Field(
        default=None,
        description="Concrete evidence citation supporting this determination"
    )
    confidence: float = Field(
        default=0.5, ge=0.0, le=1.0,
        description="Confidence score in the evaluation"
    )
    notes: str = Field(default="", description="Explanation or rationale of evaluation")


class EligibilityAssessment(BaseModel):
    """Comprehensive eligibility evaluation for an opportunity."""
    
    opportunity_id: str = Field(...)
    overall_status: EligibilityStatus = Field(default=EligibilityStatus.UNCERTAIN)
    summary: str = Field(..., description="Executive summary of eligibility determination")
    
    requirements: List[Requirement] = Field(default_factory=list)
    confirmed_requirements_count: int = Field(default=0, ge=0)
    inferred_requirements_count: int = Field(default=0, ge=0)
    unknown_requirements_count: int = Field(default=0, ge=0)
    failed_mandatory_count: int = Field(default=0, ge=0)
    
    missing_information: List[str] = Field(
        default_factory=list,
        description="Crucial unknown data points needed to confirm eligibility"
    )
    key_risks: List[str] = Field(
        default_factory=list,
        description="Identified compliance or eligibility risks"
    )
    recommendation_rationale: str = Field(default="", description="Detailed rationale")
