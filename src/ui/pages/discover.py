"""Discover Opportunities Page: Interactive search console and real-time LangGraph execution."""
import streamlit as st
import time
from datetime import datetime

from src.models.profile import UserProfile
from src.models.opportunity import OpportunityCategory
from src.models.workflow import WorkflowParameters, WorkflowResult
from src.graph.workflow import run_opportunity_workflow
from src.ui.pages.user_profile import load_demo_profile_data
from src.services.database import db


def render_discover_page():
    st.markdown("## 🔍 Discover & Research Opportunities")
    st.markdown("Launch the full multi-agent intelligence pipeline to discover, scrape, verify, score, and plan applications.")
    
    if "current_user_profile" not in st.session_state:
        st.session_state["current_user_profile"] = db.get_user_profile() or load_demo_profile_data()
        
    profile: UserProfile = st.session_state["current_user_profile"]
    
    st.info(f"**Active Applicant Profile:** {profile.name} ({profile.organization_type.value}, {profile.country} | Sector: {profile.primary_sector})")
    
    # 1. Parameter Configuration Form
    with st.expander("⚙️ Search & Agent Configuration", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            search_query = st.text_input(
                "Search Keywords & Focus Areas",
                value="deep tech clean energy and AI grants 2026",
                help="Key terms for Scout Agent discovery"
            )
            
            all_categories = [c.value for c in OpportunityCategory if c != OpportunityCategory.OTHER]
            selected_cats = st.multiselect(
                "Opportunity Categories",
                options=all_categories,
                default=["GRANT", "TENDER", "ACCELERATOR"],
                help="Filter desired opportunity types"
            )
            
            geography = st.selectbox(
                "Target Geography Scope",
                options=["Global", "European Union", "United States", "United Kingdom", "Canada"],
                index=0
            )
            
        with col2:
            max_candidates = st.slider("Max Candidates to Investigate", min_value=2, max_value=10, value=5)
            min_score_filter = st.slider("Minimum Composite Score Filter", min_value=0.0, max_value=90.0, value=40.0, step=5.0)
            
            st.markdown("**Execution Mode**")
            use_demo = st.checkbox("🌟 Use Demo Dataset (Fast Offline Guaranteed Flow)", value=False, help="Recommended for instant demonstration with pre-indexed verified documents")
            enable_web = st.checkbox("🌐 Enable Live Web Search & Scraping", value=not use_demo, help="Disables live network calls if unchecked")
            
    st.markdown("---")
    
    # 2. Workflow Trigger Button
    exec_col1, exec_col2 = st.columns([2, 3])
    with exec_col1:
        start_clicked = st.button("🚀 Run Opportunity Intelligence Pipeline", type="primary", use_container_width=True)
        
    # 3. Execution Container
    if start_clicked:
        params = WorkflowParameters(
            search_query=search_query,
            categories=[OpportunityCategory(c) for c in selected_cats] if selected_cats else [OpportunityCategory.GRANT],
            geography=geography,
            max_candidates=max_candidates,
            enable_web_search=enable_web,
            use_demo_dataset=use_demo,
            min_score_threshold=min_score_filter
        )
        
        st.markdown("### 🤖 Agentic Pipeline Execution")
        progress_bar = st.progress(0)
        status_text = st.empty()
        log_box = st.empty()
        
        step_logs = []
        
        def ui_progress_callback(step_name: str, pct: int, message: str):
            progress_bar.progress(pct)
            status_text.markdown(f"**Step [{pct}%]:** `{step_name}` — *{message}*")
            step_logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {step_name}: {message}")
            with log_box.container():
                with st.expander("Live Agent Execution Stream", expanded=True):
                    for l in step_logs[-4:]:
                        st.caption(f"• {l}")
                        
        with st.spinner("LangGraph orchestrating agents..."):
            result: WorkflowResult = run_opportunity_workflow(
                profile=profile,
                params=params,
                progress_callback=ui_progress_callback
            )
            
        progress_bar.progress(100)
        status_text.success(f"✅ Workflow '{result.workflow_id}' completed in {result.execution_duration_seconds}s! Discovered {result.accepted_reports_count} validated opportunities.")
        
        st.session_state["latest_workflow_result"] = result
        
        # Save to SQLite
        db.save_workflow_run(result)
        
        st.markdown("---")
        st.markdown("### 📋 Results Summary")
        r_col1, r_col2, r_col3 = st.columns(3)
        with r_col1:
            st.metric("Candidates Scouted", result.candidate_count)
        with r_col2:
            st.metric("Deeply Researched", result.researched_count)
        with r_col3:
            st.metric("Accepted Reports", result.accepted_reports_count)
            
        if st.button("👉 View Full Opportunity Cards & Details", type="primary"):
            st.session_state["nav_page"] = "Results"
            st.rerun()
