"""Settings Page: Environment, API keys, Vector DB maintenance, and Notification testing."""
import streamlit as st

from config.settings import settings
from src.services.vector_store import vector_store
from src.services.notification_service import NotificationService
from src.models.notification import NotificationPayload, NotificationChannel, NotificationType


def render_settings_page():
    st.markdown("## ⚙️ System Settings & Environment Configuration")
    st.markdown("Inspect active LLM models, vector store statistics, security credentials, and integration statuses.")
    
    # 1. LLM & Secret Status (Masked)
    st.markdown("### 🤖 LLM & Provider Configuration")
    llm_col1, llm_col2 = st.columns(2)
    with llm_col1:
        st.markdown(f"- **Primary LLM Provider:** Google Gemini")
        st.markdown(f"- **Active Model ID:** `{settings.gemini_model}`")
        st.markdown(f"- **Gemini API Key:** `{settings.masked_gemini_key()}`")
        st.markdown(f"- **Offline Deterministic Fallback:** `{'Enabled (Active)' if not settings.has_gemini else 'Standby'}`")
    with llm_col2:
        st.markdown(f"- **LangSmith Tracing:** `{'Enabled' if settings.langsmith_tracing else 'Disabled'}`")
        st.markdown(f"- **LangSmith Project:** `{settings.langsmith_project}`")
        st.markdown(f"- **Playwright Browser Scraping:** `{'Enabled' if settings.enable_playwright else 'Disabled'}`")
        st.markdown(f"- **Environment:** `{settings.environment}`")
        
    st.markdown("---")
    
    # 2. Vector Database Maintenance (ChromaDB)
    st.markdown("### 📚 ChromaDB Vector Database Metrics")
    vstats = vector_store.get_stats()
    vc_col1, vc_col2, vc_col3 = st.columns(3)
    with vc_col1:
        st.metric("Total Indexed Chunks", vstats.get("total_chunks_indexed", 0))
    with vc_col2:
        st.metric("Collection Name", vstats.get("collection_name", "N/A"))
    with vc_col3:
        st.metric("Vector DB Status", "🟢 Active" if vstats.get("is_active") else "🔴 Error")
        
    st.caption(f"Persist Directory: `{vstats.get('persist_directory', 'N/A')}`")
    
    if st.button("🗑️ Reset / Clear Vector Collection"):
        vector_store.reset_collection()
        st.success("Chroma vector collection successfully cleared.")
        st.rerun()
        
    st.markdown("---")
    
    # 3. Notification Integrations (SendGrid & Pushover)
    st.markdown("### 🔔 Optional Notification Integrations")
    notif_col1, notif_col2 = st.columns(2)
    with notif_col1:
        st.markdown(f"**Email (SendGrid):** `{'🟢 Configured' if settings.has_sendgrid else '⚪ Not Configured'}`")
        st.markdown(f"From Address: `{settings.sendgrid_from_email}`")
    with notif_col2:
        st.markdown(f"**Push (Pushover):** `{'🟢 Configured' if settings.has_pushover else '⚪ Not Configured'}`")
        st.markdown(f"User Key: `{'Set' if settings.pushover_user else 'Not set'}`")
        
    st.markdown("#### Test Notification Transmission")
    test_msg = st.text_input("Test Alert Message", value="OpportunityPilot test alert: System is fully operational.")
    if st.button("📨 Dispatch Test Notification"):
        payload = NotificationPayload(
            title="OpportunityPilot Notification Test",
            message=test_msg,
            channel=NotificationChannel.IN_APP,
            notification_type=NotificationType.SYSTEM_ALERT
        )
        res = NotificationService.dispatch(payload)
        st.write("Dispatch Results:", res)
        st.success("Test notification executed safely and logged to SQLite!")
