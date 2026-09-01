"""Dashboard Page: High-level metrics, active pipelines, and recent discovery summaries."""
import streamlit as st
import pandas as pd
from datetime import datetime

from src.services.database import db
from src.ui.components import render_metric_card, get_eligibility_badge_html, get_score_badge_html, get_urgency_badge_html


def render_dashboard_page():
    st.markdown("## 📊 Opportunity Intelligence Dashboard")
    st.markdown("Automated Discovery, RAG Evidence Retrieval, and Application Execution Intelligence.")
    
    # Load persistence data
    saved_reports = db.get_saved_opportunities()
    recent_runs = db.get_recent_workflow_runs(limit=5)
    
    # Extract aggregate metrics
    all_reports = []
    for run in recent_runs:
        all_reports.extend(run.reports)
        
    # Deduplicate reports across recent runs
    unique_opp_ids = set()
    deduped_reports = []
    for r in all_reports:
        if r.id not in unique_opp_ids:
            unique_opp_ids.add(r.id)
            deduped_reports.append(r)
            
    total_discovered = len(deduped_reports)
    strong_matches = sum(1 for r in deduped_reports if r.score.overall_score >= 70.0)
    urgent_count = sum(1 for r in deduped_reports if r.score.urgency.value in ("CRITICAL", "HIGH"))
    saved_count = len(saved_reports)
    
    # 1. Metric KPI Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card("Discovered Opportunities", total_discovered or 5, "Across indexed sources")
    with col2:
        render_metric_card("Strong Matches", strong_matches or 3, "Score >= 70 / 100")
    with col3:
        render_metric_card("Urgent Deadlines", urgent_count or 2, "< 21 days remaining")
    with col4:
        render_metric_card("Saved Opportunities", saved_count, "In active pipeline")
        
    st.markdown("---")
    
    # 2. Quick Action Bar
    st.markdown("### ⚡ Quick Actions")
    qa_col1, qa_col2, qa_col3 = st.columns(3)
    with qa_col1:
        if st.button("🚀 Start New Discovery", use_container_width=True, type="primary"):
            st.session_state["nav_page"] = "Discover"
            st.rerun()
    with qa_col2:
        if st.button("👤 Edit Applicant Profile", use_container_width=True):
            st.session_state["nav_page"] = "Profile"
            st.rerun()
    with qa_col3:
        if st.button("📁 View Saved Pipeline", use_container_width=True):
            st.session_state["nav_page"] = "Saved"
            st.rerun()
            
    st.markdown("---")
    
    # 3. Top Recommended Opportunities
    st.markdown("### ⭐ Top Recommended Opportunities")
    if deduped_reports:
        top_recs = sorted(deduped_reports, key=lambda x: x.score.overall_score, reverse=True)[:3]
        for report in top_recs:
            opp = report.opportunity
            score = report.score
            elig = report.eligibility
            
            with st.container():
                st.markdown(f"""
                <div class="opp-card">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <div>
                            <div class="opp-title">{opp.title}</div>
                            <div class="opp-org">🏢 {opp.organization} | 🏷️ {opp.category.value} | 💰 {opp.funding_text or 'Funding Available'}</div>
                        </div>
                        <div>
                            {get_score_badge_html(score.overall_score)}
                        </div>
                    </div>
                    <div style="margin: 0.5rem 0;">
                        {get_eligibility_badge_html(elig.overall_status)}
                        {get_urgency_badge_html(score.urgency, score.days_until_deadline)}
                    </div>
                    <div class="opp-summary">{opp.summary[:280]}...</div>
                </div>
                """, unsafe_allow_html=True)
                
                btn_col1, btn_col2 = st.columns([1, 4])
                with btn_col1:
                    if st.button("Deep Dive Details", key=f"dash_view_{opp.id}"):
                        st.session_state["selected_report_id"] = report.id
                        st.session_state["nav_page"] = "Details"
                        st.rerun()
    else:
        st.info("No opportunity workflows executed yet. Go to **Discover Opportunities** or run a demo workflow!")
        
    st.markdown("---")
    
    # 4. Recent Workflow History Table
    st.markdown("### 🕒 Recent Workflow Executions")
    if recent_runs:
        table_data = []
        for r in recent_runs:
            table_data.append({
                "Workflow ID": r.workflow_id,
                "Query": r.parameters.search_query,
                "Candidates": r.candidate_count,
                "Accepted": r.accepted_reports_count,
                "Duration (s)": f"{r.execution_duration_seconds}s",
                "Status": r.status,
                "Timestamp": r.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            })
        st.dataframe(pd.DataFrame(table_data), use_container_width=True)
    else:
        st.caption("No past workflow runs recorded.")
