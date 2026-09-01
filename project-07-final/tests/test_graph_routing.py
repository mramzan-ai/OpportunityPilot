"""Unit Tests for LangGraph Conditional Edge Routing and Quality Gate Decisions."""
import pytest

from src.graph.state import OpportunityWorkflowState
from src.graph.edges import decide_quality_gate, MAX_RETRIES
from src.models.workflow import ValidationResult, ValidationStatus


def test_quality_gate_passes_when_valid():
    """Verify that clean validation results route directly to finalize_report."""
    state = {
        "validation_results": {
            "opp_1": ValidationResult(is_valid=True, status=ValidationStatus.PASS, errors=[]),
            "opp_2": ValidationResult(is_valid=True, status=ValidationStatus.PASS, errors=[])
        },
        "retry_count": 0,
        "errors": []
    }
    
    route = decide_quality_gate(state)
    assert route == "finalize_report"


def test_quality_gate_retries_when_errors_present():
    """Verify that validation failures route to retry_correction if retries < MAX_RETRIES."""
    state = {
        "validation_results": {
            "opp_1": ValidationResult(is_valid=False, status=ValidationStatus.RETRY_NEEDED, errors=["Invalid URL"])
        },
        "retry_count": 1,
        "errors": ["Validation error on opp_1"]
    }
    
    route = decide_quality_gate(state)
    assert route == "retry_correction"


def test_quality_gate_bypasses_after_max_retries():
    """Verify that reaching MAX_RETRIES breaks the loop and routes to finalize_report."""
    state = {
        "validation_results": {
            "opp_1": ValidationResult(is_valid=False, status=ValidationStatus.RETRY_NEEDED, errors=["Persistent error"])
        },
        "retry_count": MAX_RETRIES,
        "errors": ["Persistent error"]
    }
    
    route = decide_quality_gate(state)
    assert route == "finalize_report"
