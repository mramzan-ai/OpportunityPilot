"""Deterministic Multi-Dimensional Scoring Engine.

Formulation:
  Score = 0.25 * profile_match
        + 0.25 * eligibility_confidence
        + 0.20 * opportunity_relevance
        + 0.10 * deadline_feasibility
        + 0.10 * potential_value
        - 0.05 * application_effort
        - 0.05 * risk_factor

Hard Constraints:
- If mandatory requirement fails (NOT_ELIGIBLE), max score is capped at 30.0.
- All component scores are bounded strictly to [0.0, 100.0].
"""
import re
from datetime import datetime, date
from typing import Dict, Optional, Tuple

from src.models.profile import UserProfile
from src.models.opportunity import ResearchedOpportunity
from src.models.eligibility import EligibilityAssessment, EligibilityStatus
from src.models.evaluation import OpportunityScore, UrgencyRating


class ScoringEngine:
    """Calculates deterministic composite scores and urgency ratings."""

    WEIGHT_PROFILE = 0.25
    WEIGHT_ELIGIBILITY = 0.25
    WEIGHT_RELEVANCE = 0.20
    WEIGHT_DEADLINE = 0.10
    WEIGHT_VALUE = 0.10
    WEIGHT_EFFORT_PENALTY = 0.05
    WEIGHT_RISK_PENALTY = 0.05

    @classmethod
    def calculate_deadline_metrics(cls, deadline_str: Optional[str], deadline_date: Optional[date] = None) -> Tuple[Optional[int], UrgencyRating, float]:
        """Compute days until deadline, urgency category, and deadline feasibility score (0-100)."""
        target_date: Optional[date] = deadline_date
        
        if not target_date and deadline_str:
            # Try parsing ISO or YYYY-MM-DD
            match = re.search(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", deadline_str)
            if match:
                try:
                    target_date = date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
                except ValueError:
                    target_date = None
                    
        if not target_date:
            return None, UrgencyRating.UNKNOWN, 60.0  # Moderate default feasibility if deadline unspecified
            
        today = date.today()
        days_left = (target_date - today).days
        
        if days_left < 0:
            return days_left, UrgencyRating.CRITICAL, 0.0  # Already closed
        elif days_left < 7:
            return days_left, UrgencyRating.CRITICAL, 20.0 # Very tight
        elif days_left <= 21:
            return days_left, UrgencyRating.HIGH, 65.0     # Feasible with effort
        elif days_left <= 60:
            return days_left, UrgencyRating.MEDIUM, 90.0   # Ideal window
        else:
            return days_left, UrgencyRating.LOW, 100.0     # Ample preparation time

    @classmethod
    def compute_score(
        cls,
        opportunity: ResearchedOpportunity,
        user_profile: UserProfile,
        eligibility: EligibilityAssessment,
        raw_components: Optional[Dict[str, float]] = None,
        rationales: Optional[Dict[str, str]] = None
    ) -> OpportunityScore:
        """Compute transparent deterministic composite score."""
        raw_components = raw_components or {}
        rationales = rationales or {}
        
        # 1. Profile Match Score (0-100)
        profile_match = float(raw_components.get("profile_match", 75.0))
        # Rule check: adjust if sector or entity type align
        if user_profile.primary_sector.lower() in (opportunity.summary + " " + opportunity.title).lower():
            profile_match = min(100.0, profile_match + 10.0)
            
        # 2. Eligibility Confidence Score (0-100)
        if eligibility.overall_status == EligibilityStatus.NOT_ELIGIBLE or eligibility.failed_mandatory_count > 0:
            eligibility_score = 10.0
        elif eligibility.overall_status == EligibilityStatus.ELIGIBLE:
            eligibility_score = 95.0
        elif eligibility.overall_status == EligibilityStatus.PROBABLY_ELIGIBLE:
            eligibility_score = 80.0
        else:
            eligibility_score = 50.0  # UNCERTAIN
            
        # 3. Opportunity Relevance Score (0-100)
        opportunity_relevance = float(raw_components.get("opportunity_relevance", 70.0))
        
        # 4. Deadline Feasibility Score (0-100)
        days_left, urgency, deadline_score = cls.calculate_deadline_metrics(
            opportunity.submission_deadline,
            opportunity.deadline_date
        )
        if "deadline_feasibility" in raw_components:
            deadline_score = float(raw_components["deadline_feasibility"])
            
        # 5. Potential Value Score (0-100)
        potential_value = float(raw_components.get("potential_value", 75.0))
        if opportunity.funding_amount_max_usd:
            if opportunity.funding_amount_max_usd >= 1_000_000:
                potential_value = min(100.0, potential_value + 15.0)
            elif opportunity.funding_amount_max_usd >= 200_000:
                potential_value = min(100.0, potential_value + 5.0)
                
        # 6. Effort & Risk Penalties (0-100)
        application_effort = float(raw_components.get("application_effort", 50.0))
        risk_factor = float(raw_components.get("risk_factor", 25.0))
        
        if opportunity.consortium_required and not user_profile.has_eu_entity:
            risk_factor = min(100.0, risk_factor + 20.0)
            
        # Clamp all inputs between 0 and 100
        profile_match = max(0.0, min(100.0, profile_match))
        eligibility_score = max(0.0, min(100.0, eligibility_score))
        opportunity_relevance = max(0.0, min(100.0, opportunity_relevance))
        deadline_score = max(0.0, min(100.0, deadline_score))
        potential_value = max(0.0, min(100.0, potential_value))
        application_effort = max(0.0, min(100.0, application_effort))
        risk_factor = max(0.0, min(100.0, risk_factor))
        
        # Deterministic Formula Calculation
        weighted_score = (
            (cls.WEIGHT_PROFILE * profile_match) +
            (cls.WEIGHT_ELIGIBILITY * eligibility_score) +
            (cls.WEIGHT_RELEVANCE * opportunity_relevance) +
            (cls.WEIGHT_DEADLINE * deadline_score) +
            (cls.WEIGHT_VALUE * potential_value) -
            (cls.WEIGHT_EFFORT_PENALTY * application_effort) -
            (cls.WEIGHT_RISK_PENALTY * risk_factor)
        )
        
        # Normalize to 0-100
        # Positive terms sum to 0.90, penalties subtract up to 0.10.
        # Scale by (1 / 0.80) to ensure high performers reach 100
        final_score = round(max(0.0, min(100.0, (weighted_score / 0.80))), 1)
        
        # Hard Guardrail: Mandatory eligibility failure caps final score at 30.0
        if eligibility.overall_status == EligibilityStatus.NOT_ELIGIBLE:
            final_score = min(30.0, final_score)
            is_rec = False
        else:
            is_rec = (final_score >= 68.0 and eligibility.overall_status in (EligibilityStatus.ELIGIBLE, EligibilityStatus.PROBABLY_ELIGIBLE))
            
        default_rationales = {
            "profile_match": rationales.get("profile_match", f"Match based on sector ({user_profile.primary_sector}) and stage ({user_profile.stage.value})."),
            "eligibility": rationales.get("eligibility", f"Eligibility status: {eligibility.overall_status.value} with {eligibility.confirmed_requirements_count} confirmed requirements."),
            "relevance": rationales.get("relevance", f"Strategic fit for {opportunity.category.value} opportunity in {opportunity.organization}."),
            "deadline": rationales.get("deadline", f"Deadline urgency: {urgency.value} ({days_left if days_left is not None else 'N/A'} days remaining)."),
            "potential_value": rationales.get("potential_value", f"Funding / award upside assessed based on scope and funding tier."),
            "effort_and_risk": rationales.get("effort_and_risk", f"Application effort ({application_effort:.0f}/100) and risk exposure ({risk_factor:.0f}/100).")
        }
        
        return OpportunityScore(
            opportunity_id=opportunity.id,
            overall_score=final_score,
            profile_match=round(profile_match, 1),
            eligibility_confidence=round(eligibility_score, 1),
            opportunity_relevance=round(opportunity_relevance, 1),
            deadline_feasibility=round(deadline_score, 1),
            potential_value=round(potential_value, 1),
            application_effort=round(application_effort, 1),
            risk_factor=round(risk_factor, 1),
            rationales=default_rationales,
            urgency=urgency,
            days_until_deadline=days_left,
            is_recommended=is_rec
        )
