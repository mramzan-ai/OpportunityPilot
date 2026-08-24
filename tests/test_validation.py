"""Unit Tests for Quality Gate and Validation Agent."""
import pytest

from src.models.opportunity import ResearchedOpportunity
from src.models.eligibility import Requirement, RequirementCategory, EligibilityAssessment, EligibilityStatus
from src.models.evidence import EvidenceItem, EvidenceStatus, DocumentType
from src.models.evaluation import OpportunityScore
from src.models.action_plan import ApplicationPlan, ActionItem
from src.models.workflow import ValidationStatus
from src.agents.validation_agent import ValidationAgent


def test_validation_agent_passes_valid_report(sample_researched_opportunity):
    """Test that a clean, well-formed report passes validation."""
    elig = EligibilityAssessment(
        opportunity_id=sample_researched_opportunity.id,
        overall_status=EligibilityStatus.ELIGIBLE,
        summary="All mandatory criteria verified.",
        requirements=[
            Requirement(
                name="Legal Entity",
                category=RequirementCategory.ENTITY_TYPE,
                mandatory=True,
                status=EvidenceStatus.CONFIRMED,
                is_satisfied=True,
                evidence=EvidenceItem(snippet="SMEs eligible", source_url="https://eic.ec.europa.eu"),
                confidence=0.95
            )
        ],
        confirmed_requirements_count=1
    )
    score = OpportunityScore(
        opportunity_id=sample_researched_opportunity.id,
        overall_score=85.0,
        profile_match=85.0,
        eligibility_confidence=90.0,
        opportunity_relevance=85.0,
        deadline_feasibility=80.0,
        potential_value=85.0,
        is_recommended=True
    )
    plan = ApplicationPlan(
        opportunity_id=sample_researched_opportunity.id,
        readiness_score=85.0,
        total_estimated_hours=20.0,
        recommended_next_action="Draft pitch deck",
        tasks=[ActionItem(id="t1", title="Draft Deck", description="Prepare slides", deliverable="Deck PDF")]
    )
    
    agent = ValidationAgent()
    v_res = agent.validate_report(sample_researched_opportunity, elig, score, plan)
    assert v_res.is_valid is True
    assert v_res.status == ValidationStatus.PASS
    assert len(v_res.errors) == 0


def test_validation_agent_catches_invalid_url(sample_researched_opportunity):
    """Test validation failure on malformed URL."""
    sample_researched_opportunity.source_url = "invalid_url_without_http"
    
    elig = EligibilityAssessment(
        opportunity_id=sample_researched_opportunity.id,
        overall_status=EligibilityStatus.ELIGIBLE,
        summary="Verified."
    )
    score = OpportunityScore(opportunity_id=sample_researched_opportunity.id, overall_score=75.0)
    plan = ApplicationPlan(opportunity_id=sample_researched_opportunity.id, recommended_next_action="Act", tasks=[ActionItem(id="t1", title="T1", description="D1", deliverable="O1")])
    
    agent = ValidationAgent()
    v_res = agent.validate_report(sample_researched_opportunity, elig, score, plan)
    assert v_res.is_valid is False
    assert any("Invalid or missing source URL" in e for e in v_res.errors)


def test_validation_agent_catches_contradiction(sample_researched_opportunity):
    """Test validation failure when NOT_ELIGIBLE opportunity receives high score."""
    elig = EligibilityAssessment(
        opportunity_id=sample_researched_opportunity.id,
        overall_status=EligibilityStatus.NOT_ELIGIBLE,
        summary="Failed geography.",
        failed_mandatory_count=1
    )
    score = OpportunityScore(
        opportunity_id=sample_researched_opportunity.id,
        overall_score=85.0,  # Contradiction: should not be > 50 for NOT_ELIGIBLE
        is_recommended=True  # Contradiction: cannot be recommended
    )
    plan = ApplicationPlan(opportunity_id=sample_researched_opportunity.id, recommended_next_action="Act", tasks=[ActionItem(id="t1", title="T1", description="D1", deliverable="O1")])
    
    agent = ValidationAgent()
    v_res = agent.validate_report(sample_researched_opportunity, elig, score, plan)
    assert v_res.is_valid is False
    assert any("Contradiction" in e for e in v_res.errors)
