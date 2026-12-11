"""
tests/test_platform_features.py
Integration tests for new PaperGuide-inspired platform features:
- Multi-Source Literature Search (/literature/search)
- Citation Manager (/citations)
- PDF Analyzer & Q&A (/pdf/upload, /pdf/documents, /pdf/{doc_id}/chat)
- Literature Review Generator (/literature/review)
"""
from __future__ import annotations

import io
from typing import Any

import httpx
import pytest
import pymupdf


@pytest.fixture
def sample_pdf_bytes() -> bytes:
    """Generate a minimal valid 1-page PDF using PyMuPDF in memory."""
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    page.insert_text(
        (50, 72),
        "Attention Is All You Need\n\n"
        "Ashish Vaswani, Noam Shazeer, Niki Parmar\n\n"
        "Abstract\n"
        "The dominant sequence transduction models are based on complex recurrent or "
        "convolutional neural networks that include an encoder and a decoder. The best "
        "performing models also connect the encoder and decoder through an attention "
        "mechanism. We propose a new simple network architecture, the Transformer, based "
        "solely on attention mechanisms, dispensing with recurrence and convolutions entirely.\n\n"
        "1. Introduction\n"
        "Recurrent models typically factor computation along the symbol positions of the input "
        "and output sequences. Aligning the positions to steps in computation time, they generate "
        "a sequence of hidden states.",
        fontsize=11,
    )
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


# ===========================================================================
# 1. Literature Search Tests
# ===========================================================================

async def test_literature_search_mock_success(async_client: httpx.AsyncClient):
    """Test multi-source literature search endpoint in mock mode."""
    payload = {
        "query": "transformer neural networks",
        "limit": 5,
        "mock": True,
    }
    resp = await async_client.post("/literature/search", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["query"] == "transformer neural networks"
    assert "count" in data
    assert data["count"] > 0
    assert isinstance(data["papers"], list)

    paper = data["papers"][0]
    assert "title" in paper
    assert "authors" in paper
    assert "abstract" in paper
    assert "source" in paper
    assert "url" in paper


async def test_live_literature_search_never_returns_mock_fallback(monkeypatch):
    """Live provider failures must not be disguised as real paper results."""
    import backend.literature_search as literature

    async def no_results(*args, **kwargs):
        return []

    monkeypatch.setattr(literature, "_search_semantic_scholar", no_results)
    monkeypatch.setattr(literature, "_search_arxiv", no_results)
    monkeypatch.setattr(literature, "_search_crossref", no_results)
    monkeypatch.setattr(literature, "_search_openalex", no_results)

    results = await literature.search_papers("a query with no live results", mock_mode=False)
    assert results == []


async def test_literature_search_empty_query_raises_validation_error(
    async_client: httpx.AsyncClient,
):
    """Empty or whitespace-only query should return 422."""
    resp = await async_client.post("/literature/search", json={"query": "   "})
    assert resp.status_code == 422
    assert "query must not be empty" in resp.json()["detail"]


async def test_literature_search_source_filter(async_client: httpx.AsyncClient):
    """Filtering by source returns papers matching the requested sources."""
    payload = {
        "query": "quantum computing",
        "limit": 10,
        "mock": True,
        "sources": ["arxiv"],
    }
    resp = await async_client.post("/literature/search", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    for paper in data["papers"]:
        assert paper["source"] == "arxiv"


# ===========================================================================
# 2. Citation Manager Tests
# ===========================================================================

async def test_citation_manager_lifecycle(async_client: httpx.AsyncClient):
    """Test full CRUD lifecycle for citation library."""
    # 1. List citations initially
    list_resp = await async_client.get("/citations")
    assert list_resp.status_code == 200
    init_count = list_resp.json()["count"]

    # 2. Create citation
    new_citation = {
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"],
        "year": 2017,
        "venue": "NeurIPS",
        "doi": "10.48550/arXiv.1706.03762",
        "arxiv_id": "1706.03762",
        "url": "https://arxiv.org/abs/1706.03762",
        "tags": ["deep-learning", "transformers"],
        "notes": "Foundational paper for transformer architecture",
    }
    create_resp = await async_client.post("/citations", json=new_citation)
    assert create_resp.status_code == 200
    cid = create_resp.json()["id"]
    assert create_resp.json()["status"] == "saved"

    # 3. List citations again — count should increment
    after_resp = await async_client.get("/citations")
    assert after_resp.status_code == 200
    citations = after_resp.json()["citations"]
    found = next((c for c in citations if c["id"] == cid), None)
    assert found is not None
    assert found["title"] == "Attention Is All You Need"
    assert "Ashish Vaswani" in found["authors"]

    # 4. Delete citation
    del_resp = await async_client.delete(f"/citations/{cid}")
    assert del_resp.status_code == 200
    assert del_resp.json()["status"] == "deleted"

    # 5. Delete non-existent citation should return 404
    del_404 = await async_client.delete("/citations/non-existent-cid-12345")
    assert del_404.status_code == 404


def test_citation_formatters():
    """Verify APA, MLA, and BibTeX format generation."""
    from backend.citation_manager import (
        format_citation_apa,
        format_citation_mla,
        generate_bibtex,
    )

    c = {
        "id": "c1",
        "citation_key": "vaswani2017attention",
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer"],
        "year": 2017,
        "venue": "Advances in Neural Information Processing Systems",
        "doi": "10.48550/arXiv.1706.03762",
        "url": "https://arxiv.org/abs/1706.03762",
    }

    apa = format_citation_apa(c)
    assert "Vaswani, A." in apa
    assert "(2017)" in apa
    assert "Attention Is All You Need" in apa

    mla = format_citation_mla(c)
    assert "Vaswani, Ashish" in mla
    assert '"Attention Is All You Need"' in mla

    bibtex = generate_bibtex([c])
    assert "@article{vaswani2017attention" in bibtex
    assert "{Attention Is All You Need}" in bibtex


# ===========================================================================
# 3. PDF Processor Tests
# ===========================================================================

async def test_pdf_upload_and_chat(
    async_client: httpx.AsyncClient, sample_pdf_bytes: bytes
):
    """Test PDF upload, document listing, and interactive AI Q&A."""
    # 1. Upload PDF
    files = {"file": ("attention.pdf", io.BytesIO(sample_pdf_bytes), "application/pdf")}
    upload_resp = await async_client.post("/pdf/upload", files=files)
    assert upload_resp.status_code == 200
    doc = upload_resp.json()
    assert "id" in doc
    doc_id = doc["id"]
    assert doc["filename"] == "attention.pdf"
    assert doc["page_count"] == 1
    assert "sequence transduction" in doc.get("abstract", "") or len(doc.get("abstract", "")) > 20

    # 2. Retrieve the actual extracted document text.
    detail_resp = await async_client.get(f"/pdf/{doc_id}")
    assert detail_resp.status_code == 200
    assert len(detail_resp.json().get("full_text", "")) > 20

    # 3. List documents
    docs_resp = await async_client.get("/pdf/documents")
    assert docs_resp.status_code == 200
    docs = docs_resp.json()["documents"]
    assert any(d["id"] == doc_id for d in docs)

    # 4. Chat with PDF document (mock mode)
    chat_payload = {
        "message": "What is the primary contribution of this paper?",
        "mock": True,
    }
    chat_resp = await async_client.post(f"/pdf/{doc_id}/chat", json=chat_payload)
    assert chat_resp.status_code == 200
    chat_data = chat_resp.json()
    assert "response" in chat_data
    assert len(chat_data["response"]) > 0
    assert "mock mode" in chat_data["response"].lower()
    assert "history" in chat_data
    assert len(chat_data["history"]) >= 2  # user + assistant

    # 5. Retrieve chat history directly
    hist_resp = await async_client.get(f"/pdf/{doc_id}/chat")
    assert hist_resp.status_code == 200
    assert len(hist_resp.json()["history"]) >= 2


async def test_pdf_upload_rejects_non_pdf(async_client: httpx.AsyncClient):
    """Non-PDF files should be rejected with 422."""
    files = {"file": ("notes.txt", io.BytesIO(b"Hello world"), "text/plain")}
    resp = await async_client.post("/pdf/upload", files=files)
    assert resp.status_code == 422


# ===========================================================================
# 4. Literature Review Generator Tests
# ===========================================================================

async def test_literature_review_generator_mock(async_client: httpx.AsyncClient):
    """Test synthesis of literature review across multiple papers."""
    papers = [
        {
            "title": "Attention Is All You Need",
            "authors": ["Ashish Vaswani", "Noam Shazeer"],
            "year": 2017,
            "abstract": "We introduce the Transformer, a novel neural network architecture based solely on attention.",
        },
        {
            "title": "BERT: Pre-training of Deep Bidirectional Transformers",
            "authors": ["Jacob Devlin", "Ming-Wei Chang"],
            "year": 2018,
            "abstract": "We introduce BERT, designed to pretrain deep bidirectional representations from unlabeled text.",
        },
    ]

    payload = {
        "topic": "Evolution of Transformer Architectures in NLP",
        "papers": papers,
        "style": "thematic",
        "mock": True,
    }
    resp = await async_client.post("/literature/review", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["topic"] == payload["topic"]
    assert "review_md" in data
    assert "# Literature Review Evidence Inventory:" in data["review_md"]
    assert "Suggested organization" in data["review_md"]
    assert "Mock-mode notice" in data["review_md"]
    assert "Attention Is All You Need" in data["review_md"]


async def test_literature_review_validation_errors(async_client: httpx.AsyncClient):
    """Empty topic or empty papers list should be rejected with 422."""
    # Empty topic
    resp1 = await async_client.post(
        "/literature/review",
        json={"topic": "", "papers": [{"title": "P1", "abstract": "A1"}], "mock": True},
    )
    assert resp1.status_code == 422

    # Empty papers
    resp2 = await async_client.post(
        "/literature/review",
        json={"topic": "Transformers", "papers": [], "mock": True},
    )
    assert resp2.status_code == 422


async def test_pdf_upload_rejects_invalid_pdf_bytes(async_client: httpx.AsyncClient):
    """A .pdf filename must not allow arbitrary non-PDF bytes."""
    files = {"file": ("not-really.pdf", io.BytesIO(b"not a PDF"), "application/pdf")}
    response = await async_client.post("/pdf/upload", files=files)
    assert response.status_code == 422
    assert "valid PDF" in response.json()["detail"]


async def test_pdf_chat_unknown_document_returns_404(async_client: httpx.AsyncClient):
    """Unknown document IDs should be reported as a client-visible 404."""
    response = await async_client.post(
        "/pdf/does-not-exist/chat",
        json={"message": "Summarise this paper", "mock": True},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "PDF document not found"


async def test_pdf_chat_rejects_blank_message(async_client: httpx.AsyncClient):
    """Whitespace-only questions must not be sent to the model."""
    response = await async_client.post(
        "/pdf/does-not-exist/chat",
        json={"message": "   ", "mock": True},
    )
    assert response.status_code == 422
    assert response.json()["detail"] == "message must not be empty"
