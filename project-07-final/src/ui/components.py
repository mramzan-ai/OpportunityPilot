"""Reusable UI Presentation Components for Streamlit."""
import streamlit as st
from typing import List, Dict, Any, Optional

from src.models.opportunity import ResearchedOpportunity, OpportunityCategory
from src.models.eligibility import EligibilityAssessment, EligibilityStatus, Requirement
from src.models.evidence import EvidenceItem, EvidenceStatus
from src.models.evaluation import OpportunityScore, UrgencyRating
from src.models.action_plan import ApplicationPlan, ActionItem
from src.models.workflow import OpportunityReport


def render_metric_card(title: str, value: Any, subtitle: str = ""):
    """Render sleek metric card."""
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">{title}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-subtitle">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def get_eligibility_badge_html(status: EligibilityStatus) -> str:
    """Return HTML badge for eligibility status."""
    class_map = {
        EligibilityStatus.ELIGIBLE: ("badge-eligible", "✓ ELIGIBLE"),
        EligibilityStatus.PROBABLY_ELIGIBLE: ("badge-probably", "≈ PROBABLY ELIGIBLE"),
        EligibilityStatus.UNCERTAIN: ("badge-uncertain", "? UNCERTAIN"),
        EligibilityStatus.NOT_ELIGIBLE: ("badge-not-eligible", "✕ NOT ELIGIBLE"),
    }
    css_cls, label = class_map.get(status, ("badge-uncertain", status.value))
    return f'<span class="badge-chip {css_cls}">{label}</span>'


def get_urgency_badge_html(urgency: UrgencyRating, days_left: Optional[int] = None) -> str:
    """Return HTML badge for deadline urgency."""
    days_text = f" ({days_left}d left)" if days_left is not None and days_left >= 0 else ""
    if days_left is not None and days_left < 0:
        days_text = " (Closed)"
        
    class_map = {
        UrgencyRating.CRITICAL: ("badge-urgency-critical", f"🔥 CRITICAL{days_text}"),
        UrgencyRating.HIGH: ("badge-urgency-high", f"⚡ HIGH{days_text}"),
        UrgencyRating.MEDIUM: ("badge-urgency-medium", f"⏳ MEDIUM{days_text}"),
        UrgencyRating.LOW: ("badge-eligible", f"📅 LOW URGENCY{days_text}"),
        UrgencyRating.UNKNOWN: ("badge-uncertain", "📅 DEADLINE OPEN"),
    }
    css_cls, label = class_map.get(urgency, ("badge-uncertain", urgency.value))
    return f'<span class="badge-chip {css_cls}">{label}</span>'


def get_score_badge_html(score: float) -> str:
    """Return colored score pill."""
    if score >= 75:
        css_cls = "badge-score-high"
    elif score >= 50:
        css_cls = "badge-score-medium"
    else:
        css_cls = "badge-score-low"
    return f'<span class="badge-chip {css_cls}">Score: {score:.1f}/100</span>'


def render_evidence_item(evidence: EvidenceItem):
    """Render citation quote with metadata."""
    st.markdown(f"""
    <div class="evidence-box">
        "{evidence.snippet}"
        <div class="evidence-meta">
            <strong>Source:</strong> <a href="{evidence.source_url}" target="_blank" style="color: #38bdf8;">{evidence.source_url}</a> | 
            <strong>Section:</strong> {evidence.page_or_section or 'N/A'} | 
            <strong>Confidence:</strong> {int(evidence.confidence * 100)}%
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_task_card(task: ActionItem):
    """Render milestone task card."""
    priority_color = "#ef4444" if task.priority.value == "CRITICAL" else ("#f59e0b" if task.priority.value == "HIGH" else "#3b82f6")
    st.markdown(f"""
    <div class="task-item">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <span class="task-title">#{task.suggested_order} {task.title}</span>
            <span style="color: {priority_color}; font-size: 0.75rem; font-weight: 700; border: 1px solid {priority_color}; padding: 2px 6px; border-radius: 4px;">{task.priority.value}</span>
        </div>
        <div style="font-size: 0.85rem; color: #cbd5e1; margin-top: 0.35rem;">{task.description}</div>
        <div class="task-meta" style="margin-top: 0.5rem;">
            <strong>Target:</strong> {task.relative_timing} | 
            <strong>Effort:</strong> ~{task.estimated_hours}h | 
            <strong>Deliverable:</strong> {task.deliverable}
        </div>
    </div>
    """, unsafe_allow_html=True)
