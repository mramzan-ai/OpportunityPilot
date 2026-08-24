"""LangGraph Edge and Conditional Routing Functions for OpportunityPilot."""
import logging
from typing import Literal

from src.graph.state import OpportunityWorkflowState

logger = logging.getLogger(__name__)

MAX_RETRIES = 3


def decide_quality_gate(state: OpportunityWorkflowState) -> Literal["finalize_report", "retry_correction"]:
    """Conditional Edge: Determine whether intelligence artifacts pass quality gates or need retry."""
    validation_map = state.get("validation_results", {})
    retry_count = state.get("retry_count", 0)
    errors = state.get("errors", [])
    
    # Check if any validation result failed
    all_valid = True
    for v in validation_map.values():
        if not v.is_valid:
            all_valid = False
            break
            
    if all_valid and not errors:
        logger.info("[Edge: quality_gate] All quality gates PASSED -> routing to finalize_report.")
        return "finalize_report"
        
    if retry_count < MAX_RETRIES:
        logger.warning(f"[Edge: quality_gate] Quality gate FAILED with {len(errors)} errors. Retry {retry_count + 1}/{MAX_RETRIES} -> routing to retry_correction.")
        return "retry_correction"
    else:
        logger.warning(f"[Edge: quality_gate] Max retries ({MAX_RETRIES}) reached. Bypassing with warnings -> routing to finalize_report.")
        return "finalize_report"
