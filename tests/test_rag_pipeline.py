"""Unit Tests for Chunking, Vector Storage, and RAG Retrieval Pipeline."""
import pytest
from src.services.vector_store import chunk_text, VectorStoreService
from src.models.evidence import DocumentType


def test_chunk_text_function():
    """Test text chunking with overlap."""
    sample_text = (
        "Section 1: The EIC Accelerator provides funding for innovative SMEs.\n\n"
        "Section 2: Projects must build on technologies with TRL 5 or above. "
        "The grant component funds up to €2.5 million.\n\n"
        "Section 3: Applications are reviewed by expert evaluation panels."
    )
    chunks = chunk_text(sample_text, chunk_size=100, chunk_overlap=20)
    assert len(chunks) >= 2
    assert any("TRL 5" in c for c in chunks)


def test_vector_store_ingest_and_retrieve():
    """Test end-to-end ChromaDB indexing and similarity retrieval."""
    # Use ephemeral in-memory vector store for testing
    vstore = VectorStoreService()
    
    opp_id = "opp_rag_test_1"
    title = "Test CleanTech Innovation Grant"
    org = "Green Future Institute"
    url = "https://example.com/greentech-call"
    text = (
        "Eligibility Rules: Applicants must be early-stage green tech startups. "
        "Eligible countries include all EU Member States and Associated Countries. "
        "Maximum funding awarded is €1.5 million with a submission deadline of October 30, 2026."
    )
    
    # 1. Ingest
    indexed_chunks = vstore.ingest_document(
        opportunity_id=opp_id,
        title=title,
        organization=org,
        source_url=url,
        text_content=text,
        document_type=DocumentType.WEBPAGE
    )
    assert len(indexed_chunks) >= 1
    assert indexed_chunks[0].opportunity_id == opp_id
    
    # 2. Retrieve
    retrieved = vstore.retrieve_relevant_evidence(
        query="eligible countries funding deadline",
        opportunity_id=opp_id,
        top_k=2
    )
    assert len(retrieved) >= 1
    assert "€1.5 million" in retrieved[0].snippet or "EU Member States" in retrieved[0].snippet
    assert retrieved[0].source_url == url
    assert retrieved[0].confidence > 0.0
