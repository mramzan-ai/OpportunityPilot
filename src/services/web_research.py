"""Web Search and Discovery Provider Abstraction.

Features:
- SearchEngine interface for interchangeable backends
- DuckDuckGoSearchProvider for free live search
- MockSearchProvider for offline demo/testing
- URL normalization & validation
"""
import abc
import re
import hashlib
import logging
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode

from src.models.opportunity import CandidateOpportunity, OpportunityCategory, SourceType

logger = logging.getLogger(__name__)


def normalize_url(url: str) -> str:
    """Normalize URL by stripping tracking parameters, fragments, and standardizing host/scheme."""
    if not url:
        return ""
    try:
        parsed = urlparse(url.strip())
        scheme = parsed.scheme.lower() or "https"
        netloc = parsed.netloc.lower()
        if netloc.startswith("www."):
            netloc = netloc[4:]
            
        path = parsed.path.rstrip("/")
        if not path:
            path = "/"
            
        # Strip common tracking query params (utm_*, ref, fbclid, etc.)
        query_params = parse_qs(parsed.query)
        filtered_params = {
            k: v for k, v in query_params.items()
            if not k.lower().startswith(("utm_", "fbclid", "gclid", "_ga", "ref"))
        }
        clean_query = urlencode(filtered_params, doseq=True)
        
        normalized = urlunparse((scheme, netloc, path, "", clean_query, ""))
        return normalized
    except Exception:
        return url.strip().rstrip("/")


def generate_opportunity_id(url: str, title: str = "") -> str:
    """Generate a deterministic 12-character ID from normalized URL and title."""
    norm_url = normalize_url(url)
    seed = f"{norm_url}::{title.lower().strip()}"
    return f"opp_{hashlib.sha256(seed.encode('utf-8')).hexdigest()[:12]}"


def is_valid_url(url: str) -> bool:
    """Check if string is a well-formed HTTP/HTTPS URL."""
    if not url or not isinstance(url, str):
        return False
    try:
        parsed = urlparse(url.strip())
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def infer_source_type(url: str) -> SourceType:
    """Infer source authority type from domain."""
    lower_url = url.lower()
    if any(tld in lower_url for tld in [".gov", ".europa.eu", ".gov.uk", ".gc.ca", ".gov.au", ".nih.gov", ".nsf.gov"]):
        return SourceType.OFFICIAL_GOVERNMENT
    elif any(term in lower_url for term in ["portal", "eic.ec.europa.eu", "grants.gov", "sam.gov", "sbir.gov", "tenders"]):
        return SourceType.OFFICIAL_PORTAL
    elif lower_url.endswith((".pdf", ".doc", ".docx")):
        return SourceType.OFFICIAL_DOCUMENT
    return SourceType.SECONDARY_PORTAL


class SearchEngine(abc.ABC):
    """Abstract search engine provider."""

    @abc.abstractmethod
    def search(self, query: str, max_results: int = 5) -> List[CandidateOpportunity]:
        """Execute search query and return candidate opportunities."""
        pass


class DuckDuckGoSearchProvider(SearchEngine):
    """Live web search provider using DuckDuckGo."""

    def search(self, query: str, max_results: int = 5) -> List[CandidateOpportunity]:
        candidates: List[CandidateOpportunity] = []
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
                for item in results:
                    url = item.get("href") or item.get("link") or ""
                    if not is_valid_url(url):
                        continue
                        
                    title = item.get("title", "Untitled Opportunity").strip()
                    body = item.get("body", "").strip()
                    
                    category = OpportunityCategory.GRANT
                    if "tender" in (title + body).lower():
                        category = OpportunityCategory.TENDER
                    elif "fellowship" in (title + body).lower():
                        category = OpportunityCategory.FELLOWSHIP
                    elif "accelerator" in (title + body).lower():
                        category = OpportunityCategory.ACCELERATOR
                        
                    opp_id = generate_opportunity_id(url, title)
                    source_type = infer_source_type(url)
                    
                    # Extract issuing organization from domain
                    netloc = urlparse(url).netloc
                    org = netloc.replace("www.", "").split(".")[0].capitalize()
                    
                    candidates.append(CandidateOpportunity(
                        id=opp_id,
                        title=title,
                        organization=org,
                        source_url=url,
                        source_type=source_type,
                        category=category,
                        snippet=body
                    ))
        except Exception as e:
            logger.warning(f"DuckDuckGo search error: {e}")
            
        return candidates


class MockSearchProvider(SearchEngine):
    """Deterministic sample search provider for testing and demo mode."""

    def search(self, query: str, max_results: int = 5) -> List[CandidateOpportunity]:
        sample_candidates = [
            CandidateOpportunity(
                id=generate_opportunity_id("https://eic.ec.europa.eu/eic-accelerator-2026_en", "EIC Accelerator 2026 DeepTech"),
                title="EIC Accelerator 2026 — Breakthrough DeepTech & AI Innovation",
                organization="European Innovation Council (EIC)",
                source_url="https://eic.ec.europa.eu/eic-accelerator-2026_en",
                source_type=SourceType.OFFICIAL_GOVERNMENT,
                category=OpportunityCategory.GRANT,
                preliminary_deadline="2026-10-15",
                preliminary_funding="Up to €2.5M grant + €15M equity",
                snippet="EIC Accelerator supports individual Startups and SMEs with game-changing, scientific AI and deep tech innovations with TRL 5-8."
            ),
            CandidateOpportunity(
                id=generate_opportunity_id("https://www.sbir.gov/opportunities/ai-automation-2026", "SBIR Phase I AI Automation"),
                title="SBIR Phase I: Autonomous AI Systems for Resilient Infrastructure",
                organization="National Science Foundation (NSF)",
                source_url="https://www.sbir.gov/opportunities/ai-automation-2026",
                source_type=SourceType.OFFICIAL_GOVERNMENT,
                category=OpportunityCategory.GRANT,
                preliminary_deadline="2026-11-30",
                preliminary_funding="$275,000 USD Phase I",
                snippet="NSF SBIR Phase I invites proposals for innovative AI-driven automation, climate resilience, and cyber-physical engineering."
            ),
            CandidateOpportunity(
                id=generate_opportunity_id("https://unicef.org/innovation/climate-tech-challenge-2026", "Global Climate Tech Challenge"),
                title="UN Global Climate Resilience Innovation Grant 2026",
                organization="UN Innovation Fund",
                source_url="https://unicef.org/innovation/climate-tech-challenge-2026",
                source_type=SourceType.OFFICIAL_PORTAL,
                category=OpportunityCategory.GRANT,
                preliminary_deadline="2026-09-20",
                preliminary_funding="$100,000 equity-free grant",
                snippet="Funding and technical mentorship for early-stage and seed startups developing open-source climate and AI solutions."
            ),
            CandidateOpportunity(
                id=generate_opportunity_id("https://ted.europa.eu/tender-2026-smart-energy", "EU Smart Energy Grid Tender"),
                title="Commercial Tender: AI-Driven Smart Grid Optimization System",
                organization="European Energy Procurement Agency",
                source_url="https://ted.europa.eu/tender-2026-smart-energy",
                source_type=SourceType.OFFICIAL_GOVERNMENT,
                category=OpportunityCategory.TENDER,
                preliminary_deadline="2026-12-05",
                preliminary_funding="€850,000 procurement contract",
                snippet="Public procurement tender seeking enterprise-ready AI solutions for grid load balancing, forecasting, and demand response."
            ),
            CandidateOpportunity(
                id=generate_opportunity_id("https://fellowships.biotech-accelerate.org/2026-call", "BioTech Fellowship"),
                title="Global Biotech & Health AI Commercialization Fellowship",
                organization="BioVentures Institute",
                source_url="https://fellowships.biotech-accelerate.org/2026-call",
                source_type=SourceType.OFFICIAL_PORTAL,
                category=OpportunityCategory.FELLOWSHIP,
                preliminary_deadline="2026-10-01",
                preliminary_funding="$150,000 stipend + lab access",
                snippet="Fellowship supporting founders spinning out AI-guided therapeutics and medical diagnostics into venture-scale companies."
            )
        ]
        return sample_candidates[:max_results]
