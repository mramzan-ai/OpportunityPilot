"""Pytest Fixtures and Mock Configurations for OpportunityPilot Test Suite."""
import pytest
from datetime import datetime, date

from src.models.profile import UserProfile, OrganizationType, CompanyStage
from src.models.opportunity import CandidateOpportunity, ResearchedOpportunity, OpportunityCategory, SourceType, OpportunityStatus
from src.models.evidence import EvidenceItem, EvidenceStatus, DocumentType
from src.models.eligibility import Requirement, RequirementCategory, EligibilityAssessment, EligibilityStatus
from src.models.evaluation import OpportunityScore, UrgencyRating
from src.models.action_plan import ApplicationPlan, ActionItem, TaskPriority, TaskCategory
from src.models.workflow import WorkflowParameters


@pytest.fixture
def sample_user_profile() -> UserProfile:
    """Fixture providing a standard test applicant profile."""
    return UserProfile(
        id="test_startup_1",
        name="QuantumEdge Technologies",
        organization_type=OrganizationType.STARTUP,
        stage=CompanyStage.SEED,
        country="Germany",
        region="Bavaria",
        founding_year=2023,
        team_size=8,
        annual_revenue_usd=250000.0,
        total_funding_raised_usd=800000.0,
        tech_readiness_level=6,
        primary_sector="Artificial Intelligence & Quantum",
        sub_sectors=["Machine Learning", "Optimization"],
        core_capabilities=["Quantum-inspired optimization", "Neural networks"],
        certifications=["ISO 9001", "ISO 27001"],
        target_geographies=["European Union", "United States"],
        has_eu_entity=True,
        has_us_entity=False,
        has_prior_grant_experience=True,
        preferred_categories=["GRANT", "TENDER"]
    )


@pytest.fixture
def sample_candidate_opportunity() -> CandidateOpportunity:
    """Fixture providing a lightweight candidate opportunity."""
    return CandidateOpportunity(
        id="opp_test_1",
        title="EIC Accelerator 2026 DeepTech Call",
        organization="European Innovation Council",
        source_url="https://eic.ec.europa.eu/eic-accelerator-2026_en?utm_source=feed&ref=newsletter",
        source_type=SourceType.OFFICIAL_GOVERNMENT,
        category=OpportunityCategory.GRANT,
        preliminary_deadline="2026-10-15",
        preliminary_funding="€2.5M Grant",
        snippet="EIC Accelerator provides funding for innovative SMEs and Startups."
    )


@pytest.fixture
def sample_researched_opportunity() -> ResearchedOpportunity:
    """Fixture providing a deeply researched opportunity."""
    return ResearchedOpportunity(
        id="opp_test_1",
        title="EIC Accelerator 2026 DeepTech Call",
        organization="European Innovation Council",
        source_url="https://eic.ec.europa.eu/eic-accelerator-2026_en",
        source_type=SourceType.OFFICIAL_GOVERNMENT,
        category=OpportunityCategory.GRANT,
        funding_amount_min_usd=500000.0,
        funding_amount_max_usd=2500000.0,
        funding_currency="EUR",
        funding_text="Up to €2.5M non-dilutive grant",
        submission_deadline="2026-10-15",
        geographic_scope=["EU", "Associated Countries"],
        target_applicants=["STARTUP", "SME"],
        trl_minimum=5,
        trl_maximum=8,
        consortium_required=False,
        summary="EIC Accelerator grant for breakthrough AI and quantum startups.",
        objectives=["Commercialize high-risk R&D", "Scale European tech"],
        application_process=["Short proposal", "Full proposal", "Jury interview"],
        required_documents_raw=["Pitch Deck", "Financial Balance Sheets", "Ethics Plan"],
        official_document_urls=["https://eic.ec.europa.eu/eic-accelerator-2026_en"]
    )


@pytest.fixture
def sample_workflow_parameters() -> WorkflowParameters:
    """Fixture providing discovery run parameters."""
    return WorkflowParameters(
        search_query="quantum AI grants",
        categories=[OpportunityCategory.GRANT],
        geography="European Union",
        max_candidates=3,
        enable_web_search=False,
        use_demo_dataset=True,
        min_score_threshold=50.0
    )
