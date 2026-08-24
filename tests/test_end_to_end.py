"""End-to-End Integration Tests for Complete LangGraph Workflow Execution."""
import pytest

from src.models.profile import UserProfile
from src.models.workflow import WorkflowParameters, WorkflowResult
from src.graph.workflow import run_opportunity_workflow
from src.services.database import db


def test_complete_demo_workflow_run(sample_user_profile, sample_workflow_parameters):
    """Test full end-to-end execution of the OpportunityPilot LangGraph pipeline."""
    sample_workflow_parameters.use_demo_dataset = True
    sample_workflow_parameters.max_candidates = 3
    
    result: WorkflowResult = run_opportunity_workflow(
        profile=sample_user_profile,
        params=sample_workflow_parameters
    )
    
    # Verify overall workflow execution
    assert result.workflow_id.startswith("wf_")
    assert result.status in ("COMPLETED", "COMPLETED_WITH_WARNINGS")
    assert result.candidate_count > 0
    assert result.researched_count > 0
    assert len(result.reports) > 0
    assert result.execution_duration_seconds > 0.0
    
    # Verify report contents
    first_report = result.reports[0]
    assert first_report.opportunity.title != ""
    assert first_report.opportunity.source_url.startswith("http")
    assert 0.0 <= first_report.score.overall_score <= 100.0
    assert len(first_report.eligibility.requirements) > 0
    assert len(first_report.plan.tasks) > 0
    assert first_report.plan.recommended_next_action != ""
    
    # Verify database persistence
    saved_runs = db.get_recent_workflow_runs(limit=5)
    run_ids = [r.workflow_id for r in saved_runs]
    assert result.workflow_id in run_ids
