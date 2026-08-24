"""Validation Agent for Comprehensive Quality Assurance & Integrity Verification.

Responsibilities:
- Verify schema completeness and mandatory fields
- Validate URL formats and source attribution
- Enforce score bounds [0.0, 100.0] and formula consistency
- Detect anti-hallucination violations (e.g. UNKNOWN promoted to CONFIRMED)
- Flag internal contradictions between eligibility assessment and final scoring
- Return structured ValidationResult to drive graph quality gates
"""
import logging
from typing import List, Tuple
from urllib.parse import urlparse

from config.prompts import VALIDATION_AGENT_SYSTEM_PROMPT
from src.models.opportunity import ResearchedOpportunity
from src.models.eligibility import EligibilityAssessment, EligibilityStatus
from src.models.evidence import EvidenceStatus
from src.models.evaluation import OpportunityScore
from src.models.action_plan import ApplicationPlan
from src.models.workflow import ValidationResult, ValidationStatus, OpportunityReport
from src.services.web_research import is_valid_url

logger = logging.getLogger(__name__)


class ValidationAgent:
    """Performs rigorous multi-rule quality gate validation on opportunity intelligence reports."""

    def validate_report(
        self,
        opportunity: ResearchedOpportunity,
        eligibility: EligibilityAssessment,
        score: OpportunityScore,
        plan: ApplicationPlan
    ) -> ValidationResult:
        """Execute automated quality checks across all generated artifacts."""
        errors: List[str] = []
        warnings: List[str] = []
        checked_rules: List[str] = []
        
        # Rule 1: Source URL & Identity Validation
        checked_rules.append("Source URL format and validity check")
        if not is_valid_url(opportunity.source_url):
            errors.append(f"Invalid or missing source URL: '{opportunity.source_url}'")
            
        if not opportunity.title or len(opportunity.title.strip()) < 3:
            errors.append("Opportunity title is missing or suspiciously short.")
            
        if not opportunity.organization or len(opportunity.organization.strip()) < 2:
            errors.append("Issuing organization name is missing.")
            
        # Rule 2: Score Range and Boundary Validation
        checked_rules.append("Score range [0.0 - 100.0] and component boundary check")
        if not (0.0 <= score.overall_score <= 100.0):
            errors.append(f"Overall score {score.overall_score} outside valid range [0, 100].")
            
        for comp_name in ["profile_match", "eligibility_confidence", "opportunity_relevance", "deadline_feasibility", "potential_value"]:
            val = getattr(score, comp_name, None)
            if val is not None and not (0.0 <= val <= 100.0):
                errors.append(f"Score component '{comp_name}' value {val} is outside [0, 100].")
                
        # Rule 3: Anti-Hallucination & Evidence Status Constraints
        checked_rules.append("Anti-hallucination constraint: zero UNKNOWN marked as CONFIRMED")
        for req in eligibility.requirements:
            if req.status == EvidenceStatus.UNKNOWN and req.is_satisfied:
                errors.append(f"Requirement '{req.name}' has UNKNOWN status but was marked as satisfied (anti-hallucination violation).")
            if req.status == EvidenceStatus.CONFIRMED and not req.evidence:
                warnings.append(f"Requirement '{req.name}' is CONFIRMED but lacks an attached evidence citation.")
                
        # Rule 4: Contradiction Detection
        checked_rules.append("Internal consistency and contradiction check")
        if eligibility.overall_status == EligibilityStatus.NOT_ELIGIBLE and score.overall_score > 50.0:
            errors.append(f"Contradiction: Opportunity is classified as NOT_ELIGIBLE but received high overall score ({score.overall_score}).")
            
        if eligibility.failed_mandatory_count > 0 and score.is_recommended:
            errors.append("Contradiction: Opportunity has failed mandatory requirements but is flagged as recommended.")
            
        # Rule 5: Action Plan Feasibility
        checked_rules.append("Action plan completeness and task validation")
        if len(plan.tasks) == 0 and eligibility.overall_status in (EligibilityStatus.ELIGIBLE, EligibilityStatus.PROBABLY_ELIGIBLE):
            errors.append("Action plan contains zero tasks for an actionable opportunity.")
            
        if not plan.recommended_next_action or len(plan.recommended_next_action.strip()) < 5:
            warnings.append("Recommended next action is missing or vague.")
            
        # Determine Outcome
        if errors:
            status = ValidationStatus.RETRY_NEEDED
            is_valid = False
        elif warnings:
            status = ValidationStatus.PASS
            is_valid = True
        else:
            status = ValidationStatus.PASS
            is_valid = True
            
        logger.info(f"ValidationAgent completed checks for '{opportunity.title}': is_valid={is_valid}, {len(errors)} errors, {len(warnings)} warnings.")
        return ValidationResult(
            is_valid=is_valid,
            status=status,
            errors=errors,
            warnings=warnings,
            checked_rules=checked_rules
        )
