"""Opportunity Details Page: Deep-dive tabs for Overview, Eligibility, Evidence, Scoring, and Action Plan."""
import streamlit as st
import pandas as pd
from typing import Optional, List

from src.models.workflow import OpportunityReport
from src.models.eligibility import Requirement, EligibilityStatus
from src.models.evidence import EvidenceItem, EvidenceStatus
from src.models.action_plan import ActionItem
from src.services.database import db
from src.ui.components import (
    get_eligibility_badge_html,
    get_score_badge_html,
    get_urgency_badge_html,
    render_evidence_item,
    render_task_card,
)


def render_details_page():
    # Retrieve selected report ID
    report_id = st.session_state.get("selected_report_id")
    
    # Locate report in session state or database
    report: Optional[OpportunityReport] = None
    if "latest_workflow_result" in st.session_state:
        for r in st.session_state["latest_workflow_result"].reports:
            if r.id == report_id:
                report = r
                break
                
    if not report:
        saved_list = db.get_saved_opportunities()
        for r in saved_list:
            if r.id == report_id:
                report = r
                break
                
    if not report:
        # Fallback to first available report
        saved_list = db.get_saved_opportunities()
        if saved_list:
            report = saved_list[0]
            report_id = report.id
        elif "latest_workflow_result" in st.session_state and st.session_state["latest_workflow_result"].reports:
            report = st.session_state["latest_workflow_result"].reports[0]
            report_id = report.id
            
    if not report:
        st.warning("No opportunity selected. Please select an opportunity from **Results** or **Saved Opportunities**.")
        if st.button("← Back to Results"):
            st.session_state["nav_page"] = "Results"
            st.rerun()
        return
        
    opp = report.opportunity
    elig = report.eligibility
    score = report.score
    plan = report.plan
    
    # Top navigation & title
    col_back, col_actions = st.columns([4, 2])
    with col_back:
        if st.button("← Back to Results"):
            st.session_state["nav_page"] = "Results"
            st.rerun()
    with col_actions:
        is_saved = db.is_opportunity_saved(report.id)
        if is_saved:
            if st.button("🗑️ Remove from Saved", key="det_rem"):
                db.delete_saved_opportunity(report.id)
                st.success("Removed from saved pipeline.")
                st.rerun()
        else:
            if st.button("★ Save to Pipeline", key="det_save", type="primary"):
                db.save_opportunity_report(report)
                st.success("Saved to pipeline!")
                st.rerun()
                
    st.markdown(f"## {opp.title}")
    st.markdown(f"**Issuing Entity:** {opp.organization} | **Category:** `{opp.category.value}` | **Source Type:** `{opp.source_type.value}`")
    
    # Status badges
    st.markdown(f"""
    <div style="margin: 0.5rem 0 1rem 0;">
        {get_score_badge_html(score.overall_score)}
        {get_eligibility_badge_html(elig.overall_status)}
        {get_urgency_badge_html(score.urgency, score.days_until_deadline)}
        <span class="badge-chip badge-uncertain">📅 Deadline: {opp.submission_deadline or 'Open / Unspecified'}</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 5 Deep-Dive Tabs
    tab_overview, tab_elig, tab_evidence, tab_score, tab_plan = st.tabs([
        "📋 Overview & Call Text",
        "⚖️ Eligibility Matrix",
        "🔎 Evidence Inspector (RAG)",
        "📊 Score Diagnostics",
        "🚀 Action Plan & Roadmap"
    ])
    
    # --- Tab 1: Overview ---
    with tab_overview:
        st.markdown("### 📌 Opportunity Summary")
        st.write(opp.summary)
        
        ov_col1, ov_col2 = st.columns(2)
        with ov_col1:
            st.markdown("#### 💰 Financials & Scope")
            st.markdown(f"- **Funding Details:** {opp.funding_text or 'N/A'}")
            st.markdown(f"- **Min / Max Award:** ${opp.funding_amount_min_usd:,.0f} — ${opp.funding_amount_max_usd:,.0f} USD" if opp.funding_amount_max_usd else "- **Award Bounds:** Specified in guidelines")
            st.markdown(f"- **Eligible Geographies:** {', '.join(opp.geographic_scope) or 'Global / Open'}")
            st.markdown(f"- **Target Applicants:** {', '.join(opp.target_applicants) or 'Not restricted'}")
            st.markdown(f"- **Technology Readiness Level (TRL):** {opp.trl_minimum or 1} to {opp.trl_maximum or 9}")
            st.markdown(f"- **Consortium Mandatory:** {'Yes' if opp.consortium_required else 'No (Single applicant eligible)'}")
            
        with ov_col2:
            st.markdown("#### 🔗 Authoritative Sources & Links")
            st.markdown(f"- **Official URL:** [{opp.source_url}]({opp.source_url})")
            if opp.official_document_urls:
                for doc_url in opp.official_document_urls:
                    st.markdown(f"- 📄 [Official Call Document]({doc_url})")
            st.markdown(f"- **Research Timestamp:** `{opp.research_timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}`")
            
        st.markdown("#### 🎯 Call Objectives")
        for obj in opp.objectives:
            st.markdown(f"- {obj}")
            
        st.markdown("#### 📝 Step-by-Step Application Procedure")
        for step in opp.application_process:
            st.markdown(f"- {step}")
            
    # --- Tab 2: Eligibility Matrix ---
    with tab_elig:
        st.markdown("### ⚖️ Detailed Requirements Verification")
        st.markdown(f"**Summary:** {elig.summary}")
        
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        with m_col1:
            st.metric("Confirmed Criteria", elig.confirmed_requirements_count)
        with m_col2:
            st.metric("Inferred Criteria", elig.inferred_requirements_count)
        with m_col3:
            st.metric("Unknown / Missing", elig.unknown_requirements_count)
        with m_col4:
            st.metric("Failed Mandatory", elig.failed_mandatory_count)
            
        st.markdown("#### Requirements Breakdown")
        req_rows = []
        for r in elig.requirements:
            req_rows.append({
                "Requirement": r.name,
                "Category": r.category.value,
                "Mandatory": "Yes" if r.mandatory else "No",
                "Evidence Status": r.status.value,
                "Satisfied": "✓ Yes" if r.is_satisfied else "✕ No / Unverified",
                "Confidence": f"{int(r.confidence * 100)}%",
                "Notes & Reasoning": r.notes
            })
        st.dataframe(pd.DataFrame(req_rows), use_container_width=True)
        
        if elig.missing_information:
            st.warning("**Crucial Missing Data Points:**\n" + "\n".join([f"- {m}" for m in elig.missing_information]))
            
        if elig.key_risks:
            st.error("**Identified Compliance & Execution Risks:**\n" + "\n".join([f"- {k}" for k in elig.key_risks]))
            
    # --- Tab 3: Evidence Inspector ---
    with tab_evidence:
        st.markdown("### 🔎 Verifiable RAG Evidence Citations")
        st.markdown("These verbatim evidence passages were retrieved directly from indexed official guideline pages and PDFs in Chroma vector database.")
        
        if report.evidence_items:
            for ev in report.evidence_items:
                render_evidence_item(ev)
        else:
            st.info("No direct vector chunks retrieved for this opportunity.")
            
    # --- Tab 4: Score Diagnostics ---
    with tab_score:
        st.markdown("### 📊 Deterministic Score Breakdown")
        st.markdown(f"**Composite Score:** `{score.overall_score:.1f} / 100` | **Recommended:** `{'YES' if score.is_recommended else 'NO'}`")
        st.caption(f"Scoring Formula: `{score.scoring_formula}`")
        
        sc_col1, sc_col2 = st.columns(2)
        with sc_col1:
            st.markdown("#### Dimension Performance Matrix")
            st.slider("Profile Alignment Match (25%)", 0.0, 100.0, float(score.profile_match), disabled=True)
            st.slider("Eligibility Confidence (25%)", 0.0, 100.0, float(score.eligibility_confidence), disabled=True)
            st.slider("Opportunity Strategic Relevance (20%)", 0.0, 100.0, float(score.opportunity_relevance), disabled=True)
            st.slider("Deadline Feasibility (10%)", 0.0, 100.0, float(score.deadline_feasibility), disabled=True)
            st.slider("Potential Value & Award Scale (10%)", 0.0, 100.0, float(score.potential_value), disabled=True)
            
        with sc_col2:
            st.markdown("#### Friction & Penalty Dimensions")
            st.slider("Application Complexity & Effort (-5%)", 0.0, 100.0, float(score.application_effort), disabled=True)
            st.slider("Structural Risk Exposure (-5%)", 0.0, 100.0, float(score.risk_factor), disabled=True)
            
        st.markdown("#### 💡 Explainable Qualitative Rationales")
        for dim, rat in score.rationales.items():
            st.markdown(f"- **{dim.replace('_', ' ').title()}:** {rat}")
            
    # --- Tab 5: Action Plan ---
    with tab_plan:
        st.markdown("### 🚀 Step-by-Step Application Roadmap")
        st.info(f"**Recommended Immediate Next Action:** {plan.recommended_next_action}")
        
        p_col1, p_col2 = st.columns(2)
        with p_col1:
            st.metric("Total Estimated Effort", f"~{plan.total_estimated_hours:.0f} hours")
        with p_col2:
            st.metric("Readiness Score", f"{plan.readiness_score:.1f}%")
            
        if plan.blockers:
            st.error("**Blockers to Resolve Immediately:**\n" + "\n".join([f"- {b}" for b in plan.blockers]))
            
        st.markdown("#### 📄 Mandatory Document Checklist")
        for doc in plan.required_documents:
            st.markdown(f"- [ ] {doc}")
            
        st.markdown("#### 📅 Milestone Execution Tasks")
        for task in sorted(plan.tasks, key=lambda t: t.suggested_order):
            render_task_card(task)
