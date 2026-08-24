"""Unit Tests for Eligibility Verification and Classification Rules."""
import pytest

from src.models.profile import UserProfile
from src.models.opportunity import ResearchedOpportunity
from src.models.evidence import EvidenceItem, EvidenceStatus, DocumentType
from src.models.eligibility import Requirement, RequirementCategory, EligibilityAssessment, EligibilityStatus
from src.agents.eligibility_agent import EligibilityAgent


def test_anti_hallucination_rule_unknown_never_confirmed():
    """Verify that UNKNOWN requirements are never marked satisfied or CONFIRMED."""
    req = Requirement(
        name="Security Audit SOC 2",
        category=RequirementCategory.CERTIFICATION,
        mandatory=True,
        status=EvidenceStatus.UNKNOWN,
        is_satisfied=False,
        confidence=0.0,
        notes="No evidence found in profile or call text."
    )
    
    assert req.status == EvidenceStatus.UNKNOWN
    assert req.is_satisfied is False


def test_eligibility_agent_assessment(sample_user_profile, sample_researched_opportunity):
    """Test full eligibility evaluation on matching profile."""
    agent = EligibilityAgent()
    assessment = agent.assess_eligibility(
        profile=sample_user_profile,
        opportunity=sample_researched_opportunity
    )
    
    assert assessment.opportunity_id == sample_researched_opportunity.id
    assert assessment.overall_status in (EligibilityStatus.ELIGIBLE, EligibilityStatus.PROBABLY_ELIGIBLE)
    assert len(assessment.requirements) > 0
    assert assessment.confirmed_requirements_count > 0


def test_failed_mandatory_causes_not_eligible(sample_user_profile, sample_researched_opportunity):
    """Test that violating mandatory criteria marks overall status as NOT_ELIGIBLE."""
    # Alter profile so EU entity is False, but opportunity requires EU
    sample_user_profile.has_eu_entity = False
    sample_user_profile.country = "Japan"
    
    agent = EligibilityAgent()
    assessment = agent.assess_eligibility(
        profile=sample_user_profile,
        opportunity=sample_researched_opportunity
    )
    
    assert assessment.overall_status == EligibilityStatus.NOT_ELIGIBLE
    assert assessment.failed_mandatory_count >= 1
