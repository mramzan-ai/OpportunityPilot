"""Core Infrastructure and Business Services for OpportunityPilot."""
from src.services.llm_service import llm_service, LLMService
from src.services.vector_store import vector_store, VectorStoreService
from src.services.web_research import (
    SearchEngine,
    DuckDuckGoSearchProvider,
    MockSearchProvider,
    normalize_url,
    is_valid_url,
    generate_opportunity_id,
    infer_source_type,
)
from src.services.scraper import ScraperService
from src.services.pdf_extractor import PDFExtractor
from src.services.database import db, DatabaseService
from src.services.scoring_engine import ScoringEngine
from src.services.notification_service import NotificationService

__all__ = [
    "llm_service",
    "LLMService",
    "vector_store",
    "VectorStoreService",
    "SearchEngine",
    "DuckDuckGoSearchProvider",
    "MockSearchProvider",
    "normalize_url",
    "is_valid_url",
    "generate_opportunity_id",
    "infer_source_type",
    "ScraperService",
    "PDFExtractor",
    "db",
    "DatabaseService",
    "ScoringEngine",
    "NotificationService",
]
