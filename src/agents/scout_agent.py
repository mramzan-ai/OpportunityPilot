"""Scout Agent for Opportunity Discovery and URL Deduplication.

Responsibilities:
- Search configured sources and live web (or demo dataset)
- Extract candidate title, issuing organization, source URL, category, preliminary deadline
- Normalize URLs and enforce domain authority ranking
- Deduplicate candidates before downstream processing
"""
import logging
from typing import List, Set
from urllib.parse import urlparse

from config.prompts import SCOUT_AGENT_SYSTEM_PROMPT
from src.models.profile import UserProfile
from src.models.opportunity import CandidateOpportunity, OpportunityCategory, SourceType
from src.models.workflow import WorkflowParameters
from src.services.web_research import (
    SearchEngine,
    DuckDuckGoSearchProvider,
    MockSearchProvider,
    normalize_url,
    is_valid_url,
    generate_opportunity_id
)

logger = logging.getLogger(__name__)


class ScoutAgent:
    """Discovers and deduplicates candidate opportunities."""

    def __init__(self, search_provider: SearchEngine = None):
        self.search_provider = search_provider or DuckDuckGoSearchProvider()

    def discover(
        self,
        user_profile: UserProfile,
        params: WorkflowParameters
    ) -> List[CandidateOpportunity]:
        """Execute discovery strategy based on user profile and search parameters."""
        logger.info(f"ScoutAgent initiating discovery for user profile '{user_profile.name}'")
        
        # In demo mode, use deterministic mock provider
        if params.use_demo_dataset:
            provider = MockSearchProvider()
        else:
            provider = self.search_provider
            
        # Formulate search queries
        category_terms = " OR ".join([c.value.lower() for c in params.categories])
        sector_term = user_profile.primary_sector
        geo_term = params.geography if params.geography and params.geography != "Global" else user_profile.country
        
        queries = [
            f"{sector_term} {category_terms} {geo_term} 2026",
            f"{params.search_query} {geo_term} grant tender",
        ]
        
        raw_candidates: List[CandidateOpportunity] = []
        for q in queries:
            results = provider.search(q, max_results=params.max_candidates)
            raw_candidates.extend(results)
            
        # Deduplicate candidates
        deduplicated = self.deduplicate(raw_candidates)
        logger.info(f"ScoutAgent discovered {len(raw_candidates)} raw candidates, {len(deduplicated)} unique.")
        return deduplicated[:params.max_candidates]

    @staticmethod
    def deduplicate(candidates: List[CandidateOpportunity]) -> List[CandidateOpportunity]:
        """Deduplicate candidates by normalized URL and title similarity."""
        seen_urls: Set[str] = set()
        seen_titles: Set[str] = set()
        unique_candidates: List[CandidateOpportunity] = []
        
        for cand in candidates:
            if not cand.source_url or not is_valid_url(cand.source_url):
                continue
                
            norm_url = normalize_url(cand.source_url)
            norm_title = "".join(e for e in cand.title.lower() if e.isalnum())[:30]
            
            if norm_url in seen_urls or (norm_title and norm_title in seen_titles):
                logger.debug(f"Skipping duplicate candidate: {cand.title} ({cand.source_url})")
                continue
                
            seen_urls.add(norm_url)
            if norm_title:
                seen_titles.add(norm_title)
                
            # Ensure deterministic ID matches normalized URL
            cand.id = generate_opportunity_id(norm_url, cand.title)
            cand.source_url = norm_url
            unique_candidates.append(cand)
            
        return unique_candidates
