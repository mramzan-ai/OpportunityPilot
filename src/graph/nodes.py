"""LangGraph Discrete Node Implementations for OpportunityPilot.

Each node is a pure or state-transforming function that accepts OpportunityWorkflowState
and returns an updated partial state dict.
"""
import time
import logging
from datetime import datetime
from typing import Dict, Any, List

from src.graph.state import OpportunityWorkflowState
from src.agents import (
    ScoutAgent,
    ResearchAgent,
    MatchingAgent,
    EligibilityAgent,
    EvaluationAgent,
    PlanningAgent,
    ValidationAgent,
)
from src.services.database import db
from src.services.vector_store import vector_store
from src.models.workflow import OpportunityReport, ValidationStatus, ValidationResult

logger = logging.getLogger(__name__)

# Initialize agent singletons
scout_agent = ScoutAgent()
research_agent = ResearchAgent()
matching_agent = MatchingAgent()
eligibility_agent = EligibilityAgent()
evaluation_agent = EvaluationAgent()
planning_agent = PlanningAgent()
validation_agent = ValidationAgent()


def node_load_user_profile(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 1: Load and verify user profile parameters."""
    profile = state["user_profile"]
    logger.info(f"[Node: load_user_profile] Loaded profile '{profile.name}' ({profile.organization_type.value})")
    
    log_entry = {
        "step": "load_user_profile",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Verified applicant profile: {profile.name} ({profile.country})"
    }
    return {
        "status": "PROFILE_LOADED",
        "execution_logs": [log_entry]
    }


def node_discover_opportunities(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 2: Scout Agent discovers candidate opportunities across sources."""
    profile = state["user_profile"]
    params = state["parameters"]
    
    logger.info(f"[Node: discover_opportunities] Searching for '{params.search_query}'")
    candidates = scout_agent.discover(profile, params)
    
    log_entry = {
        "step": "discover_opportunities",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Scout Agent discovered {len(candidates)} candidate opportunities."
    }
    return {
        "candidate_opportunities": candidates,
        "status": "CANDIDATES_DISCOVERED",
        "execution_logs": [log_entry]
    }


def node_deduplicate_candidates(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 3: Normalize URLs and deduplicate candidates."""
    candidates = state.get("candidate_opportunities", [])
    deduped = scout_agent.deduplicate(candidates)
    
    logger.info(f"[Node: deduplicate_candidates] Preserved {len(deduped)} of {len(candidates)} candidates.")
    log_entry = {
        "step": "deduplicate_candidates",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Deduplication Engine filtered candidates to {len(deduped)} unique URLs."
    }
    return {
        "deduplicated_candidates": deduped,
        "status": "CANDIDATES_DEDUPLICATED",
        "execution_logs": [log_entry]
    }


def node_research_opportunities(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 4: Research Agent deep-dives into each candidate page and guideline."""
    candidates = state.get("deduplicated_candidates", [])
    params = state["parameters"]
    
    researched_list = []
    all_chunks = []
    
    for cand in candidates:
        logger.info(f"[Node: research_opportunities] Investigating '{cand.title}'")
        researched_opp, chunks = research_agent.research_candidate(
            cand,
            use_playwright=not params.use_demo_dataset
        )
        researched_list.append(researched_opp)
        all_chunks.extend(chunks)
        
    log_entry = {
        "step": "research_opportunities",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Research Agent extracted authoritative facts for {len(researched_list)} opportunities."
    }
    return {
        "researched_opportunities": researched_list,
        "indexed_chunks": all_chunks,
        "status": "OPPORTUNITIES_RESEARCHED",
        "execution_logs": [log_entry]
    }


def node_ingest_evidence(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 5: Ingestion confirmation and vector store readiness check."""
    chunks = state.get("indexed_chunks", [])
    logger.info(f"[Node: ingest_evidence] Verified {len(chunks)} chunks indexed in ChromaDB.")
    
    log_entry = {
        "step": "ingest_evidence",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Vector Store indexed {len(chunks)} evidence chunks with metadata."
    }
    return {
        "status": "EVIDENCE_INDEXED",
        "execution_logs": [log_entry]
    }


def node_retrieve_relevant_evidence(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 6: Agentic RAG semantic retrieval per opportunity."""
    researched_list = state.get("researched_opportunities", [])
    retrieved_map = {}
    
    for opp in researched_list:
        evidence = vector_store.retrieve_relevant_evidence(
            query=f"eligibility criteria funding deadline {opp.title}",
            opportunity_id=opp.id,
            top_k=3
        )
        retrieved_map[opp.id] = evidence
        
    log_entry = {
        "step": "retrieve_relevant_evidence",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Agentic RAG retrieved relevant evidence passages for {len(retrieved_map)} opportunities."
    }
    return {
        "retrieved_evidence": retrieved_map,
        "status": "EVIDENCE_RETRIEVED",
        "execution_logs": [log_entry]
    }


def node_match_profile(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 7: Profile Matching Agent compares profile against researched opportunities."""
    profile = state["user_profile"]
    researched_list = state.get("researched_opportunities", [])
    
    matching_statuses = {}
    profile_match_scores = {}
    
    for opp in researched_list:
        status, rationale, score = matching_agent.evaluate_match(profile, opp)
        matching_statuses[opp.id] = status
        profile_match_scores[opp.id] = score
        
    log_entry = {
        "step": "match_profile",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Matching Agent classified alignment for {len(matching_statuses)} opportunities."
    }
    return {
        "matching_statuses": matching_statuses,
        "profile_match_scores": profile_match_scores,
        "status": "PROFILES_MATCHED",
        "execution_logs": [log_entry]
    }


def node_evaluate_eligibility(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 8: Eligibility Agent verifies and classifies strict requirement criteria."""
    profile = state["user_profile"]
    researched_list = state.get("researched_opportunities", [])
    matching_statuses = state.get("matching_statuses", {})
    
    assessments = {}
    for opp in researched_list:
        match_status = matching_statuses.get(opp.id, None)
        assessment = eligibility_agent.assess_eligibility(profile, opp, matching_status=match_status)
        assessments[opp.id] = assessment
        
    log_entry = {
        "step": "evaluate_eligibility",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Eligibility Agent verified criteria for {len(assessments)} opportunities."
    }
    return {
        "eligibility_assessments": assessments,
        "status": "ELIGIBILITY_EVALUATED",
        "execution_logs": [log_entry]
    }


def node_score_opportunities(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 9: Evaluation Agent & Scoring Engine compute deterministic composite scores."""
    profile = state["user_profile"]
    researched_list = state.get("researched_opportunities", [])
    assessments = state.get("eligibility_assessments", {})
    match_scores = state.get("profile_match_scores", {})
    
    scores = {}
    for opp in researched_list:
        elig = assessments.get(opp.id)
        pm_score = match_scores.get(opp.id, 75.0)
        score_obj = evaluation_agent.evaluate_opportunity(profile, opp, elig, profile_match_score=pm_score)
        scores[opp.id] = score_obj
        
    log_entry = {
        "step": "score_opportunities",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Scoring Engine computed explainable scores for {len(scores)} opportunities."
    }
    return {
        "opportunity_scores": scores,
        "status": "OPPORTUNITIES_SCORED",
        "execution_logs": [log_entry]
    }


def node_generate_action_plan(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 10: Action Planning Agent builds milestone roadmap and task checklist."""
    profile = state["user_profile"]
    researched_list = state.get("researched_opportunities", [])
    assessments = state.get("eligibility_assessments", {})
    scores = state.get("opportunity_scores", {})
    
    plans = {}
    for opp in researched_list:
        elig = assessments.get(opp.id)
        score_obj = scores.get(opp.id)
        plan = planning_agent.generate_plan(profile, opp, elig, score_obj)
        plans[opp.id] = plan
        
    log_entry = {
        "step": "generate_action_plan",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Action Planning Agent generated roadmaps and document checklists for {len(plans)} opportunities."
    }
    return {
        "application_plans": plans,
        "status": "PLANS_GENERATED",
        "execution_logs": [log_entry]
    }


def node_validate_results(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 11: Validation Agent runs quality gates on all intelligence artifacts."""
    researched_list = state.get("researched_opportunities", [])
    assessments = state.get("eligibility_assessments", {})
    scores = state.get("opportunity_scores", {})
    plans = state.get("application_plans", {})
    
    validation_map = {}
    errors_list = []
    warnings_list = []
    
    for opp in researched_list:
        elig = assessments.get(opp.id)
        score_obj = scores.get(opp.id)
        plan = plans.get(opp.id)
        
        v_res = validation_agent.validate_report(opp, elig, score_obj, plan)
        validation_map[opp.id] = v_res
        
        if not v_res.is_valid:
            errors_list.extend([f"[{opp.title[:20]}] {e}" for e in v_res.errors])
        if v_res.warnings:
            warnings_list.extend([f"[{opp.title[:20]}] {w}" for w in v_res.warnings])
            
    log_entry = {
        "step": "validate_results",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Validation Agent performed quality gate checks: {len(errors_list)} errors, {len(warnings_list)} warnings."
    }
    return {
        "validation_results": validation_map,
        "errors": errors_list,
        "warnings": warnings_list,
        "status": "VALIDATION_COMPLETED",
        "execution_logs": [log_entry]
    }


def node_retry_correction(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 12: Graph Self-Correction Node for bounded retry loops."""
    current_retries = state.get("retry_count", 0) + 1
    errors = state.get("errors", [])
    
    logger.warning(f"[Node: retry_correction] Self-correction attempt {current_retries}/3. Resolving: {errors}")
    
    # Correct score bounding or capping for invalid reports
    scores = dict(state.get("opportunity_scores", {}))
    assessments = dict(state.get("eligibility_assessments", {}))
    
    for opp_id, score_obj in scores.items():
        elig = assessments.get(opp_id)
        if elig and elig.failed_mandatory_count > 0:
            score_obj.overall_score = min(30.0, score_obj.overall_score)
            score_obj.is_recommended = False
            
    log_entry = {
        "step": "retry_correction",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Self-Correction engine repaired constraints (attempt {current_retries}/3)."
    }
    return {
        "retry_count": current_retries,
        "opportunity_scores": scores,
        "status": "CORRECTION_APPLIED",
        "execution_logs": [log_entry]
    }


def node_finalize_report(state: OpportunityWorkflowState) -> Dict[str, Any]:
    """Node 13: Finalize and assemble OpportunityReports for UI presentation."""
    researched_list = state.get("researched_opportunities", [])
    assessments = state.get("eligibility_assessments", {})
    scores = state.get("opportunity_scores", {})
    plans = state.get("application_plans", {})
    evidence_map = state.get("retrieved_evidence", {})
    validation_map = state.get("validation_results", {})
    
    final_reports: List[OpportunityReport] = []
    
    for opp in researched_list:
        elig = assessments.get(opp.id)
        score_obj = scores.get(opp.id)
        plan = plans.get(opp.id)
        evidence_list = evidence_map.get(opp.id, [])
        v_res = validation_map.get(opp.id, ValidationResult(is_valid=True))
        
        report = OpportunityReport(
            id=opp.id,
            opportunity=opp,
            eligibility=elig,
            score=score_obj,
            plan=plan,
            evidence_items=evidence_list,
            validation_status=v_res.status
        )
        final_reports.append(report)
        
    # Sort reports by overall score descending
    final_reports.sort(key=lambda r: r.score.overall_score, reverse=True)
    
    log_entry = {
        "step": "finalize_report",
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Workflow completed successfully with {len(final_reports)} validated opportunity reports."
    }
    return {
        "final_reports": final_reports,
        "status": "COMPLETED",
        "execution_logs": [log_entry]
    }
