"""Evidence and RAG Document Domain Models."""
from enum import Enum
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class EvidenceStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    INFERRED = "INFERRED"
    UNKNOWN = "UNKNOWN"


class DocumentType(str, Enum):
    WEBPAGE = "WEBPAGE"
    PDF_GUIDELINE = "PDF_GUIDELINE"
    PORTAL_NOTICE = "PORTAL_NOTICE"
    OFFICIAL_CALL_TEXT = "OFFICIAL_CALL_TEXT"
    FAQ = "FAQ"
    SECONDARY_SUMMARY = "SECONDARY_SUMMARY"


class DocumentChunk(BaseModel):
    """A clean chunk of document text indexed into Chroma vector database."""
    
    chunk_id: str = Field(..., description="Unique chunk identifier (e.g., hash of url + chunk index)")
    opportunity_id: str = Field(..., description="Foreign key to Opportunity")
    title: str = Field(..., description="Document / Opportunity title")
    organization: str = Field(..., description="Issuing organization")
    source_url: str = Field(..., description="Canonical source URL")
    document_type: DocumentType = Field(default=DocumentType.WEBPAGE)
    page_number: Optional[int] = Field(default=None, description="PDF page number if applicable")
    section_name: Optional[str] = Field(default=None, description="Heading or section name")
    content: str = Field(..., description="Clean text content for vector indexing")
    char_length: int = Field(..., ge=0)
    retrieval_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    def to_chroma_metadata(self) -> Dict[str, Any]:
        """Format metadata for ChromaDB compatibility (primitive types only)."""
        return {
            "chunk_id": self.chunk_id,
            "opportunity_id": self.opportunity_id,
            "title": self.title,
            "organization": self.organization,
            "source_url": self.source_url,
            "document_type": self.document_type.value,
            "page_number": self.page_number if self.page_number is not None else -1,
            "section_name": self.section_name or "",
            "char_length": self.char_length,
            "retrieval_timestamp": self.retrieval_timestamp.isoformat()
        }


class EvidenceItem(BaseModel):
    """Verifiable evidence citation supporting an eligibility or research claim."""
    
    snippet: str = Field(..., description="Exact or near-verbatim quote from source text")
    source_url: str = Field(..., description="URL of source document")
    document_type: DocumentType = Field(default=DocumentType.WEBPAGE)
    page_or_section: Optional[str] = Field(default=None, description="Page number or section title")
    confidence: float = Field(default=0.9, ge=0.0, le=1.0, description="Verification confidence")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = Field(default=None, description="Context or explanation of citation")
