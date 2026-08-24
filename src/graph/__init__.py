"""LangGraph Multi-Agent Orchestration Package for OpportunityPilot."""
from src.graph.state import OpportunityWorkflowState
from src.graph.workflow import opportunity_graph, build_opportunity_graph, run_opportunity_workflow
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

__all__ = [
    "OpportunityWorkflowState",
    "opportunity_graph",
    "build_opportunity_graph",
    "run_opportunity_workflow",
    "decide_quality_gate",
    "node_load_user_profile",
    "node_discover_opportunities",
    "node_deduplicate_candidates",
    "node_research_opportunities",
    "node_ingest_evidence",
    "node_retrieve_relevant_evidence",
    "node_match_profile",
    "node_evaluate_eligibility",
    "node_score_opportunities",
    "node_generate_action_plan",
    "node_validate_results",
    "node_retry_correction",
    "node_finalize_report",
]
