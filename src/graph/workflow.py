"""LangGraph Workflow Compilation and Execution Engine.

Builds and executes the stateful multi-agent intelligence pipeline with deterministic nodes,
conditional quality gate routing, error recovery, persistence, and optional notifications.
"""
import uuid
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional, Callable

from langgraph.graph import StateGraph, START, END

from config.settings import settings
from src.models.profile import UserProfile
from src.models.workflow import WorkflowParameters, WorkflowResult, ValidationResult
from src.models.notification import NotificationPayload, NotificationType, NotificationChannel
from src.graph.state import OpportunityWorkflowState
from src.graph.nodes import (
    node_load_user_profile,
    node_discover_opportunities,
    node_deduplicate_candidates,
    node_research_opportunities,
    node_ingest_evidence,
    node_retrieve_relevant_evidence,
    node_match_profile,
    node_evaluate_eligibility,
    node_score_opportunities,
    node_generate_action_plan,
    node_validate_results,
    node_retry_correction,
    node_finalize_report,
)
from src.graph.edges import decide_quality_gate
from src.services.database import db
from src.services.notification_service import NotificationService

logger = logging.getLogger(__name__)


def build_opportunity_graph():
    """Construct and compile the OpportunityPilot LangGraph pipeline."""
    graph_builder = StateGraph(OpportunityWorkflowState)
    
    # 1. Register Nodes
    graph_builder.add_node("load_user_profile", node_load_user_profile)
    graph_builder.add_node("discover_opportunities", node_discover_opportunities)
    graph_builder.add_node("deduplicate_candidates", node_deduplicate_candidates)
    graph_builder.add_node("research_opportunities", node_research_opportunities)
    graph_builder.add_node("ingest_evidence", node_ingest_evidence)
    graph_builder.add_node("retrieve_relevant_evidence", node_retrieve_relevant_evidence)
    graph_builder.add_node("match_profile", node_match_profile)
    graph_builder.add_node("evaluate_eligibility", node_evaluate_eligibility)
    graph_builder.add_node("score_opportunities", node_score_opportunities)
    graph_builder.add_node("generate_action_plan", node_generate_action_plan)
    graph_builder.add_node("validate_results", node_validate_results)
    graph_builder.add_node("retry_correction", node_retry_correction)
    graph_builder.add_node("finalize_report", node_finalize_report)
    
    # 2. Linear Edge Pipeline
    graph_builder.add_edge(START, "load_user_profile")
    graph_builder.add_edge("load_user_profile", "discover_opportunities")
    graph_builder.add_edge("discover_opportunities", "deduplicate_candidates")
    graph_builder.add_edge("deduplicate_candidates", "research_opportunities")
    graph_builder.add_edge("research_opportunities", "ingest_evidence")
    graph_builder.add_edge("ingest_evidence", "retrieve_relevant_evidence")
    graph_builder.add_edge("retrieve_relevant_evidence", "match_profile")
    graph_builder.add_edge("match_profile", "evaluate_eligibility")
    graph_builder.add_edge("evaluate_eligibility", "score_opportunities")
    graph_builder.add_edge("score_opportunities", "generate_action_plan")
    graph_builder.add_edge("generate_action_plan", "validate_results")
    
    # 3. Conditional Quality Gate Edge
    graph_builder.add_conditional_edges(
        "validate_results",
        decide_quality_gate,
        {
            "finalize_report": "finalize_report",
            "retry_correction": "retry_correction"
        }
    )
    
    # Retry loops back into scoring & validation
    graph_builder.add_edge("retry_correction", "score_opportunities")
    graph_builder.add_edge("finalize_report", END)
    
    # Compile
    return graph_builder.compile()


# Compiled Singleton Graph
opportunity_graph = build_opportunity_graph()


def run_opportunity_workflow(
    profile: UserProfile,
    params: WorkflowParameters,
    progress_callback: Optional[Callable[[str, int, str], None]] = None
) -> WorkflowResult:
    """Execute the end-to-end OpportunityPilot LangGraph workflow.
    
    Args:
        profile: The applicant profile
        params: Discovery and execution parameters
        progress_callback: Optional UI callback (step_name, percentage, message)
        
    Returns:
        Validated WorkflowResult domain model
    """
    workflow_id = f"wf_{uuid.uuid4().hex[:10]}"
    start_ts = time.time()
    logger.info(f"Starting OpportunityPilot Workflow '{workflow_id}' for '{profile.name}'")
    
    # Initialize State
    initial_state: OpportunityWorkflowState = {
        "workflow_id": workflow_id,
        "start_time": datetime.utcnow().isoformat(),
        "status": "INITIALIZED",
        "retry_count": 0,
        "user_profile": profile,
        "parameters": params,
        "candidate_opportunities": [],
        "deduplicated_candidates": [],
        "researched_opportunities": [],
        "indexed_chunks": [],
        "retrieved_evidence": {},
        "matching_statuses": {},
        "profile_match_scores": {},
        "eligibility_assessments": {},
        "opportunity_scores": {},
        "application_plans": {},
        "validation_results": {},
        "final_reports": [],
        "errors": [],
        "warnings": [],
        "execution_logs": []
    }
    
    current_state = initial_state
    
    step_descriptions = {
        "load_user_profile": (10, "Loading and validating applicant profile..."),
        "discover_opportunities": (25, "Scout Agent searching live & configured opportunity sources..."),
        "deduplicate_candidates": (35, "Normalizing source URLs and deduplicating candidate opportunities..."),
        "research_opportunities": (50, "Research Agent extracting authoritative guidelines and official facts..."),
        "ingest_evidence": (60, "Vector Ingestion Pipeline chunking and indexing into ChromaDB..."),
        "retrieve_relevant_evidence": (68, "Agentic RAG retrieving semantic evidence passages..."),
        "match_profile": (75, "Matching Agent evaluating applicant fit and domain compatibility..."),
        "evaluate_eligibility": (82, "Eligibility Agent verifying mandatory criteria against evidence..."),
        "score_opportunities": (88, "Evaluation Agent & Scoring Engine computing deterministic score matrix..."),
        "generate_action_plan": (94, "Action Planning Agent generating milestone roadmaps and checklist..."),
        "validate_results": (97, "Validation Agent executing quality gates & anti-hallucination checks..."),
        "retry_correction": (95, "Quality Gate triggered self-correction loop..."),
        "finalize_report": (100, "Consolidating final validated intelligence reports...")
    }
    
    try:
        # Stream graph nodes execution
        for output in opportunity_graph.stream(initial_state):
            for node_name, node_state_update in output.items():
                logger.info(f"Graph executed node: {node_name}")
                
                # Merge updates into current state
                for k, v in node_state_update.items():
                    if k in ("errors", "warnings", "execution_logs"):
                        current_state[k] = current_state.get(k, []) + v
                    else:
                        current_state[k] = v
                        
                if progress_callback and node_name in step_descriptions:
                    pct, msg = step_descriptions[node_name]
                    progress_callback(node_name, pct, msg)
                    
    except Exception as e:
        logger.error(f"Fatal error during graph execution: {e}", exc_info=True)
        current_state["errors"] = current_state.get("errors", []) + [f"Graph execution failure: {str(e)}"]
        current_state["status"] = "FAILED"
        
    duration = round(time.time() - start_ts, 2)
    reports = current_state.get("final_reports", [])
    
    # Filter by user min_score_threshold if specified
    filtered_reports = [r for r in reports if r.score.overall_score >= params.min_score_threshold]
    if not filtered_reports and reports:
        filtered_reports = reports  # Keep best matches if all below high threshold
        
    # Build validation summary
    val_status = "PASS"
    all_checked = []
    val_map = current_state.get("validation_results", {})
    for v in val_map.values():
        all_checked.extend(v.checked_rules)
        if not v.is_valid:
            val_status = "FAIL_WITH_WARNINGS"
            
    val_summary = ValidationResult(
        is_valid=(val_status == "PASS"),
        errors=current_state.get("errors", []),
        warnings=current_state.get("warnings", []),
        checked_rules=list(set(all_checked))
    )
    
    workflow_result = WorkflowResult(
        workflow_id=workflow_id,
        timestamp=datetime.utcnow(),
        user_profile=profile,
        parameters=params,
        candidate_count=len(current_state.get("candidate_opportunities", [])),
        researched_count=len(current_state.get("researched_opportunities", [])),
        accepted_reports_count=len(filtered_reports),
        reports=filtered_reports,
        validation_result=val_summary,
        execution_duration_seconds=duration,
        status="COMPLETED" if not current_state.get("errors") else "COMPLETED_WITH_WARNINGS",
        errors=current_state.get("errors", []),
        warnings=current_state.get("warnings", []),
        agent_logs=current_state.get("execution_logs", [])
    )
    
    # Persist to SQLite Database
    try:
        db.save_workflow_run(workflow_result)
    except Exception as e:
        logger.warning(f"Failed to persist workflow run to database: {e}")
        
    # Optional Notification Trigger
    try:
        high_matches = [r for r in filtered_reports if r.score.is_recommended and r.score.overall_score >= 80.0]
        if high_matches:
            top_opp = high_matches[0]
            NotificationService.dispatch(NotificationPayload(
                title=f"OpportunityPilot: High Match Discovered ({top_opp.score.overall_score:.0f}/100)",
                message=f"Discovered '{top_opp.opportunity.title}' from {top_opp.opportunity.organization}. Deadline: {top_opp.opportunity.submission_deadline or 'Open'}.",
                channel=NotificationChannel.IN_APP,
                notification_type=NotificationType.NEW_HIGH_MATCH,
                opportunity_id=top_opp.id
            ))
    except Exception as e:
        logger.warning(f"Notification dispatch error (non-fatal): {e}")
        
    logger.info(f"OpportunityPilot Workflow '{workflow_id}' finished in {duration}s with {len(filtered_reports)} reports.")
    return workflow_result
