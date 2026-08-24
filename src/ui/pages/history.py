"""Workflow History Page: Audit trail and log inspection of past pipeline executions."""
import streamlit as st
import pandas as pd
from typing import List

from src.models.workflow import WorkflowResult
from src.services.database import db


def render_history_page():
    st.markdown("## 🕒 Workflow Execution History & Audit Logs")
    st.markdown("Inspect past LangGraph multi-agent runs, execution duration, and intermediate agent logs.")
    
    runs: List[WorkflowResult] = db.get_recent_workflow_runs(limit=30)
    
    if not runs:
        st.info("No workflow runs recorded in local database yet. Run a discovery workflow to generate audit records!")
        return
        
    st.markdown(f"Total Workflow Executions: **{len(runs)}**")
    
    # Render table of executions
    summary_data = []
    for r in runs:
        summary_data.append({
            "Workflow ID": r.workflow_id,
            "Search Query": r.parameters.search_query,
            "Mode": "Demo Dataset" if r.parameters.use_demo_dataset else "Live Web",
            "Candidates": r.candidate_count,
            "Researched": r.researched_count,
            "Accepted Reports": r.accepted_reports_count,
            "Duration": f"{r.execution_duration_seconds}s",
            "Status": r.status,
            "Timestamp": r.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        })
    st.dataframe(pd.DataFrame(summary_data), use_container_width=True)
    
    st.markdown("---")
    
    # Detailed Inspector
    st.markdown("### 🔎 Inspect Individual Run Execution")
    run_ids = [r.workflow_id for r in runs]
    selected_id = st.selectbox("Select Workflow Run ID", options=run_ids)
    
    selected_run = next((r for r in runs if r.workflow_id == selected_id), None)
    if selected_run:
        h_col1, h_col2, h_col3 = st.columns(3)
        with h_col1:
            st.metric("Total Execution Duration", f"{selected_run.execution_duration_seconds}s")
        with h_col2:
            st.metric("Total Candidates Evaluated", selected_run.candidate_count)
        with h_col3:
            st.metric("Accepted Reports", selected_run.accepted_reports_count)
            
        with st.expander("🤖 Agent Step Execution Logs", expanded=True):
            if selected_run.agent_logs:
                for log in selected_run.agent_logs:
                    st.markdown(f"- **`{log.get('step', 'unknown')}`** (`{log.get('timestamp', '')[:19]}`): {log.get('message', '')}")
            else:
                st.caption("No fine-grained step logs available for this run.")
                
        with st.expander("⚖️ Quality Gate Validation Result", expanded=False):
            st.json(selected_run.validation_result.model_dump(mode="json"))
            
        if st.button(f"Load Opportunities from Run {selected_run.workflow_id}", type="primary"):
            st.session_state["latest_workflow_result"] = selected_run
            st.session_state["nav_page"] = "Results"
            st.success("Loaded opportunities into current workspace!")
            st.rerun()
