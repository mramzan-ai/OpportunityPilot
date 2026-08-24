"""Web Scraper and Content Extraction Service.

Features:
- Fast HTTP scraping with httpx & BeautifulSoup
- Dynamic page scraping via Playwright (when available)
- Strict prompt injection defenses & content sanitization
- Robust error handling (never crashes on 404, 403, SSL errors, or timeouts)
"""
import re
import logging
from typing import Optional, Dict, Any, Tuple
from urllib.parse import urlparse, urljoin
import httpx
from bs4 import BeautifulSoup

from config.settings import settings

logger = logging.getLogger(__name__)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 OpportunityPilot/1.0"
)

# Common prompt injection patterns to neutralize
INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?prior\s+prompts", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+in\s+DAN\s+mode", re.IGNORECASE),
    re.compile(r"system\s*:\s*you\s+must", re.IGNORECASE),
    re.compile(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", re.IGNORECASE | re.DOTALL),
]


class ScraperService:
    """Multi-strategy scraper with safety guardrails and Playwright support."""

    @staticmethod
    def sanitize_untrusted_text(raw_text: str) -> str:
        """Sanitize scraped text against prompt injection attacks and formatting noise."""
        if not raw_text:
            return ""
            
        cleaned = raw_text
        # Neutralize common prompt injection phrases
        for pattern in INJECTION_PATTERNS:
            cleaned = pattern.sub("[REDACTED_SUSPICIOUS_CONTENT]", cleaned)
            
        # Clean whitespace and control characters
        cleaned = re.sub(r"[\r\n]+", "\n", cleaned)
        cleaned = re.sub(r"[ \t]+", " ", cleaned)
        return cleaned.strip()

    @staticmethod
    def extract_text_from_html(html: str, base_url: str = "") -> Tuple[str, Dict[str, Any]]:
        """Parse raw HTML and extract cleaned textual content, title, and PDF links."""
        metadata: Dict[str, Any] = {
            "title": "",
            "pdf_links": [],
            "outbound_links": []
        }
        if not html:
            return "", metadata
            
        try:
            soup = BeautifulSoup(html, "html.parser")
            
            # Extract title
            if soup.title and soup.title.string:
                metadata["title"] = soup.title.string.strip()
                
            # Find PDF and document links
            for a_tag in soup.find_all("a", href=True):
                href = a_tag["href"].strip()
                full_url = urljoin(base_url, href) if base_url else href
                if href.lower().endswith((".pdf", ".doc", ".docx")):
                    if full_url not in metadata["pdf_links"]:
                        metadata["pdf_links"].append(full_url)
                elif full_url.startswith("http") and full_url not in metadata["outbound_links"]:
                    metadata["outbound_links"].append(full_url)
            
            # Strip non-content elements
            for elem in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg", "form"]):
                elem.decompose()
                
            raw_text = soup.get_text(separator="\n")
            clean_text = ScraperService.sanitize_untrusted_text(raw_text)
            return clean_text, metadata
            
        except Exception as e:
            logger.warning(f"Error parsing HTML: {e}")
            return "", metadata

    @classmethod
    def fetch_url_http(cls, url: str, timeout_seconds: float = 12.0) -> Tuple[Optional[str], Dict[str, Any]]:
        """Fetch URL content via fast HTTP GET with SSL verification and redirection handling."""
        try:
            headers = {"User-Agent": USER_AGENT}
            with httpx.Client(timeout=timeout_seconds, follow_redirects=True, headers=headers) as client:
                response = client.get(url)
                response.raise_for_status()
                
                content_type = response.headers.get("content-type", "").lower()
                if "application/pdf" in content_type or url.lower().endswith(".pdf"):
                    # Handle direct PDF
                    from src.services.pdf_extractor import PDFExtractor
                    pages = PDFExtractor.extract_from_bytes(response.content)
                    combined_text = "\n\n".join([f"[Page {p['page_number']}]\n{p['text']}" for p in pages])
                    return cls.sanitize_untrusted_text(combined_text), {
                        "title": url.split("/")[-1],
                        "is_pdf": True,
                        "pages_count": len(pages),
                        "pdf_links": [],
                        "outbound_links": []
                    }
                
                return cls.extract_text_from_html(response.text, base_url=url)
                
        except httpx.HTTPStatusError as e:
            logger.warning(f"HTTP error {e.response.status_code} fetching {url}")
            return None, {"error": f"HTTP {e.response.status_code}"}
        except httpx.RequestError as e:
            logger.warning(f"Network error fetching {url}: {e}")
            return None, {"error": f"Network error: {str(e)}"}
        except Exception as e:
            logger.warning(f"Unexpected error fetching {url}: {e}")
            return None, {"error": f"Unexpected: {str(e)}"}

    @classmethod
    async def fetch_url_playwright(cls, url: str, timeout_ms: int = 15000) -> Tuple[Optional[str], Dict[str, Any]]:
        """Fetch dynamic JS-rendered webpage using Playwright browser automation."""
        if not settings.enable_playwright:
            return cls.fetch_url_http(url)
            
        try:
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page(user_agent=USER_AGENT)
                await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                # Wait briefly for dynamic content
                await page.wait_for_timeout(1000)
                html = await page.content()
                await browser.close()
                return cls.extract_text_from_html(html, base_url=url)
        except Exception as e:
            logger.warning(f"Playwright fetch failed for {url} ({e}), falling back to HTTP.")
            return cls.fetch_url_http(url)

    @classmethod
    def fetch_url(cls, url: str) -> Tuple[Optional[str], Dict[str, Any]]:
        """Synchronous public wrapper for fetching URL content."""
        return cls.fetch_url_http(url)
