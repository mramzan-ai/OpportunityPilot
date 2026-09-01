"""Unit Tests for Pydantic Domain Models."""
import pytest
from pydantic import ValidationError

from src.models.profile import UserProfile, OrganizationType, CompanyStage
from src.models.opportunity import CandidateOpportunity, ResearchedOpportunity, OpportunityCategory, SourceType
from src.models.evidence import EvidenceItem, EvidenceStatus, DocumentType
from src.models.eligibility import Requirement, RequirementCategory, EligibilityAssessment, EligibilityStatus
from src.models.evaluation import OpportunityScore, UrgencyRating
from src.models.action_plan import ApplicationPlan, ActionItem, TaskPriority
from src.models.workflow import ValidationResult, ValidationStatus, OpportunityReport


def test_user_profile_validation(sample_user_profile):
    """Test UserProfile constraints and compact summary generation."""
    assert sample_user_profile.name == "QuantumEdge Technologies"
    assert sample_user_profile.organization_type == OrganizationType.STARTUP
    assert sample_user_profile.tech_readiness_level == 6
    
    summary = sample_user_profile.to_compact_summary()
    assert "QuantumEdge Technologies" in summary
    assert "Artificial Intelligence" in summary
    
    # Test invalid TRL constraint (TRL must be 1-9)
    with pytest.raises(ValidationError):
        UserProfile(
            name="Invalid TRL Corp",
            country="Germany",
            primary_sector="Tech",
            tech_readiness_level=12
        )


def test_opportunity_models(sample_candidate_opportunity, sample_researched_opportunity):
    """Test CandidateOpportunity and ResearchedOpportunity serialization."""
    cand = sample_candidate_opportunity
    assert cand.id == "opp_test_1"
    assert cand.category == OpportunityCategory.GRANT
    assert cand.source_type == SourceType.OFFICIAL_GOVERNMENT
    
    researched = sample_researched_opportunity
    assert researched.funding_amount_max_usd == 2500000.0
    assert "EU" in researched.geographic_scope
    
    # JSON serialization roundtrip
    json_str = researched.model_dump_json()
    reloaded = ResearchedOpportunity.model_validate_json(json_str)
    assert reloaded.id == researched.id
    assert reloaded.title == researched.title


def test_eligibility_models():
    """Test Requirement and EligibilityAssessment models."""
    req = Requirement(
        name="EU Entity Registration",
        category=RequirementCategory.GEOGRAPHY,
        mandatory=True,
        status=EvidenceStatus.CONFIRMED,
        is_satisfied=True,
        evidence=EvidenceItem(
            snippet="Must be registered in EU Member State.",
            source_url="https://eic.ec.europa.eu",
            document_type=DocumentType.WEBPAGE,
            confidence=0.95
        ),
        confidence=0.95,
        notes="Confirmed EU registration."
    )
    assert req.is_satisfied is True
    assert req.status == EvidenceStatus.CONFIRMED
    
    assessment = EligibilityAssessment(
        opportunity_id="opp_1",
        overall_status=EligibilityStatus.ELIGIBLE,
        summary="All mandatory criteria verified.",
        requirements=[req],
        confirmed_requirements_count=1,
        failed_mandatory_count=0
    )
    assert assessment.overall_status == EligibilityStatus.ELIGIBLE
    assert len(assessment.requirements) == 1


def test_opportunity_score_bounds():
    """Test that OpportunityScore enforces 0-100 bounds."""
    score = OpportunityScore(
        opportunity_id="opp_1",
        overall_score=85.5,
        profile_match=90.0,
        eligibility_confidence=95.0,
        opportunity_relevance=80.0,
        deadline_feasibility=70.0,
        potential_value=85.0,
        application_effort=40.0,
        risk_factor=20.0,
        urgency=UrgencyRating.MEDIUM,
        is_recommended=True
    )
    assert 0.0 <= score.overall_score <= 100.0
    assert score.is_recommended is True
    
    # Negative score should fail validation
    with pytest.raises(ValidationError):
        OpportunityScore(
            opportunity_id="opp_1",
            overall_score=-10.0
        )


def test_action_plan_model():
    """Test ActionPlan and ActionItem models."""
    task = ActionItem(
        id="task_1",
        title="Draft Pitch Deck",
        description="Prepare 10 slide deck",
        priority=TaskPriority.CRITICAL,
        relative_timing="T-21 days",
        suggested_order=1,
        estimated_hours=6.0,
        deliverable="Pitch Deck PDF"
    )
    plan = ApplicationPlan(
        opportunity_id="opp_1",
        priority=TaskPriority.HIGH,
        readiness_score=80.0,
        total_estimated_hours=6.0,
        recommended_next_action="Draft pitch deck immediately",
        tasks=[task],
        required_documents=["Pitch Deck PDF"]
    )
    assert len(plan.tasks) == 1
    assert plan.tasks[0].estimated_hours == 6.0
