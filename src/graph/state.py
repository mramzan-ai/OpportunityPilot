"""LangGraph State Definition for OpportunityPilot Workflow.

Encapsulates all transient and intermediate intelligence artifacts across the multi-agent graph.
"""
from typing import List, Dict, Any, Optional, Annotated
from typing_extensions import TypedDict
import operator

from src.models.profile import UserProfile
from src.models.opportunity import CandidateOpportunity, ResearchedOpportunity
from src.models.evidence import DocumentChunk, EvidenceItem
from src.models.eligibility import EligibilityAssessment, EligibilityStatus
from src.models.evaluation import OpportunityScore
from src.models.action_plan import ApplicationPlan
from src.models.workflow import WorkflowParameters, ValidationResult, OpportunityReport


class OpportunityWorkflowState(TypedDict):
    """Explicit state moving through the OpportunityPilot LangGraph pipeline."""
    
    # Workflow Metadata
    workflow_id: str
    start_time: str
    status: str
    retry_count: int
    
    # Input Configuration
    user_profile: UserProfile
    parameters: WorkflowParameters
    
    # Discovery & Research Stage
    candidate_opportunities: List[CandidateOpportunity]
    deduplicated_candidates: List[CandidateOpportunity]
    researched_opportunities: List[ResearchedOpportunity]
    indexed_chunks: List[DocumentChunk]
    
    # Evaluation & Intelligence Stage
    retrieved_evidence: Dict[str, List[EvidenceItem]]          # Keyed by opportunity_id
    matching_statuses: Dict[str, EligibilityStatus]            # Keyed by opportunity_id
    profile_match_scores: Dict[str, float]                    # Keyed by opportunity_id
    eligibility_assessments: Dict[str, EligibilityAssessment]  # Keyed by opportunity_id
    opportunity_scores: Dict[str, OpportunityScore]            # Keyed by opportunity_id
    application_plans: Dict[str, ApplicationPlan]              # Keyed by opportunity_id
    
    # Quality Assurance & Output Stage
    validation_results: Dict[str, ValidationResult]            # Keyed by opportunity_id
    final_reports: List[OpportunityReport]
    
    # Audit & Observability
    errors: Annotated[List[str], operator.add]
    warnings: Annotated[List[str], operator.add]
    execution_logs: Annotated[List[Dict[str, Any]], operator.add]
