"""SaaS UI Design System, CSS Theme Tokens, and Styling for Streamlit."""
import streamlit as st

CUSTOM_CSS = """
<style>
/* Modern Font and Base Theme */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Main Container Padding */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

/* Metric Cards */
.metric-card {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 1.25rem;
    color: #f8fafc;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.metric-card:hover {
    transform: translateY(-2px);
    border-color: #3b82f6;
}
.metric-title {
    font-size: 0.85rem;
    font-weight: 500;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.metric-value {
    font-size: 2rem;
    font-weight: 700;
    margin-top: 0.35rem;
    color: #38bdf8;
}
.metric-subtitle {
    font-size: 0.78rem;
    color: #64748b;
    margin-top: 0.2rem;
}

/* Opportunity Card */
.opp-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.25rem;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}
.opp-card:hover {
    border-color: #60a5fa;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
}
.opp-title {
    font-size: 1.2rem;
    font-weight: 600;
    color: #f1f5f9;
    margin-bottom: 0.25rem;
}
.opp-org {
    font-size: 0.9rem;
    font-weight: 500;
    color: #38bdf8;
    margin-bottom: 0.75rem;
}
.opp-summary {
    font-size: 0.92rem;
    color: #cbd5e1;
    line-height: 1.5;
    margin-bottom: 1rem;
}

/* Badges and Chips */
.badge-chip {
    display: inline-block;
    padding: 0.25rem 0.65rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-right: 0.5rem;
    margin-bottom: 0.5rem;
}
.badge-eligible {
    background-color: rgba(16, 185, 129, 0.2);
    color: #34d399;
    border: 1px solid #059669;
}
.badge-probably {
    background-color: rgba(59, 130, 246, 0.2);
    color: #60a5fa;
    border: 1px solid #2563eb;
}
.badge-uncertain {
    background-color: rgba(245, 158, 11, 0.2);
    color: #fbbf24;
    border: 1px solid #d97706;
}
.badge-not-eligible {
    background-color: rgba(239, 68, 68, 0.2);
    color: #f87171;
    border: 1px solid #dc2626;
}
.badge-score-high {
    background: linear-gradient(135deg, #059669 0%, #10b981 100%);
    color: #ffffff;
}
.badge-score-medium {
    background: linear-gradient(135deg, #d97706 0%, #f59e0b 100%);
    color: #ffffff;
}
.badge-score-low {
    background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%);
    color: #ffffff;
}
.badge-urgency-critical {
    background-color: #7f1d1d;
    color: #fca5a5;
    border: 1px solid #ef4444;
}
.badge-urgency-high {
    background-color: #78350f;
    color: #fde68a;
    border: 1px solid #f59e0b;
}
.badge-urgency-medium {
    background-color: #1e3a8a;
    color: #bfdbfe;
    border: 1px solid #3b82f6;
}

/* Evidence Snippet Callout */
.evidence-box {
    background: #0f172a;
    border-left: 4px solid #38bdf8;
    border-radius: 0 8px 8px 0;
    padding: 0.85rem 1.1rem;
    margin: 0.75rem 0;
    font-size: 0.88rem;
    color: #e2e8f0;
}
.evidence-meta {
    font-size: 0.75rem;
    color: #94a3b8;
    margin-top: 0.35rem;
}

/* Task Item */
.task-item {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 0.85rem;
    margin-bottom: 0.6rem;
}
.task-title {
    font-weight: 600;
    color: #f8fafc;
    font-size: 0.95rem;
}
.task-meta {
    font-size: 0.8rem;
    color: #94a3b8;
}

/* Navigation sidebar styling */
[data-testid="stSidebar"] {
    background-color: #0f172a;
    border-right: 1px solid #1e293b;
}
</style>
"""


def apply_theme():
    """Inject custom CSS into Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
