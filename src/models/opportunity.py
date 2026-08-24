"""Opportunity Domain Models and Enums."""
from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import date, datetime
from pydantic import BaseModel, Field


class OpportunityCategory(str, Enum):
    GRANT = "GRANT"
    TENDER = "TENDER"
    PROCUREMENT = "PROCUREMENT"
    FELLOWSHIP = "FELLOWSHIP"
    ACCELERATOR = "ACCELERATOR"
    COMPETITION = "COMPETITION"
    PRIZE = "PRIZE"
    OTHER = "OTHER"


class SourceType(str, Enum):
    OFFICIAL_GOVERNMENT = "OFFICIAL_GOVERNMENT"
    OFFICIAL_PORTAL = "OFFICIAL_PORTAL"
    OFFICIAL_DOCUMENT = "OFFICIAL_DOCUMENT"
    SECONDARY_PORTAL = "SECONDARY_PORTAL"
    UNKNOWN = "UNKNOWN"


class OpportunityStatus(str, Enum):
    OPEN = "OPEN"
    CLOSING_SOON = "CLOSING_SOON"
    CLOSED = "CLOSED"
    UPCOMING = "UPCOMING"
    UNKNOWN = "UNKNOWN"


class CandidateOpportunity(BaseModel):
    """Initial lightweight opportunity candidate discovered by the Scout Agent."""
    
    id: str = Field(..., description="Unique deterministic identifier (e.g. hash of normalized URL)")
    title: str = Field(..., description="Opportunity title")
    organization: str = Field(..., description="Issuing agency or organization")
    source_url: str = Field(..., description="Source URL where opportunity was found")
    source_type: SourceType = Field(default=SourceType.OFFICIAL_PORTAL, description="Type of source")
    category: OpportunityCategory = Field(default=OpportunityCategory.GRANT, description="Category of opportunity")
    preliminary_deadline: Optional[str] = Field(default=None, description="Preliminary deadline string if extracted")
    preliminary_funding: Optional[str] = Field(default=None, description="Preliminary funding text if extracted")
    snippet: Optional[str] = Field(default=None, description="Brief snippet or summary from search results")
    discovery_timestamp: datetime = Field(default_factory=datetime.utcnow)


class ResearchedOpportunity(BaseModel):
    """Deeply researched opportunity with authoritative extracted attributes and evidence."""
    
    id: str = Field(..., description="Unique identifier matching candidate id")
    title: str = Field(..., description="Official title")
    organization: str = Field(..., description="Issuing entity / agency")
    source_url: str = Field(..., description="Official URL")
    source_type: SourceType = Field(default=SourceType.OFFICIAL_PORTAL)
    category: OpportunityCategory = Field(default=OpportunityCategory.GRANT)
    
    # Financials & Deadlines
    funding_amount_min_usd: Optional[float] = Field(default=None, ge=0.0)
    funding_amount_max_usd: Optional[float] = Field(default=None, ge=0.0)
    funding_currency: str = Field(default="USD")
    funding_text: Optional[str] = Field(default=None, description="Raw funding description (e.g., '€2.5M blended finance')")
    
    submission_deadline: Optional[str] = Field(default=None, description="ISO format deadline or explicit text")
    deadline_date: Optional[date] = Field(default=None, description="Parsed deadline date if valid")
    is_recurring: bool = Field(default=False, description="Whether the call is cut-off based or annual")
    
    # Scope & Requirements
    geographic_scope: List[str] = Field(default_factory=list, description="Eligible countries or regions")
    target_applicants: List[str] = Field(default_factory=list, description="Eligible entity types (e.g., SME, Startup, University)")
    trl_minimum: Optional[int] = Field(default=None, ge=1, le=9, description="Minimum Technology Readiness Level")
    trl_maximum: Optional[int] = Field(default=None, ge=1, le=9, description="Maximum Technology Readiness Level")
    consortium_required: bool = Field(default=False, description="Whether multi-partner consortium is mandatory")
    
    # Textual Details
    summary: str = Field(..., description="Comprehensive summary of the opportunity")
    objectives: List[str] = Field(default_factory=list, description="Core problem statement and expected outcomes")
    application_process: List[str] = Field(default_factory=list, description="Step-by-step application guidelines")
    required_documents_raw: List[str] = Field(default_factory=list, description="Extracted document requirements")
    
    # Metadata
    official_document_urls: List[str] = Field(default_factory=list, description="Links to official guideline PDFs/docs")
    research_timestamp: datetime = Field(default_factory=datetime.utcnow)
    evidence_chunk_ids: List[str] = Field(default_factory=list, description="Chroma chunk IDs associated with this opportunity")
    status: OpportunityStatus = Field(default=OpportunityStatus.OPEN)
