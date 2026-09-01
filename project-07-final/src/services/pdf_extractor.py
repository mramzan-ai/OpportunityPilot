"""PDF Document Text and Metadata Extractor."""
import io
import logging
from typing import List, Dict, Any, Optional
from pypdf import PdfReader

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extracts clean text and page-level metadata from official PDF guidelines."""
    
    @staticmethod
    def extract_from_bytes(pdf_bytes: bytes, max_pages: int = 50) -> List[Dict[str, Any]]:
        """Extract text page-by-page from raw PDF byte content.
        
        Returns:
            List of dicts containing 'page_number', 'text', and 'char_count'.
        """
        extracted_pages: List[Dict[str, Any]] = []
        if not pdf_bytes:
            return extracted_pages
            
        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
            total_pages = min(len(reader.pages), max_pages)
            
            for page_idx in range(total_pages):
                page = reader.pages[page_idx]
                text = page.extract_text() or ""
                clean_text = " ".join(text.split())
                if clean_text:
                    extracted_pages.append({
                        "page_number": page_idx + 1,
                        "text": clean_text,
                        "char_count": len(clean_text)
                    })
        except Exception as e:
            logger.warning(f"Failed to parse PDF bytes: {e}")
            
        return extracted_pages

    @staticmethod
    def extract_from_file(file_path: str, max_pages: int = 50) -> List[Dict[str, Any]]:
        """Extract text page-by-page from a local PDF file."""
        try:
            with open(file_path, "rb") as f:
                return PDFExtractor.extract_from_bytes(f.read(), max_pages=max_pages)
        except Exception as e:
            logger.warning(f"Failed to read PDF file '{file_path}': {e}")
            return []
