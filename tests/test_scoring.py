"""Unit Tests for Deterministic Scoring Engine."""
import pytest
from datetime import date, timedelta

from src.models.profile import UserProfile
from src.models.opportunity import ResearchedOpportunity
from src.models.eligibility import EligibilityAssessment, EligibilityStatus
from src.models.evaluation import UrgencyRating
from src.services.scoring_engine import ScoringEngine


def test_deadline_urgency_calculation():
    """Test urgency ratings relative to today's date."""
    today = date.today()
    
    # 1. Critical (< 7 days)
    crit_date = today + timedelta(days=4)
    days, urgency, feasibility = ScoringEngine.calculate_deadline_metrics(crit_date.isoformat())
    assert urgency == UrgencyRating.CRITICAL
    assert days == 4
    assert feasibility == 20.0
    
    # 2. High (7-21 days)
    high_date = today + timedelta(days=14)
    days, urgency, feasibility = ScoringEngine.calculate_deadline_metrics(high_date.isoformat())
    assert urgency == UrgencyRating.HIGH
    assert days == 14
    assert feasibility == 65.0
    
    # 3. Medium (22-60 days)
    med_date = today + timedelta(days=45)
    days, urgency, feasibility = ScoringEngine.calculate_deadline_metrics(med_date.isoformat())
    assert urgency == UrgencyRating.MEDIUM
    assert days == 45
    
    # 4. Low (> 60 days)
    low_date = today + timedelta(days=90)
    days, urgency, feasibility = ScoringEngine.calculate_deadline_metrics(low_date.isoformat())
    assert urgency == UrgencyRating.LOW
    assert days == 90


def test_deterministic_scoring_formula(sample_user_profile, sample_researched_opportunity):
    """Test deterministic weighted calculation and recommendations."""
    elig = EligibilityAssessment(
        opportunity_id=sample_researched_opportunity.id,
        overall_status=EligibilityStatus.ELIGIBLE,
        summary="All criteria satisfied.",
        confirmed_requirements_count=3,
        failed_mandatory_count=0
    )
    
    score = ScoringEngine.compute_score(
        opportunity=sample_researched_opportunity,
        user_profile=sample_user_profile,
        eligibility=elig,
        raw_components={
            "profile_match": 85.0,
            "opportunity_relevance": 90.0,
            "potential_value": 85.0,
            "application_effort": 35.0,
            "risk_factor": 20.0
        }
    )
    
    assert 0.0 <= score.overall_score <= 100.0
    assert score.overall_score >= 70.0
    assert score.is_recommended is True
    assert "profile_match" in score.rationales


def test_not_eligible_score_cap(sample_user_profile, sample_researched_opportunity):
    """Test hard constraint: NOT_ELIGIBLE opportunity must have overall score <= 30.0."""
    ineligible = EligibilityAssessment(
        opportunity_id=sample_researched_opportunity.id,
        overall_status=EligibilityStatus.NOT_ELIGIBLE,
        summary="Failed mandatory geographical residency requirement.",
        confirmed_requirements_count=1,
        failed_mandatory_count=1
    )
    
    score = ScoringEngine.compute_score(
        opportunity=sample_researched_opportunity,
        user_profile=sample_user_profile,
        eligibility=ineligible,
        raw_components={
            "profile_match": 95.0,
            "opportunity_relevance": 95.0,
            "potential_value": 100.0
        }
    )
    
    assert score.overall_score <= 30.0
    assert score.is_recommended is False
