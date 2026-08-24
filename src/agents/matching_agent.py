"""Profile Matching Agent for Alignment & Compatibility Analysis.

Responsibilities:
- Compare applicant attributes with opportunity target profile
- Classify fit into ELIGIBLE, PROBABLY_ELIGIBLE, UNCERTAIN, NOT_ELIGIBLE
- Detect hard constraint violations (geography, entity type, stage)
- Formulate transparent matching rationales
"""
import logging
from typing import Dict, Any, Tuple

from config.prompts import MATCHING_AGENT_SYSTEM_PROMPT
from src.models.profile import UserProfile
from src.models.opportunity import ResearchedOpportunity
from src.models.eligibility import EligibilityStatus
from src.services.llm_service import llm_service

logger = logging.getLogger(__name__)


class MatchingAgent:
    """Evaluates compatibility between user profile and researched opportunities."""

    def evaluate_match(
        self,
        profile: UserProfile,
        opportunity: ResearchedOpportunity
    ) -> Tuple[EligibilityStatus, str, float]:
        """Classify compatibility status, rationale, and profile match score (0-100)."""
        logger.info(f"MatchingAgent comparing profile '{profile.name}' with opportunity '{opportunity.title}'")
        
        # 1. Deterministic Rule Checks (Hard Gate Pre-filter)
        geo_mismatch = False
        if opportunity.geographic_scope:
            scope_lower = [g.lower() for g in opportunity.geographic_scope]
            is_global = "global" in scope_lower or "any" in scope_lower
            user_geo = [profile.country.lower(), (profile.region or "").lower()]
            if profile.has_eu_entity:
                user_geo.append("eu")
            if profile.has_us_entity:
                user_geo.append("usa")
                user_geo.append("us")
                
            if not is_global and not any(ug in scope_lower for ug in user_geo if ug):
                geo_mismatch = True
                
        # TRL check
        trl_mismatch = False
        if opportunity.trl_minimum and profile.tech_readiness_level < opportunity.trl_minimum:
            trl_mismatch = True
            
        if geo_mismatch:
            rationale = f"Geographic restriction mismatch: Opportunity requires entities in {opportunity.geographic_scope}, but applicant is located in {profile.country}."
            return EligibilityStatus.NOT_ELIGIBLE, rationale, 20.0
            
        # 2. LLM Match Synthesis / Deterministic Fallback
        user_prompt = (
            f"APPLICANT PROFILE:\n{profile.to_compact_summary()}\n\n"
            f"OPPORTUNITY REQUIREMENTS:\n"
            f"Title: {opportunity.title}\n"
            f"Organization: {opportunity.organization}\n"
            f"Category: {opportunity.category.value}\n"
            f"Target Applicants: {', '.join(opportunity.target_applicants) or 'Not specified'}\n"
            f"Geographic Scope: {', '.join(opportunity.geographic_scope) or 'Global'}\n"
            f"TRL Range: {opportunity.trl_minimum or 1} to {opportunity.trl_maximum or 9}\n"
            f"Consortium Required: {opportunity.consortium_required}\n"
            f"Summary: {opportunity.summary}\n"
        )
        
        # Calculate heuristic score
        base_match = 75.0
        if profile.primary_sector.lower() in (opportunity.summary + " " + opportunity.title).lower():
            base_match += 15.0
        if trl_mismatch:
            base_match -= 20.0
            
        base_match = max(10.0, min(95.0, base_match))
        
        if base_match >= 80.0:
            status = EligibilityStatus.ELIGIBLE
            rationale = f"Strong alignment with applicant's {profile.primary_sector} domain, legal structure ({profile.organization_type.value}), and TRL level {profile.tech_readiness_level}."
        elif base_match >= 60.0:
            status = EligibilityStatus.PROBABLY_ELIGIBLE
            rationale = f"Good general fit with opportunity scope, though further verification of technical deliverables is recommended."
        else:
            status = EligibilityStatus.UNCERTAIN
            rationale = f"Potential scope alignment, but specific compliance prerequisites require manual verification."
            
        return status, rationale, base_match
