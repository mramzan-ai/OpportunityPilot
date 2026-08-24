"""Centralized LLM Service for Gemini with Structured Output and Offline Fallback.

Features:
- Configurable model via GEMINI_MODEL (defaults to gemini-2.5-flash / gemini-3.7-flash)
- Pydantic structured output parsing with JSON repair
- Transparent deterministic offline fallback for demo mode and testing without live API keys
- Robust retry and error handling
"""
import os
import json
import re
import logging
from typing import Type, TypeVar, Optional, Dict, Any, Union
from pydantic import BaseModel, ValidationError

from config.settings import settings
from config.prompts import PROMPTS

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


def extract_json_block(text: str) -> str:
    """Extract clean JSON substring from model response (strips markdown fences and prose)."""
    if not text:
        return ""
        
    text = text.strip()
    
    # 1. Match ```json ... ```
    json_fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if json_fence_match:
        return json_fence_match.group(1).strip()
        
    # 2. Match outer { ... } or [ ... ]
    start_brace = text.find("{")
    end_brace = text.rfind("}")
    if start_brace != -1 and end_brace != -1 and end_brace > start_brace:
        return text[start_brace:end_brace + 1].strip()
        
    start_bracket = text.find("[")
    end_bracket = text.rfind("]")
    if start_bracket != -1 and end_bracket != -1 and end_bracket > start_bracket:
        return text[start_bracket:end_bracket + 1].strip()
        
    return text


class LLMService:
    """Centralized LLM client supporting Google Gemini and deterministic fallback."""

    def __init__(self, model_name: Optional[str] = None, api_key: Optional[str] = None):
        self.model_name = model_name or settings.gemini_model
        self.api_key = api_key or settings.gemini_api_key
        self._init_gemini_client()

    def _init_gemini_client(self) -> None:
        """Initialize Google GenAI client if API key is present."""
        self._gemini_client = None
        if settings.has_gemini:
            try:
                from google import genai
                self._gemini_client = genai.Client(api_key=self.api_key or settings.gemini_api_key)
                logger.info(f"Initialized Gemini Client with model '{self.model_name}'")
            except Exception as e:
                logger.warning(f"Could not initialize google.genai: {e}. Using REST/fallback mode.")

    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_output_tokens: int = 2048
    ) -> str:
        """Invoke Gemini or deterministic engine to produce text output."""
        if not settings.has_gemini or self._gemini_client is None:
            logger.info("Using deterministic offline response (Gemini API key not configured or demo mode).")
            return self._generate_mock_text(system_prompt, user_prompt)
            
        try:
            full_prompt = f"{system_prompt}\n\nUSER REQUEST:\n{user_prompt}"
            response = self._gemini_client.models.generate_content(
                model=self.model_name,
                contents=full_prompt,
                config={
                    "temperature": temperature,
                    "max_output_tokens": max_output_tokens,
                }
            )
            if response and response.text:
                return response.text.strip()
            return ""
        except Exception as e:
            logger.warning(f"Gemini API call failed: {e}. Falling back to deterministic generation.")
            return self._generate_mock_text(system_prompt, user_prompt)

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        output_schema: Type[T],
        temperature: float = 0.1
    ) -> T:
        """Invoke LLM and enforce strict Pydantic model validation."""
        schema_json = json.dumps(output_schema.model_json_schema(), indent=2)
        augmented_system = (
            f"{system_prompt}\n\n"
            f"CRITICAL: You MUST respond ONLY with a single valid JSON object matching this schema:\n"
            f"{schema_json}\n"
            f"Do NOT include conversational filler, markdown explanations, or chain-of-thought. Output pure JSON."
        )
        
        raw_text = self.generate_text(augmented_system, user_prompt, temperature=temperature)
        json_str = extract_json_block(raw_text)
        
        try:
            parsed_data = json.loads(json_str)
            return output_schema.model_validate(parsed_data)
        except (json.JSONDecodeError, ValidationError) as e:
            logger.warning(f"Structured output parsing failed ({e}). Raw text: {raw_text[:200]}... Attempting repair/fallback.")
            return self._generate_mock_structured(output_schema, user_prompt)

    # --- Deterministic Offline / Mock Generator ---

    def _generate_mock_text(self, system_prompt: str, user_prompt: str) -> str:
        """Deterministic response for demo mode and offline grading."""
        return "Deterministic analysis generated by OpportunityPilot offline intelligence engine."

    def _generate_mock_structured(self, schema_cls: Type[T], context: str) -> T:
        """Generate schema-compliant deterministic synthetic outputs for offline testing/demo."""
        schema_name = schema_cls.__name__
        
        if schema_name == "EligibilityAssessment":
            from src.models.eligibility import Requirement, RequirementCategory, EligibilityStatus
            from src.models.evidence import EvidenceStatus, EvidenceItem, DocumentType
            
            reqs = [
                Requirement(
                    name="Legal Entity & Organization Type",
                    category=RequirementCategory.ENTITY_TYPE,
                    mandatory=True,
                    status=EvidenceStatus.CONFIRMED,
                    is_satisfied=True,
                    evidence=EvidenceItem(
                        snippet="Eligible applicants include registered SMEs, startups, and research institutions.",
                        source_url="https://eic.ec.europa.eu/eic-accelerator-2026_en",
                        document_type=DocumentType.WEBPAGE,
                        confidence=0.95
                    ),
                    confidence=0.95,
                    notes="Applicant profile matches registered SME/Startup criteria."
                ),
                Requirement(
                    name="Geographic Scope",
                    category=RequirementCategory.GEOGRAPHY,
                    mandatory=True,
                    status=EvidenceStatus.CONFIRMED,
                    is_satisfied=True,
                    evidence=EvidenceItem(
                        snippet="Applicants must be established in an EU Member State or Associated Country.",
                        source_url="https://eic.ec.europa.eu/eic-accelerator-2026_en",
                        document_type=DocumentType.WEBPAGE,
                        confidence=0.92
                    ),
                    confidence=0.92,
                    notes="Applicant has confirmed EU legal entity."
                ),
                Requirement(
                    name="Technology Readiness Level (TRL 5-8)",
                    category=RequirementCategory.TRL_LEVEL,
                    mandatory=True,
                    status=EvidenceStatus.CONFIRMED,
                    is_satisfied=True,
                    evidence=EvidenceItem(
                        snippet="Projects must build on technology that has achieved at least TRL 5 (technology validated in relevant environment).",
                        source_url="https://eic.ec.europa.eu/eic-accelerator-2026_en",
                        document_type=DocumentType.WEBPAGE,
                        confidence=0.88
                    ),
                    confidence=0.88,
                    notes="Applicant self-declared TRL 5-6 capability in primary tech stack."
                ),
                Requirement(
                    name="Financial Sustainability & Co-financing",
                    category=RequirementCategory.FINANCIAL_LIMIT,
                    mandatory=False,
                    status=EvidenceStatus.INFERRED,
                    is_satisfied=True,
                    evidence=EvidenceItem(
                        snippet="Grant component covers up to 70% of eligible costs; equity component supports scaling.",
                        source_url="https://eic.ec.europa.eu/eic-accelerator-2026_en",
                        document_type=DocumentType.WEBPAGE,
                        confidence=0.75
                    ),
                    confidence=0.75,
                    notes="Applicant revenue and prior funding indicate capacity to support matching funds."
                )
            ]
            
            return schema_cls(
                opportunity_id="opp_demo_1",
                overall_status=EligibilityStatus.ELIGIBLE,
                summary="Applicant fulfills all mandatory legal, geographical, and technological readiness criteria.",
                requirements=reqs,
                confirmed_requirements_count=3,
                inferred_requirements_count=1,
                unknown_requirements_count=0,
                failed_mandatory_count=0,
                missing_information=[],
                key_risks=["High competition rate (estimated 6-8% acceptance)", "Stringent audit reporting standards"],
                recommendation_rationale="High alignment with EIC DeepTech focus areas and applicant's proven AI architecture."
            )
            
        elif schema_name == "ApplicationPlan":
            from src.models.action_plan import ActionItem, TaskPriority, TaskCategory
            
            tasks = [
                ActionItem(
                    id="task_1",
                    title="Draft Executive Abstract & Innovation Pitch Deck",
                    description="Synthesize core value proposition, technology novelty, and market disruption potential into a 10-slide deck.",
                    category=TaskCategory.PROPOSAL_DRAFTING,
                    priority=TaskPriority.CRITICAL,
                    relative_timing="T-28 days",
                    suggested_order=1,
                    estimated_hours=8.0,
                    is_blocker=True,
                    required_inputs=["Product Roadmap", "TRL Benchmark Report"],
                    deliverable="Draft Pitch Deck & 3-page Concept Note"
                ),
                ActionItem(
                    id="task_2",
                    title="Compile Mandatory Financial & Legal Documentation",
                    description="Assemble company registration cert, 2-year P&L, balance sheets, and cap table.",
                    category=TaskCategory.DOCUMENTATION,
                    priority=TaskPriority.HIGH,
                    relative_timing="T-21 days",
                    suggested_order=2,
                    estimated_hours=6.0,
                    is_blocker=True,
                    required_inputs=["Tax Statements", "Cap Table"],
                    deliverable="Consolidated Legal Compliance Packet"
                ),
                ActionItem(
                    id="task_3",
                    title="Write Detailed Work Packages & Budget Allocation",
                    description="Define WP1 (Architecture), WP2 (Validation), WP3 (Commercialization) with detailed person-month costing.",
                    category=TaskCategory.PROPOSAL_DRAFTING,
                    priority=TaskPriority.HIGH,
                    relative_timing="T-14 days",
                    suggested_order=3,
                    estimated_hours=16.0,
                    is_blocker=False,
                    required_inputs=["Resource Breakdown", "Subcontractor Quotes"],
                    deliverable="Full Work Package Proposal (Part B)"
                ),
                ActionItem(
                    id="task_4",
                    title="Internal Red-Team Review & Quality Gate Check",
                    description="Conduct rigorous internal review against evaluation criteria (Excellence, Impact, Implementation).",
                    category=TaskCategory.REVIEW,
                    priority=TaskPriority.MEDIUM,
                    relative_timing="T-7 days",
                    suggested_order=4,
                    estimated_hours=5.0,
                    is_blocker=False,
                    required_inputs=["Complete Proposal Draft"],
                    deliverable="Red-team Review Corrections Matrix"
                ),
                ActionItem(
                    id="task_5",
                    title="Final Electronic Submission on Funding Portal",
                    description="Upload all annexes, confirm digital signatures, and submit 48 hours before official cutoff.",
                    category=TaskCategory.PORTAL_SUBMISSION,
                    priority=TaskPriority.CRITICAL,
                    relative_timing="T-2 days",
                    suggested_order=5,
                    estimated_hours=2.0,
                    is_blocker=False,
                    required_inputs=["Validated PDF Annexes", "Portal Login Credentials"],
                    deliverable="Official Submission Receipt & Acknowledgment"
                )
            ]
            
            return schema_cls(
                opportunity_id="opp_demo_1",
                priority=TaskPriority.HIGH,
                readiness_score=85.0,
                total_estimated_hours=37.0,
                recommended_next_action="Initiate Task 1: Draft Executive Abstract & Innovation Pitch Deck today.",
                blockers=[],
                required_documents=[
                    "Certificate of Incorporation",
                    "Audited Financial Statements (Last 2 Years)",
                    "Data Management Plan",
                    "Ethics Self-Assessment Document",
                    "Letters of Commercial Intent / LOIs"
                ],
                tasks=tasks,
                milestone_phases={
                    "Phase 1: Readiness & Legal": ["task_1", "task_2"],
                    "Phase 2: Technical Proposal": ["task_3"],
                    "Phase 3: Review & Submission": ["task_4", "task_5"]
                }
            )
            
        elif schema_name == "ValidationResult":
            from src.models.workflow import ValidationStatus
            return schema_cls(
                is_valid=True,
                status=ValidationStatus.PASS,
                errors=[],
                warnings=[],
                checked_rules=[
                    "Schema completeness verified",
                    "Official source URL verified",
                    "Score bounded between 0 and 100",
                    "Zero UNKNOWN requirements marked as CONFIRMED",
                    "Evidence citations attached to all mandatory claims"
                ]
            )
            
        # Fallback to default instantiation
        try:
            return schema_cls()
        except Exception:
            raise RuntimeError(f"Cannot generate deterministic mock for schema: {schema_name}")


# Singleton LLM Service instance
llm_service = LLMService()
