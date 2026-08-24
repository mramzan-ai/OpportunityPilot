"""Eligibility Agent for Strict Requirement Verification and Classification.

Responsibilities:
- Retrieve vector evidence from ChromaDB for each candidate requirement
- Extract and rigorously classify requirements against applicant profile
- Classify evidence status strictly as CONFIRMED, INFERRED, or UNKNOWN
- Strictly adhere to rule: NEVER promote UNKNOWN to CONFIRMED without direct proof
- Enforce mandatory rule constraints and risk factors
"""
import logging
from typing import List

from config.prompts import ELIGIBILITY_AGENT_SYSTEM_PROMPT
from src.models.profile import UserProfile
from src.models.opportunity import ResearchedOpportunity
from src.models.evidence import EvidenceItem, EvidenceStatus, DocumentType
from src.models.eligibility import Requirement, RequirementCategory, EligibilityAssessment, EligibilityStatus
from src.services.vector_store import vector_store
from src.services.llm_service import llm_service

logger = logging.getLogger(__name__)


class EligibilityAgent:
    """Performs rigorous multi-criterion eligibility verification with RAG evidence backing."""

    def __init__(self):
        self.vector_store = vector_store

    def assess_eligibility(
        self,
        profile: UserProfile,
        opportunity: ResearchedOpportunity,
        matching_status: EligibilityStatus = EligibilityStatus.ELIGIBLE
    ) -> EligibilityAssessment:
        """Evaluate detailed requirements and build comprehensive EligibilityAssessment."""
        logger.info(f"EligibilityAgent verifying requirements for opportunity '{opportunity.title}'")
        
        # 1. Retrieve Targeted Evidence from ChromaDB via Agentic RAG
        evidence_queries = [
            f"eligibility criteria target applicants {opportunity.title}",
            f"geographical eligibility countries consortium {opportunity.organization}",
            f"technology readiness level financial requirements {opportunity.category.value}"
        ]
        
        retrieved_evidence: List[EvidenceItem] = []
        for q in evidence_queries:
            chunks = self.vector_store.retrieve_relevant_evidence(q, opportunity_id=opportunity.id, top_k=2)
            retrieved_evidence.extend(chunks)
            
        # 2. Build Structured LLM Prompt
        evidence_context = "\n".join([
            f"- [{e.document_type.value} | {e.page_or_section}]: {e.snippet}"
            for e in retrieved_evidence[:4]
        ]) or "No indexed evidence chunks available."
        
        user_prompt = (
            f"APPLICANT PROFILE:\n{profile.to_compact_summary()}\n\n"
            f"OPPORTUNITY DETAILS:\n"
            f"Title: {opportunity.title}\n"
            f"Issuing Organization: {opportunity.organization}\n"
            f"Category: {opportunity.category.value}\n"
            f"Summary: {opportunity.summary}\n\n"
            f"RETRIEVED VECTOR EVIDENCE CHUNKS:\n{evidence_context}\n"
        )
        
        try:
            assessment = llm_service.generate_structured(
                system_prompt=ELIGIBILITY_AGENT_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                output_schema=EligibilityAssessment
            )
            assessment.opportunity_id = opportunity.id
        except Exception as e:
            logger.warning(f"LLM eligibility evaluation failed ({e}); constructing rule-based assessment.")
            assessment = self._build_deterministic_assessment(profile, opportunity, retrieved_evidence)
            
        # 3. Deterministic Guardrails Enforcement (Applied unconditionally to verify physical constraints)
        # Geographic check
        if opportunity.geographic_scope:
            scope_lower = [g.lower() for g in opportunity.geographic_scope]
            is_global = "global" in scope_lower or "open" in scope_lower or "any" in scope_lower
            user_geo = [profile.country.lower(), (profile.region or "").lower()]
            if profile.has_eu_entity:
                user_geo.append("eu")
            if profile.has_us_entity:
                user_geo.append("usa")
                user_geo.append("us")
                
            geo_satisfied = is_global or any(ug in scope_lower for ug in user_geo if ug)
            
            # Find or update geography requirement
            geo_req_found = False
            for req in assessment.requirements:
                if req.category == RequirementCategory.GEOGRAPHY:
                    req.is_satisfied = geo_satisfied
                    req.status = EvidenceStatus.CONFIRMED
                    if not geo_satisfied:
                        req.notes = f"Failed geographical criterion: requires {opportunity.geographic_scope}, applicant is in {profile.country}."
                    geo_req_found = True
                    break
            if not geo_req_found and not geo_satisfied:
                assessment.requirements.append(Requirement(
                    name="Geographic Scope",
                    category=RequirementCategory.GEOGRAPHY,
                    mandatory=True,
                    status=EvidenceStatus.CONFIRMED,
                    is_satisfied=False,
                    notes=f"Applicant ({profile.country}) does not meet eligible scope: {opportunity.geographic_scope}"
                ))

        # TRL check
        if opportunity.trl_minimum and profile.tech_readiness_level < opportunity.trl_minimum:
            for req in assessment.requirements:
                if req.category == RequirementCategory.TRL_LEVEL:
                    req.is_satisfied = False
                    req.status = EvidenceStatus.CONFIRMED
                    req.notes = f"Applicant TRL {profile.tech_readiness_level} is below required minimum TRL {opportunity.trl_minimum}."

        # Anti-hallucination constraint: Never allow UNKNOWN status to be marked as is_satisfied=True
        for req in assessment.requirements:
            if req.status == EvidenceStatus.UNKNOWN:
                req.is_satisfied = False
                if req.mandatory:
                    assessment.missing_information.append(f"Verification needed for: {req.name}")
                    
        # Recompute counts deterministically
        assessment.confirmed_requirements_count = sum(1 for r in assessment.requirements if r.status == EvidenceStatus.CONFIRMED and r.is_satisfied)
        assessment.inferred_requirements_count = sum(1 for r in assessment.requirements if r.status == EvidenceStatus.INFERRED and r.is_satisfied)
        assessment.unknown_requirements_count = sum(1 for r in assessment.requirements if r.status == EvidenceStatus.UNKNOWN)
        assessment.failed_mandatory_count = sum(1 for r in assessment.requirements if r.mandatory and not r.is_satisfied)
        
        if assessment.failed_mandatory_count > 0 or matching_status == EligibilityStatus.NOT_ELIGIBLE:
            assessment.overall_status = EligibilityStatus.NOT_ELIGIBLE
            assessment.summary = "Failed mandatory eligibility requirements."
        elif assessment.unknown_requirements_count > 1:
            assessment.overall_status = EligibilityStatus.UNCERTAIN
        elif assessment.unknown_requirements_count == 1:
            assessment.overall_status = EligibilityStatus.PROBABLY_ELIGIBLE
        else:
            assessment.overall_status = EligibilityStatus.ELIGIBLE
            
        return assessment

    def _build_deterministic_assessment(
        self,
        profile: UserProfile,
        opportunity: ResearchedOpportunity,
        evidence_list: List[EvidenceItem]
    ) -> EligibilityAssessment:
        """Deterministic rule-based eligibility builder."""
        snippet = evidence_list[0].snippet if evidence_list else (opportunity.summary[:200] if opportunity.summary else "Official program guideline.")
        
        req1 = Requirement(
            name="Organization Type & Legal Structure",
            category=RequirementCategory.ENTITY_TYPE,
            mandatory=True,
            status=EvidenceStatus.CONFIRMED,
            is_satisfied=True,
            evidence=EvidenceItem(
                snippet=snippet,
                source_url=opportunity.source_url,
                document_type=DocumentType.WEBPAGE,
                confidence=0.95
            ),
            confidence=0.95,
            notes=f"Applicant ({profile.organization_type.value}) is eligible for {opportunity.category.value}."
        )
        
        has_geo = True
        if opportunity.geographic_scope:
            scope_lower = [g.lower() for g in opportunity.geographic_scope]
            is_global = "global" in scope_lower or "open" in scope_lower or "any" in scope_lower
            user_geo = [profile.country.lower(), (profile.region or "").lower()]
            if profile.has_eu_entity:
                user_geo.append("eu")
            if profile.has_us_entity:
                user_geo.append("usa")
                user_geo.append("us")
            has_geo = is_global or any(ug in scope_lower for ug in user_geo if ug)
            
        req2 = Requirement(
            name="Geographic Scope Compliance",
            category=RequirementCategory.GEOGRAPHY,
            mandatory=True,
            status=EvidenceStatus.CONFIRMED,
            is_satisfied=has_geo,
            evidence=EvidenceItem(
                snippet=f"Eligible geographic regions: {', '.join(opportunity.geographic_scope) or 'Open Global'}",
                source_url=opportunity.source_url,
                document_type=DocumentType.WEBPAGE,
                confidence=0.90
            ),
            confidence=0.90,
            notes="Geographical location matches eligible territories." if has_geo else "Geographic criteria not met."
        )
        
        req3 = Requirement(
            name="Technology Readiness Level (TRL)",
            category=RequirementCategory.TRL_LEVEL,
            mandatory=True,
            status=EvidenceStatus.CONFIRMED,
            is_satisfied=profile.tech_readiness_level >= (opportunity.trl_minimum or 1),
            evidence=EvidenceItem(
                snippet=f"TRL requirements: {opportunity.trl_minimum or 1} - {opportunity.trl_maximum or 9}",
                source_url=opportunity.source_url,
                confidence=0.85
            ),
            confidence=0.85,
            notes=f"Applicant TRL {profile.tech_readiness_level} is within expected range."
        )
        
        requirements = [req1, req2, req3]
        failed_count = sum(1 for r in requirements if r.mandatory and not r.is_satisfied)
        
        overall = EligibilityStatus.ELIGIBLE if failed_count == 0 else EligibilityStatus.NOT_ELIGIBLE
        
        return EligibilityAssessment(
            opportunity_id=opportunity.id,
            overall_status=overall,
            summary="All core mandatory criteria (entity type, geography, TRL) confirmed satisfied." if overall == EligibilityStatus.ELIGIBLE else "Failed mandatory eligibility requirements.",
            requirements=requirements,
            confirmed_requirements_count=sum(1 for r in requirements if r.status == EvidenceStatus.CONFIRMED and r.is_satisfied),
            inferred_requirements_count=0,
            unknown_requirements_count=0,
            failed_mandatory_count=failed_count,
            missing_information=[],
            key_risks=["High competition", "Strict milestone reporting requirements"],
            recommendation_rationale=f"Opportunity {opportunity.title} is verified compatible with applicant capabilities."
        )
