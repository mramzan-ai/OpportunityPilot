"""Workflow and Validation Domain Models."""
from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

from src.models.profile import UserProfile
from src.models.opportunity import CandidateOpportunity, ResearchedOpportunity, OpportunityCategory
from src.models.evidence import EvidenceItem
from src.models.eligibility import EligibilityAssessment
from src.models.evaluation import OpportunityScore
from src.models.action_plan import ApplicationPlan


class ValidationStatus(str, Enum):
    PASS = "PASS"
    RETRY_NEEDED = "RETRY_NEEDED"
    FAIL_WITH_WARNINGS = "FAIL_WITH_WARNINGS"


class ValidationResult(BaseModel):
    """Quality gate validation outcome from the Validation Agent."""
    
    is_valid: bool = Field(default=True)
    status: ValidationStatus = Field(default=ValidationStatus.PASS)
    errors: List[str] = Field(default_factory=list, description="Hard validation failures requiring correction")
    warnings: List[str] = Field(default_factory=list, description="Non-fatal warnings or flagged uncertainties")
    checked_rules: List[str] = Field(default_factory=list, description="List of quality checks performed")
    validation_timestamp: datetime = Field(default_factory=datetime.utcnow)


class OpportunityReport(BaseModel):
    """Complete, validated end-to-end intelligence report for a single opportunity."""
    
    id: str = Field(...)
    opportunity: ResearchedOpportunity
    eligibility: EligibilityAssessment
    score: OpportunityScore
    plan: ApplicationPlan
    evidence_items: List[EvidenceItem] = Field(default_factory=list)
    validation_status: ValidationStatus = Field(default=ValidationStatus.PASS)
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class WorkflowParameters(BaseModel):
    """Parameters configured by the user to drive an opportunity discovery run."""
    
    search_query: str = Field(default="deep tech grants and tenders", description="Keywords or topic focus")
    categories: List[OpportunityCategory] = Field(
        default_factory=lambda: [OpportunityCategory.GRANT, OpportunityCategory.TENDER, OpportunityCategory.ACCELERATOR]
    )
    geography: Optional[str] = Field(default="Global", description="Target geography filter")
    max_candidates: int = Field(default=5, ge=1, le=20)
    enable_web_search: bool = Field(default=True)
    use_demo_dataset: bool = Field(default=False)
    min_score_threshold: float = Field(default=40.0, ge=0.0, le=100.0)


class WorkflowResult(BaseModel):
    """Overall execution outcome of an OpportunityPilot LangGraph run."""
    
    workflow_id: str = Field(...)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user_profile: UserProfile
    parameters: WorkflowParameters
    
    candidate_count: int = Field(default=0)
    researched_count: int = Field(default=0)
    accepted_reports_count: int = Field(default=0)
    
    reports: List[OpportunityReport] = Field(default_factory=list)
    validation_result: ValidationResult = Field(default_factory=ValidationResult)
    
    execution_duration_seconds: float = Field(default=0.0)
    status: str = Field(default="COMPLETED")
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    agent_logs: List[Dict[str, Any]] = Field(default_factory=list)
