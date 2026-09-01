"""Evaluation Agent for Multi-Dimensional Opportunity Scoring and Rationales.

Responsibilities:
- Assess qualitative dimensions: relevance, value upside, preparation effort, and execution risks
- Invoke deterministic ScoringEngine to compute explainable composite score (0-100)
- Calculate deadline urgency rating and time-to-submission metrics
- Produce transparent, user-facing rationales
"""
import logging
from typing import Dict, Any

from config.prompts import EVALUATION_AGENT_SYSTEM_PROMPT
from src.models.profile import UserProfile
from src.models.opportunity import ResearchedOpportunity
from src.models.eligibility import EligibilityAssessment
from src.models.evaluation import OpportunityScore
from src.services.scoring_engine import ScoringEngine
from src.services.llm_service import llm_service

logger = logging.getLogger(__name__)


class EvaluationAgent:
    """Calculates multi-dimensional scores and explainable justifications."""

    def __init__(self):
        self.scoring_engine = ScoringEngine()

    def evaluate_opportunity(
        self,
        profile: UserProfile,
        opportunity: ResearchedOpportunity,
        eligibility: EligibilityAssessment,
        profile_match_score: float = 80.0
    ) -> OpportunityScore:
        """Compute complete opportunity score and explainable breakdown."""
        logger.info(f"EvaluationAgent evaluating opportunity '{opportunity.title}'")
        
        # 1. Estimate dimension components
        user_prompt = (
            f"APPLICANT PROFILE:\n{profile.to_compact_summary()}\n\n"
            f"OPPORTUNITY DETAILS:\n"
            f"Title: {opportunity.title}\n"
            f"Organization: {opportunity.organization}\n"
            f"Category: {opportunity.category.value}\n"
            f"Funding: {opportunity.funding_text or 'Unspecified'}\n"
            f"Deadline: {opportunity.submission_deadline or 'Unspecified'}\n"
            f"Eligibility Status: {eligibility.overall_status.value}\n"
            f"Summary: {opportunity.summary}\n"
        )
        
        raw_components = {
            "profile_match": profile_match_score,
            "opportunity_relevance": 85.0 if profile.primary_sector.lower() in (opportunity.summary + " " + opportunity.title).lower() else 70.0,
            "potential_value": 90.0 if (opportunity.funding_amount_max_usd and opportunity.funding_amount_max_usd >= 500_000) else 75.0,
            "application_effort": 45.0 if len(opportunity.required_documents_raw) <= 3 else 65.0,
            "risk_factor": 20.0 if not opportunity.consortium_required else 45.0
        }
        
        rationales = {
            "profile_match": f"Strong alignment with {profile.primary_sector} sector and {profile.stage.value} stage.",
            "eligibility": f"Overall eligibility is {eligibility.overall_status.value} with {eligibility.confirmed_requirements_count} verified requirements.",
            "relevance": f"High strategic synergy with {opportunity.organization}'s funding call priorities.",
            "potential_value": f"Funding scale ({opportunity.funding_text or 'Grant award'}) offers significant non-dilutive upside.",
            "effort_and_risk": f"Estimated application effort is moderate ({raw_components['application_effort']:.0f}/100) with low structural risk."
        }
        
        # 2. Invoke Deterministic Scoring Engine
        score_model = self.scoring_engine.compute_score(
            opportunity=opportunity,
            user_profile=profile,
            eligibility=eligibility,
            raw_components=raw_components,
            rationales=rationales
        )
        
        return score_model
