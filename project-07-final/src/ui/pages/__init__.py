"""Streamlit UI Pages for OpportunityPilot."""
from src.ui.pages.dashboard import render_dashboard_page
from src.ui.pages.user_profile import render_user_profile_page
from src.ui.pages.discover import render_discover_page
from src.ui.pages.results import render_results_page
from src.ui.pages.details import render_details_page
from src.ui.pages.saved import render_saved_page
from src.ui.pages.history import render_history_page
from src.ui.pages.settings import render_settings_page

__all__ = [
    "render_dashboard_page",
    "render_user_profile_page",
    "render_discover_page",
    "render_results_page",
    "render_details_page",
    "render_saved_page",
    "render_history_page",
    "render_settings_page",
]
