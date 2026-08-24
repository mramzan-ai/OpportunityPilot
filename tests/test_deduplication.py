"""Unit Tests for URL Normalization and Opportunity Deduplication."""
import pytest
from src.models.opportunity import CandidateOpportunity, OpportunityCategory, SourceType
from src.services.web_research import normalize_url, is_valid_url, generate_opportunity_id
from src.agents.scout_agent import ScoutAgent


def test_url_normalization():
    """Test stripping of tracking params, fragments, and formatting."""
    url1 = "https://www.eic.ec.europa.eu/call-2026/?utm_source=twitter&utm_medium=social#overview"
    norm1 = normalize_url(url1)
    assert "utm_source" not in norm1
    assert "#overview" not in norm1
    assert norm1.startswith("https://eic.ec.europa.eu/call-2026")
    
    url2 = "http://grants.gov/search?ref=newsletter&id=123"
    norm2 = normalize_url(url2)
    assert "ref=" not in norm2
    assert "id=123" in norm2


def test_is_valid_url():
    """Test URL validity validator."""
    assert is_valid_url("https://eic.ec.europa.eu") is True
    assert is_valid_url("http://sbir.gov/opp/123") is True
    assert is_valid_url("not_a_valid_url") is False
    assert is_valid_url("ftp://unsupported") is False
    assert is_valid_url("") is False


def test_deterministic_opportunity_id():
    """Test that generated ID is deterministic for equivalent URLs."""
    url_a = "https://eic.ec.europa.eu/call-1?utm_campaign=launch"
    url_b = "https://www.eic.ec.europa.eu/call-1"
    
    id_a = generate_opportunity_id(url_a, "EIC Call 1")
    id_b = generate_opportunity_id(url_b, "EIC Call 1")
    assert id_a == id_b


def test_candidate_deduplication():
    """Test candidate list deduplication by URL and title."""
    c1 = CandidateOpportunity(
        id="c1",
        title="EU Innovation Grant 2026",
        organization="EIC",
        source_url="https://eic.ec.europa.eu/grants/2026?utm_source=1",
        category=OpportunityCategory.GRANT
    )
    c2 = CandidateOpportunity(
        id="c2",
        title="EU Innovation Grant 2026",
        organization="EIC",
        source_url="https://www.eic.ec.europa.eu/grants/2026?utm_source=2",
        category=OpportunityCategory.GRANT
    )
    c3 = CandidateOpportunity(
        id="c3",
        title="NSF SBIR Clean Energy",
        organization="NSF",
        source_url="https://sbir.gov/clean-energy-2026",
        category=OpportunityCategory.GRANT
    )
    
    deduped = ScoutAgent.deduplicate([c1, c2, c3])
    assert len(deduped) == 2
    urls = [c.source_url for c in deduped]
    assert "https://eic.ec.europa.eu/grants/2026" in urls
    assert "https://sbir.gov/clean-energy-2026" in urls
