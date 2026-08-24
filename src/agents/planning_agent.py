"""Action Planning Agent for Milestone Roadmap and Document Generation.

Responsibilities:
- Synthesize step-by-step application plan organized by deadlines and milestones
- Compile consolidated checklist of mandatory application documents
- Identify critical path blockers and execution dependencies
- Highlight recommended single immediate next action for the applicant
"""
import logging
from typing import List, Dict, Any

from config.prompts import ACTION_PLANNING_AGENT_SYSTEM_PROMPT
from src.models.profile import UserProfile
from src.models.opportunity import ResearchedOpportunity
from src.models.eligibility import EligibilityAssessment
from src.models.evaluation import OpportunityScore
from src.models.action_plan import ApplicationPlan, ActionItem, TaskPriority, TaskCategory
from src.services.llm_service import llm_service

logger = logging.getLogger(__name__)


class PlanningAgent:
    """Generates structured execution roadmaps and application action plans."""

    def generate_plan(
        self,
        profile: UserProfile,
        opportunity: ResearchedOpportunity,
        eligibility: EligibilityAssessment,
        score: OpportunityScore
    ) -> ApplicationPlan:
        """Construct actionable application plan."""
        logger.info(f"PlanningAgent generating roadmap for opportunity '{opportunity.title}'")
        
        user_prompt = (
            f"APPLICANT PROFILE:\n{profile.to_compact_summary()}\n\n"
            f"OPPORTUNITY DETAILS:\n"
            f"Title: {opportunity.title}\n"
            f"Organization: {opportunity.organization}\n"
            f"Deadline: {opportunity.submission_deadline or 'Open / Not specified'}\n"
            f"Days Until Deadline: {score.days_until_deadline or 'N/A'}\n"
            f"Required Documents Mentioned: {', '.join(opportunity.required_documents_raw) or 'Standard grant proposal packet'}\n"
            f"Application Process Steps: {', '.join(opportunity.application_process) or 'Online portal submission'}\n"
            f"Missing Information / Blockers: {', '.join(eligibility.missing_information) or 'None'}\n"
        )
        
        try:
            plan = llm_service.generate_structured(
                system_prompt=ACTION_PLANNING_AGENT_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                output_schema=ApplicationPlan
            )
            plan.opportunity_id = opportunity.id
            return plan
        except Exception as e:
            logger.warning(f"LLM action plan generation failed ({e}); building deterministic plan.")
            return self._build_deterministic_plan(opportunity, eligibility, score)

    def _build_deterministic_plan(
        self,
        opportunity: ResearchedOpportunity,
        eligibility: EligibilityAssessment,
        score: OpportunityScore
    ) -> ApplicationPlan:
        """Deterministic roadmap builder."""
        tasks = [
            ActionItem(
                id=f"task_{opportunity.id[:6]}_1",
                title="Prepare Concept Note & Executive Pitch Deck",
                description="Draft 10-slide deck summarizing technological innovation, TRL milestones, and commercial application.",
                category=TaskCategory.PROPOSAL_DRAFTING,
                priority=TaskPriority.CRITICAL,
                relative_timing="T-28 days" if score.days_until_deadline and score.days_until_deadline > 28 else "Immediate",
                suggested_order=1,
                estimated_hours=8.0,
                is_blocker=True,
                required_inputs=["Technical Architecture", "Market Analysis"],
                deliverable="Draft Concept Note & Pitch Deck"
            ),
            ActionItem(
                id=f"task_{opportunity.id[:6]}_2",
                title="Assemble Financial Records & Corporate Eligibility Dossier",
                description="Collect Certificate of Incorporation, past 2 years audited P&L, balance sheets, and cap table.",
                category=TaskCategory.DOCUMENTATION,
                priority=TaskPriority.HIGH,
                relative_timing="T-21 days" if score.days_until_deadline and score.days_until_deadline > 21 else "Within 3 days",
                suggested_order=2,
                estimated_hours=6.0,
                is_blocker=False,
                required_inputs=["Audited Statements", "Tax Registration"],
                deliverable="Signed Financial Verification Package"
            ),
            ActionItem(
                id=f"task_{opportunity.id[:6]}_3",
                title="Draft Work Packages, Deliverables & Resource Budget",
                description="Structure work breakdown into specific work packages (WP1: Tech Development, WP2: Validation & Testing, WP3: Commercialization).",
                category=TaskCategory.PROPOSAL_DRAFTING,
                priority=TaskPriority.HIGH,
                relative_timing="T-14 days" if score.days_until_deadline and score.days_until_deadline > 14 else "Within 7 days",
                suggested_order=3,
                estimated_hours=14.0,
                is_blocker=False,
                required_inputs=["Resource Cost Matrix", "Deliverable Gantt Chart"],
                deliverable="Complete Proposal Work Package Document"
            ),
            ActionItem(
                id=f"task_{opportunity.id[:6]}_4",
                title="Portal Registration & Final Application Submission",
                description="Upload all required PDF annexes to official submission portal and verify digital cryptographic signature.",
                category=TaskCategory.PORTAL_SUBMISSION,
                priority=TaskPriority.CRITICAL,
                relative_timing="T-2 days" if score.days_until_deadline and score.days_until_deadline > 2 else "Final Deadline Day",
                suggested_order=4,
                estimated_hours=3.0,
                is_blocker=False,
                required_inputs=["Final PDF proposal", "Portal Credentials"],
                deliverable="Official Submission Confirmation & Receipt"
            )
        ]
        
        required_docs = opportunity.required_documents_raw or [
            "Executive Pitch Deck (PDF)",
            "Certificate of Incorporation",
            "Audited Financial Balance Sheets",
            "Technical Work Package Breakdown",
            "Data Management & Ethics Plan"
        ]
        
        return ApplicationPlan(
            opportunity_id=opportunity.id,
            priority=TaskPriority.CRITICAL if score.urgency.value == "CRITICAL" else TaskPriority.HIGH,
            readiness_score=round(score.overall_score, 1),
            total_estimated_hours=31.0,
            recommended_next_action=f"Begin Task 1: Draft Concept Note & Executive Pitch Deck for {opportunity.organization}.",
            blockers=eligibility.missing_information,
            required_documents=required_docs,
            tasks=tasks,
            milestone_phases={
                "Phase 1: Concept & Legal": [tasks[0].id, tasks[1].id],
                "Phase 2: Technical Proposal": [tasks[2].id],
                "Phase 3: Submission & Review": [tasks[3].id]
            }
        )
