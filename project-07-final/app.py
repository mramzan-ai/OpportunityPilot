"""OpportunityPilot — Agentic Tender, Grant & Opportunity Intelligence System.

Main Streamlit Application Entrypoint.
"""
import streamlit as st

# Set page configuration as first Streamlit command
st.set_page_config(
    page_title="OpportunityPilot — Agentic Opportunity Intelligence",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

from config.settings import settings
from src.ui.theme import apply_theme
from src.services.database import db
from src.ui.pages import (
    render_dashboard_page,
    render_user_profile_page,
    render_discover_page,
    render_results_page,
    render_details_page,
    render_saved_page,
    render_history_page,
    render_settings_page,
)

# Apply custom SaaS CSS theme
apply_theme()

# Initialize session state for navigation
if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "Dashboard"

# --- Sidebar Navigation ---
with st.sidebar:
    st.markdown("# 🧭 OpportunityPilot")
    st.caption("Agentic Tender, Grant & Intelligence System")
    st.markdown("---")
    
    pages = {
        "Dashboard": ("📊", "Dashboard"),
        "Profile": ("👤", "User Profile"),
        "Discover": ("🔍", "Discover Opportunities"),
        "Results": ("🎯", "Opportunity Results"),
        "Details": ("🔎", "Opportunity Details"),
        "Saved": ("📁", "Saved Pipeline"),
        "History": ("🕒", "Workflow History"),
        "Settings": ("⚙️", "Settings"),
    }
    
    current_key = st.session_state["nav_page"]
    selected_page = None
    
    for key, (icon, label) in pages.items():
        is_active = (current_key == key)
        btn_type = "primary" if is_active else "secondary"
        if st.button(f"{icon} {label}", key=f"nav_{key}", use_container_width=True, type=btn_type):
            st.session_state["nav_page"] = key
            st.rerun()
            
    st.markdown("---")
    
    # System Status Indicators in Sidebar
    st.markdown("### 🔌 System Status")
    if settings.has_gemini:
        st.markdown(f"**LLM:** 🟢 `Gemini ({settings.gemini_model})`")
    else:
        st.markdown("**LLM:** 🟡 `Offline / Demo Mode`")
        
    st.markdown(f"**Vector DB:** 🟢 `ChromaDB Active`")
    st.markdown(f"**LangSmith:** `{'🟢 Active' if settings.langsmith_tracing else '⚪ Disabled'}`")
    
    st.markdown("---")
    st.caption("OpportunityPilot v1.0.0 — Academic Agentic AI Architecture")

# --- Page Router ---
active_page = st.session_state["nav_page"]

if active_page == "Dashboard":
    render_dashboard_page()
elif active_page == "Profile":
    render_user_profile_page()
elif active_page == "Discover":
    render_discover_page()
elif active_page == "Results":
    render_results_page()
elif active_page == "Details":
    render_details_page()
elif active_page == "Saved":
    render_saved_page()
elif active_page == "History":
    render_history_page()
elif active_page == "Settings":
    render_settings_page()
else:
    render_dashboard_page()
