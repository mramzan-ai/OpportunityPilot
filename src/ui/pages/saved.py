"""Saved Opportunities Page: Manage pipeline, export data, and inspect bookmarks."""
import streamlit as st
import pandas as pd
import json

from src.models.workflow import OpportunityReport
from src.services.database import db
from src.ui.components import (
    get_eligibility_badge_html,
    get_score_badge_html,
    get_urgency_badge_html,
)


def render_saved_page():
    st.markdown("## 📁 Saved Opportunities Pipeline")
    st.markdown("Track, manage, and export opportunities you have bookmarked for application.")
    
    saved_reports = db.get_saved_opportunities()
    
    if not saved_reports:
        st.info("Your saved pipeline is empty. Discover opportunities and click 'Save to Pipeline' to bookmark them!")
        if st.button("🚀 Discover Opportunities"):
            st.session_state["nav_page"] = "Discover"
            st.rerun()
        return
        
    st.markdown(f"You have **{len(saved_reports)}** saved opportunities.")
    
    # Export Options
    exp_col1, exp_col2 = st.columns([1, 1])
    with exp_col1:
        # Prepare CSV export
        csv_rows = []
        for r in saved_reports:
            csv_rows.append({
                "ID": r.id,
                "Title": r.opportunity.title,
                "Organization": r.opportunity.organization,
                "Category": r.opportunity.category.value,
                "Deadline": r.opportunity.submission_deadline or "Open",
                "Overall Score": r.score.overall_score,
                "Eligibility": r.eligibility.overall_status.value,
                "Urgency": r.score.urgency.value,
                "Funding": r.opportunity.funding_text or "N/A",
                "Source URL": r.opportunity.source_url
            })
        df_export = pd.DataFrame(csv_rows)
        st.download_button(
            label="📥 Export Pipeline to CSV",
            data=df_export.to_csv(index=False),
            file_name="opportunity_pilot_pipeline.csv",
            mime="text/csv",
            use_container_width=True
        )
    with exp_col2:
        json_export = json.dumps([r.model_dump(mode="json") for r in saved_reports], indent=2)
        st.download_button(
            label="📥 Export Pipeline to JSON",
            data=json_export,
            file_name="opportunity_pilot_pipeline.json",
            mime="application/json",
            use_container_width=True
        )
        
    st.markdown("---")
    
    # Render Saved List
    for report in saved_reports:
        opp = report.opportunity
        score = report.score
        elig = report.eligibility
        
        with st.container():
            st.markdown(f"""
            <div class="opp-card">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <div>
                        <div class="opp-title">{opp.title}</div>
                        <div class="opp-org">🏢 {opp.organization} | 🏷️ {opp.category.value} | 💰 {opp.funding_text or 'N/A'}</div>
                    </div>
                    <div>
                        {get_score_badge_html(score.overall_score)}
                    </div>
                </div>
                <div style="margin: 0.5rem 0;">
                    {get_eligibility_badge_html(elig.overall_status)}
                    {get_urgency_badge_html(score.urgency, score.days_until_deadline)}
                    <span class="badge-chip badge-uncertain">📅 Deadline: {opp.submission_deadline or 'Open'}</span>
                </div>
                <div class="opp-summary">{opp.summary}</div>
            </div>
            """, unsafe_allow_html=True)
            
            c_btn1, c_btn2, c_btn3 = st.columns([1.5, 1.5, 3])
            with c_btn1:
                if st.button("🔍 View Details", key=f"saved_view_{report.id}", type="primary"):
                    st.session_state["selected_report_id"] = report.id
                    st.session_state["nav_page"] = "Details"
                    st.rerun()
            with c_btn2:
                if st.button("🗑️ Remove", key=f"saved_del_{report.id}"):
                    db.delete_saved_opportunity(report.id)
                    st.success(f"Removed '{opp.title[:30]}...' from saved pipeline.")
                    st.rerun()
            with c_btn3:
                st.markdown(f'<a href="{opp.source_url}" target="_blank" style="padding: 6px 12px; font-size: 0.85rem; color: #38bdf8; text-decoration: none;">🔗 Official Portal ↗</a>', unsafe_allow_html=True)
                
            st.markdown("<br>", unsafe_allow_html=True)
