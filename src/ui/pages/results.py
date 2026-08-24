"""Opportunity Results Page: Filterable card gallery of discovered and validated opportunities."""
import streamlit as st
from typing import List

from src.models.workflow import OpportunityReport, WorkflowResult
from src.services.database import db
from src.ui.components import (
    get_eligibility_badge_html,
    get_score_badge_html,
    get_urgency_badge_html,
)


def render_results_page():
    st.markdown("## 🎯 Discovered Opportunity Results")
    
    # Retrieve reports from latest workflow or database
    reports: List[OpportunityReport] = []
    if "latest_workflow_result" in st.session_state:
        latest: WorkflowResult = st.session_state["latest_workflow_result"]
        reports = latest.reports
    else:
        # Fallback to recent runs from database
        recent = db.get_recent_workflow_runs(limit=1)
        if recent:
            reports = recent[0].reports
            
    if not reports:
        st.warning("No discovery results in current session. Please run a discovery workflow from the **Discover** tab!")
        if st.button("🚀 Go to Discover Opportunities"):
            st.session_state["nav_page"] = "Discover"
            st.rerun()
        return
        
    st.markdown(f"Displaying **{len(reports)}** validated opportunities evaluated against your profile.")
    
    # Filter and Sort Controls
    f_col1, f_col2, f_col3 = st.columns([2, 1, 1])
    with f_col1:
        keyword = st.text_input("🔎 Filter by title or organization", value="")
    with f_col2:
        sort_by = st.selectbox("Sort By", options=["Overall Score (High to Low)", "Urgency", "Funding Amount"], index=0)
    with f_col3:
        status_filter = st.selectbox("Eligibility Filter", options=["All Statuses", "ELIGIBLE", "PROBABLY_ELIGIBLE", "UNCERTAIN", "NOT_ELIGIBLE"], index=0)
        
    filtered = reports
    if keyword:
        filtered = [r for r in filtered if keyword.lower() in (r.opportunity.title + " " + r.opportunity.organization).lower()]
    if status_filter != "All Statuses":
        filtered = [r for r in filtered if r.eligibility.overall_status.value == status_filter]
        
    if sort_by == "Overall Score (High to Low)":
        filtered.sort(key=lambda x: x.score.overall_score, reverse=True)
    elif sort_by == "Urgency":
        urgency_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "UNKNOWN": 4}
        filtered.sort(key=lambda x: urgency_rank.get(x.score.urgency.value, 5))
    elif sort_by == "Funding Amount":
        filtered.sort(key=lambda x: x.opportunity.funding_amount_max_usd or 0.0, reverse=True)
        
    st.markdown("---")
    
    # Render Opportunity Cards
    for report in filtered:
        opp = report.opportunity
        score = report.score
        elig = report.eligibility
        is_saved = db.is_opportunity_saved(report.id)
        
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
                <div style="margin: 0.6rem 0;">
                    {get_eligibility_badge_html(elig.overall_status)}
                    {get_urgency_badge_html(score.urgency, score.days_until_deadline)}
                    <span class="badge-chip badge-uncertain">📅 Deadline: {opp.submission_deadline or 'Open / Ongoing'}</span>
                </div>
                <div class="opp-summary">
                    {opp.summary}
                </div>
                <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 0.5rem;">
                    <strong>Next Action:</strong> {report.plan.recommended_next_action}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            card_col1, card_col2, card_col3 = st.columns([1.5, 1.5, 3])
            with card_col1:
                if st.button("🔍 Deep Dive Details", key=f"btn_details_{report.id}", type="primary"):
                    st.session_state["selected_report_id"] = report.id
                    st.session_state["nav_page"] = "Details"
                    st.rerun()
            with card_col2:
                if is_saved:
                    if st.button("★ Saved in Pipeline", key=f"btn_saved_{report.id}", disabled=True):
                        pass
                else:
                    if st.button("☆ Save to Pipeline", key=f"btn_save_{report.id}"):
                        db.save_opportunity_report(report)
                        st.success(f"Saved '{opp.title[:30]}...' to your pipeline!")
                        st.rerun()
            with card_col3:
                st.markdown(f'<a href="{opp.source_url}" target="_blank" style="display: inline-block; padding: 6px 12px; font-size: 0.85rem; color: #38bdf8; text-decoration: none;">🔗 Official Source Portal ↗</a>', unsafe_allow_html=True)
                
            st.markdown("<br>", unsafe_allow_html=True)
