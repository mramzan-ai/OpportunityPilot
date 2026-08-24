"""User Profile Domain Models and Enums."""
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl


class OrganizationType(str, Enum):
    STARTUP = "STARTUP"
    SME = "SME"
    ENTERPRISE = "ENTERPRISE"
    RESEARCH_INSTITUTION = "RESEARCH_INSTITUTION"
    UNIVERSITY = "UNIVERSITY"
    NGO = "NGO"
    NON_PROFIT = "NON_PROFIT"
    FREELANCER = "FREELANCER"
    STUDENT = "STUDENT"
    INDIVIDUAL = "INDIVIDUAL"


class CompanyStage(str, Enum):
    IDEATION = "IDEATION"
    PRE_SEED = "PRE_SEED"
    SEED = "SEED"
    EARLY_STAGE = "EARLY_STAGE"
    GROWTH = "GROWTH"
    MATURE = "MATURE"
    ACADEMIC = "ACADEMIC"


class UserProfile(BaseModel):
    """Structured profile representing an applicant (organization or individual)."""
    
    id: str = Field(default="user_default", description="Unique identifier for the profile")
    name: str = Field(..., description="Organization or applicant full name")
    organization_type: OrganizationType = Field(
        default=OrganizationType.STARTUP,
        description="Legal or organizational structure"
    )
    stage: CompanyStage = Field(
        default=CompanyStage.SEED,
        description="Development stage or maturity"
    )
    country: str = Field(..., description="Country of registration or residence (ISO or standard name)")
    region: Optional[str] = Field(default=None, description="State, province, or economic region (e.g. EU, NA)")
    founding_year: Optional[int] = Field(default=None, description="Year established or incorporated")
    team_size: int = Field(default=5, ge=1, description="Number of full-time team members or researchers")
    annual_revenue_usd: Optional[float] = Field(default=0.0, ge=0.0, description="Annual revenue in USD")
    total_funding_raised_usd: Optional[float] = Field(default=0.0, ge=0.0, description="Total prior capital/grants raised")
    
    # Technical & capability profile
    tech_readiness_level: int = Field(
        default=4, ge=1, le=9,
        description="Technology Readiness Level (TRL 1: Basic research to TRL 9: Operational deployment)"
    )
    primary_sector: str = Field(..., description="Primary industry sector (e.g., AI/ML, ClimateTech, BioTech)")
    sub_sectors: List[str] = Field(default_factory=list, description="Secondary or niche focus domains")
    core_capabilities: List[str] = Field(default_factory=list, description="Core technical competencies, IP, or assets")
    certifications: List[str] = Field(default_factory=list, description="Active certifications (e.g., ISO 9001, SOC2, HIPAA)")
    target_geographies: List[str] = Field(default_factory=list, description="Geographic target markets or operational presence")
    
    # Financial & compliance traits
    has_eu_entity: bool = Field(default=False, description="Has registered legal entity in the European Union")
    has_us_entity: bool = Field(default=False, description="Has registered legal entity in the United States")
    is_women_owned: bool = Field(default=False, description="Women-owned or led enterprise")
    is_minority_owned: bool = Field(default=False, description="Minority-owned or led enterprise")
    has_prior_grant_experience: bool = Field(default=False, description="Has successfully completed prior grants")
    
    # User preferences
    preferred_categories: List[str] = Field(
        default_factory=lambda: ["GRANT", "TENDER", "ACCELERATOR", "FELLOWSHIP"],
        description="Preferred opportunity categories"
    )
    min_funding_amount_usd: Optional[float] = Field(default=0.0, ge=0.0, description="Minimum acceptable award amount")
    
    website_url: Optional[str] = Field(default=None, description="Official website URL")
    summary: Optional[str] = Field(default=None, description="Executive summary of capabilities and mission")

    def to_compact_summary(self) -> str:
        """Generate a concise string representation for LLM prompt context."""
        return (
            f"Organization: {self.name} ({self.organization_type.value}, Stage: {self.stage.value})\n"
            f"Location: {self.country} (Region: {self.region or 'N/A'})\n"
            f"Sector: {self.primary_sector} | Sub-sectors: {', '.join(self.sub_sectors) or 'None'}\n"
            f"Team Size: {self.team_size} | Revenue: ${self.annual_revenue_usd:,.0f} | TRL: {self.tech_readiness_level}\n"
            f"Core Capabilities: {', '.join(self.core_capabilities)}\n"
            f"Certifications: {', '.join(self.certifications) or 'None'}\n"
            f"Legal Flags: EU Entity: {self.has_eu_entity}, US Entity: {self.has_us_entity}, "
            f"Prior Grants: {self.has_prior_grant_experience}"
        )
