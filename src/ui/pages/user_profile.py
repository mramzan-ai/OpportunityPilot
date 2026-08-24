"""User Profile Page: Create, edit, inspect, and export applicant profile."""
import json
from pathlib import Path
import streamlit as st

from src.models.profile import UserProfile, OrganizationType, CompanyStage
from src.services.database import db


def load_demo_profile_data() -> UserProfile:
    """Load default sample startup profile from disk."""
    path = Path(__file__).parent.parent.parent.parent / "data" / "sample" / "demo_profile.json"
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return UserProfile.model_validate_json(f.read())
    return UserProfile(
        id="demo_startup",
        name="Aether AI Technologies Corp",
        organization_type=OrganizationType.STARTUP,
        stage=CompanyStage.EARLY_STAGE,
        country="Germany",
        region="EU",
        founding_year=2023,
        team_size=12,
        annual_revenue_usd=320000.0,
        total_funding_raised_usd=1200000.0,
        tech_readiness_level=6,
        primary_sector="Artificial Intelligence & CleanTech",
        sub_sectors=["Grid Optimization", "Autonomous Energy Management"],
        core_capabilities=["Edge AI Models", "Real-time Telemetry"],
        certifications=["ISO 9001", "ISO 27001", "SOC 2"],
        target_geographies=["European Union", "United States"],
        has_eu_entity=True,
        has_us_entity=True,
        has_prior_grant_experience=True
    )


def render_user_profile_page():
    st.markdown("## 👤 Applicant Profile Manager")
    st.markdown("Configure your organization or personal profile to drive accurate eligibility matching and scoring.")
    
    # Load current profile from DB or session state
    if "current_user_profile" not in st.session_state:
        saved = db.get_user_profile()
        st.session_state["current_user_profile"] = saved or load_demo_profile_data()
        
    profile: UserProfile = st.session_state["current_user_profile"]
    
    # Action buttons
    top_col1, top_col2, top_col3 = st.columns([2, 1, 1])
    with top_col2:
        if st.button("🔄 Reset to Demo Profile", use_container_width=True):
            st.session_state["current_user_profile"] = load_demo_profile_data()
            db.save_user_profile(st.session_state["current_user_profile"])
            st.success("Loaded pre-configured Demo Profile (Aether AI Tech)!")
            st.rerun()
            
    with top_col3:
        st.download_button(
            label="💾 Export Profile JSON",
            data=profile.model_dump_json(indent=2),
            file_name=f"{profile.id}_profile.json",
            mime="application/json",
            use_container_width=True
        )
        
    st.markdown("---")
    
    # Form layout
    with st.form("profile_edit_form"):
        st.markdown("### 🏢 1. Organizational Identity & Stage")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Organization / Applicant Name", value=profile.name)
            org_types = [t.value for t in OrganizationType]
            org_type_val = st.selectbox("Organization Type", options=org_types, index=org_types.index(profile.organization_type.value))
            founding_year = st.number_input("Founding Year", min_value=1900, max_value=2030, value=profile.founding_year or 2023)
            website_url = st.text_input("Website URL", value=profile.website_url or "")
            
        with col2:
            stages = [s.value for s in CompanyStage]
            stage_val = st.selectbox("Development Stage", options=stages, index=stages.index(profile.stage.value))
            country = st.text_input("Country of Incorporation", value=profile.country)
            region = st.text_input("Region / State", value=profile.region or "")
            team_size = st.number_input("Full-time Team Size", min_value=1, max_value=50000, value=profile.team_size)
            
        st.markdown("### 🔬 2. Technology & Core Capabilities")
        col3, col4 = st.columns(2)
        with col3:
            primary_sector = st.text_input("Primary Sector / Focus Domain", value=profile.primary_sector)
            sub_sectors_str = st.text_area("Sub-sectors (comma-separated)", value=", ".join(profile.sub_sectors))
            trl = st.slider("Technology Readiness Level (TRL 1-9)", min_value=1, max_value=9, value=profile.tech_readiness_level)
            
        with col4:
            capabilities_str = st.text_area("Core Technical Capabilities (comma-separated)", value=", ".join(profile.core_capabilities))
            certifications_str = st.text_area("Active Certifications (comma-separated)", value=", ".join(profile.certifications))
            target_geos_str = st.text_input("Target Geographies (comma-separated)", value=", ".join(profile.target_geographies))
            
        st.markdown("### 💰 3. Financials & Compliance Status")
        col5, col6 = st.columns(2)
        with col5:
            revenue = st.number_input("Annual Revenue (USD)", min_value=0.0, value=float(profile.annual_revenue_usd or 0.0), step=10000.0)
            funding = st.number_input("Total Prior Capital / Grants Raised (USD)", min_value=0.0, value=float(profile.total_funding_raised_usd or 0.0), step=50000.0)
            min_funding = st.number_input("Minimum Desired Award Amount (USD)", min_value=0.0, value=float(profile.min_funding_amount_usd or 0.0), step=25000.0)
            
        with col6:
            st.markdown("**Compliance Flags**")
            has_eu = st.checkbox("Registered Legal Entity in EU / EEA", value=profile.has_eu_entity)
            has_us = st.checkbox("Registered Legal Entity in USA", value=profile.has_us_entity)
            is_women = st.checkbox("Women-owned / Led Enterprise", value=profile.is_women_owned)
            is_minority = st.checkbox("Minority-owned Enterprise", value=profile.is_minority_owned)
            has_grants = st.checkbox("Prior Successful Grant Experience", value=profile.has_prior_grant_experience)
            
        summary = st.text_area("Executive Mission Summary", value=profile.summary or "")
        
        submitted = st.form_submit_button("💾 Save Profile Changes", type="primary", use_container_width=True)
        if submitted:
            updated_profile = UserProfile(
                id=profile.id,
                name=name,
                organization_type=OrganizationType(org_type_val),
                stage=CompanyStage(stage_val),
                country=country,
                region=region or None,
                founding_year=int(founding_year),
                team_size=int(team_size),
                annual_revenue_usd=float(revenue),
                total_funding_raised_usd=float(funding),
                tech_readiness_level=int(trl),
                primary_sector=primary_sector,
                sub_sectors=[s.strip() for s in sub_sectors_str.split(",") if s.strip()],
                core_capabilities=[c.strip() for c in capabilities_str.split(",") if c.strip()],
                certifications=[c.strip() for c in certifications_str.split(",") if c.strip()],
                target_geographies=[g.strip() for g in target_geos_str.split(",") if g.strip()],
                has_eu_entity=has_eu,
                has_us_entity=has_us,
                is_women_owned=is_women,
                is_minority_owned=is_minority,
                has_prior_grant_experience=has_grants,
                preferred_categories=profile.preferred_categories,
                min_funding_amount_usd=float(min_funding),
                website_url=website_url or None,
                summary=summary or None
            )
            
            db.save_user_profile(updated_profile)
            st.session_state["current_user_profile"] = updated_profile
            st.success("✅ Profile successfully saved to database!")
            st.rerun()
