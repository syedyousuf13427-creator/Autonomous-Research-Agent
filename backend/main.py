"""
backend/main.py
FastAPI application — entry point for the Autonomous Research Agent API.

Run with:
    uvicorn backend.main:app --reload --port 8000

Endpoints:
    GET  /health                  liveness probe
    POST /research                start a research session (mock or real)
    GET  /research/{session_id}   retrieve a session result
    GET  /sessions                list recent sessions
"""
from __future__ import annotations

import logging
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any

import aiosqlite
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.config import settings
from backend.database import (
    DB_PATH,
    create_session_record,
    fetch_session_from_db,
    init_db,
    save_session_results,
)
from backend.mock_data import mock_research_response

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# In-memory session store (used by both mock and real modes for fast retrieval)
# ---------------------------------------------------------------------------
_sessions: dict[str, dict[str, Any]] = {}


# ---------------------------------------------------------------------------
# Lifespan — run DB migrations once at startup
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up — MOCK_MODE=%s", settings.mock_mode)
    try:
        await init_db()
        logger.info("Database initialised successfully")
    except Exception as exc:                        # pragma: no cover
        logger.warning("DB init skipped (non-fatal in dev): %s", exc)
    yield
    logger.info("Shutting down")


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Autonomous Research Agent API",
    description="Autonomous research agent powered by LangGraph + Gemini.",
    version="0.4.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)

from backend.auth import authenticate_request, router as auth_router
app.include_router(auth_router)

@app.middleware("http")
async def require_authenticated_user(request: Request, call_next):
    public_paths = {"/", "/health", "/docs", "/openapi.json", "/redoc"}
    if request.method == "OPTIONS" or request.url.path in public_paths or request.url.path.startswith("/auth/"):
        return await call_next(request)
    if not settings.auth_required:
        request.state.user = {"id": "test-user", "email": "test@example.test", "full_name": "Test User"}
        return await call_next(request)
    user = await authenticate_request(request)
    if not user:
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=401, content={"detail": "Please sign in to continue."})
    request.state.user = user
    return await call_next(request)



# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class ResearchRequest(BaseModel):
    query: str
    mock: bool | None = None   # if None, follows MOCK_MODE env var


class ResearchResponse(BaseModel):
    session_id: str
    query: str
    status: str
    message: str
    report_md: str = ""
    subtasks: list[str] = []
    source_urls: list[str] = []
    evidence: list[dict[str, Any]] = []
    gaps: list[str] = []
    contradictions: list[dict[str, Any]] = []
    created_at: str | None = None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/health", tags=["meta"])
async def health() -> dict[str, Any]:
    """Liveness and frontend configuration probe."""
    return {"status": "ok", "mock_mode": settings.mock_mode}


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"message": "Autonomous Research Agent API", "docs": "/docs"}


@app.post("/research", response_model=ResearchResponse, tags=["research"])
async def start_research(req: ResearchRequest, request: Request) -> ResearchResponse:
    """
    Start a research session.

    * If MOCK_MODE=true (or req.mock=true), returns a deterministic mock response
      immediately — no external API keys required.
    * If MOCK_MODE=false (and req.mock != true), runs the full LangGraph research
      workflow using the configured LLM and search providers.
    """
    if not req.query.strip():
        raise HTTPException(status_code=422, detail="query must not be empty")

    use_mock = req.mock if req.mock is not None else settings.mock_mode
    logger.info("Research request: %r  use_mock=%s", req.query, use_mock)

    if use_mock:
        # ── Mock path (no external API calls) ───────────────────────────────
        result = mock_research_response(req.query)
        session_id = result["session_id"]
        result["created_at"] = datetime.now(timezone.utc).isoformat()
        result["user_id"] = request.state.user["id"]
        result["user_id"] = request.state.user["id"]
        _sessions[session_id] = result

        # Best-effort persistence to SQLite
        try:
            async with aiosqlite.connect(DB_PATH) as db:
                await save_session_results(db, session_id=session_id, data=result, user_id=request.state.user["id"])
        except Exception as exc:
            logger.debug("Mock session DB persistence skipped: %s", exc)

        evidence = result.get("evidence", [])
        source_urls = [e["source_url"] for e in evidence if e.get("source_url")]

        return ResearchResponse(
            session_id=session_id,
            query=req.query,
            status="done",
            message="Research completed (mock mode)",
            report_md=result.get("report_md", ""),
            subtasks=result.get("subtasks", []),
            source_urls=source_urls,
            evidence=evidence,
            gaps=result.get("gaps", []),
            contradictions=result.get("contradictions", []),
            created_at=result.get("created_at"),
        )

    # ── Real path (LangGraph workflow) ──────────────────────────────────────
    try:
        from agent.graph import run_research_workflow
        from agent.llm_adapter import get_llm_adapter
        from agent.search_adapter import get_search_provider

        try:
            llm = get_llm_adapter()
            search_provider = get_search_provider()
        except (RuntimeError, ValueError) as exc:
            logger.error("Configuration / credential error: %s", exc)
            raise HTTPException(
                status_code=503,
                detail=f"External AI or search service unavailable or unconfigured: {exc}",
            ) from exc

        session_id = str(uuid.uuid4())
        logger.info("Starting real workflow for session %s (query: %r)", session_id, req.query)
        now_iso = datetime.now(timezone.utc).isoformat()

        # Connect to DB for audit logging and foreign key validity
        db_conn = None
        try:
            db_conn = await aiosqlite.connect(DB_PATH)
            db_conn.row_factory = aiosqlite.Row
            await create_session_record(
                db_conn, session_id=session_id, query=req.query, status="running", user_id=request.state.user["id"]
            )
        except Exception as exc:
            logger.warning("DB session init skipped: %s", exc)
            if db_conn:
                await db_conn.close()
                db_conn = None

        try:
            final_state = await run_research_workflow(
                query=req.query,
                session_id=session_id,
                llm=llm,
                search_provider=search_provider,
                db=db_conn,
            )
        finally:
            if db_conn:
                await db_conn.close()

        raw_evidence = final_state.get("evidence", [])
        # Normalize evidence chunks for consistent API output
        normalized_evidence: list[dict[str, Any]] = []
        for chunk in raw_evidence:
            chunk_dict = dict(chunk)
            is_verified = bool(
                chunk_dict.get("verified") is True
                or chunk_dict.get("verification_label") == "supported"
            )
            chunk_dict["verified"] = is_verified
            normalized_evidence.append(chunk_dict)

        source_urls = list(dict.fromkeys(
            e["source_url"] for e in normalized_evidence if e.get("source_url")
        ))
        report_md = final_state.get("report_md", "")
        status = final_state.get("status", "done")
        gaps = final_state.get("gaps", [])
        subtasks = final_state.get("subtasks", [])
        contradictions = final_state.get("contradictions", [])

        result = {
            "session_id": session_id,
            "query": req.query,
            "status": status,
            "report_md": report_md,
            "subtasks": subtasks,
            "source_urls": source_urls,
            "evidence": normalized_evidence,
            "evidence_count": len(normalized_evidence),
            "search_iteration": final_state.get("search_iteration", 0),
            "gaps": gaps,
            "contradictions": contradictions,
            "errors": final_state.get("errors", []),
            "created_at": now_iso,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        _sessions[session_id] = result

        # Persist completed results to SQLite
        try:
            async with aiosqlite.connect(DB_PATH) as db:
                await save_session_results(db, session_id=session_id, data=result, user_id=request.state.user["id"])
        except Exception as exc:
            logger.warning("DB save for completed session %s failed: %s", session_id, exc)

        message = "Research completed"
        if not normalized_evidence and gaps:
            message = "Research completed with evidence gaps (no verified evidence found)"

        return ResearchResponse(
            session_id=session_id,
            query=req.query,
            status=status,
            message=message,
            report_md=report_md,
            subtasks=subtasks,
            source_urls=source_urls,
            evidence=normalized_evidence,
            gaps=gaps,
            contradictions=contradictions,
            created_at=now_iso,
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Workflow failed for query %r: %s", req.query, exc)
        raise HTTPException(
            status_code=500, detail=f"Research workflow failed: {exc}"
        ) from exc


@app.get("/research/{session_id}", tags=["research"])
async def get_research(session_id: str, request: Request) -> dict[str, Any]:
    """Retrieve a completed research session by ID."""
    session = _sessions.get(session_id)
    if session is not None and session.get("user_id") == request.state.user["id"]:
        return session

    try:
        db_session = await fetch_session_from_db(session_id, user_id=request.state.user["id"])
        if db_session is not None:
            return db_session
    except Exception as exc:
        logger.warning("DB fetch for session %s failed: %s", session_id, exc)

    raise HTTPException(status_code=404, detail="Session not found")


@app.get("/sessions", tags=["research"])
async def list_sessions(request: Request) -> dict[str, Any]:
    """List persisted research sessions, including sessions from earlier runs."""
    try:
        if DB_PATH.exists():
            async with aiosqlite.connect(DB_PATH) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    """SELECT id AS session_id, query, status, created_at, updated_at
                       FROM research_sessions WHERE user_id = ? ORDER BY created_at DESC LIMIT 100""", (request.state.user["id"],)
                ) as cursor:
                    rows = await cursor.fetchall()
            sessions = [dict(row) for row in rows]
            return {"count": len(sessions), "sessions": sessions}
    except Exception as exc:
        logger.warning("Could not list persisted research sessions: %s", exc)

    sessions = [
        {"session_id": key, "query": value.get("query", ""), "status": value.get("status", "unknown")}
        for key, value in _sessions.items() if value.get("user_id") == request.state.user["id"]
    ]
    return {"count": len(sessions), "sessions": sessions}


# ---------------------------------------------------------------------------
# Literature Search
# ---------------------------------------------------------------------------
class LiteratureSearchRequest(BaseModel):
    query: str
    limit: int = Field(default=20, ge=1, le=100)
    mock: bool | None = None
    sources: list[str] | None = None  # ["semantic_scholar", "arxiv", "crossref", "openalex"]


@app.post("/literature/search", tags=["literature"])
async def literature_search(req: LiteratureSearchRequest) -> dict[str, Any]:
    """Search academic literature across multiple sources (Semantic Scholar, arXiv, CrossRef, OpenAlex)."""
    if not req.query.strip():
        raise HTTPException(status_code=422, detail="query must not be empty")
    use_mock = req.mock if req.mock is not None else settings.mock_mode
    try:
        from backend.literature_search import search_papers
        papers = await search_papers(
            query=req.query.strip(),
            limit=req.limit,
            mock_mode=use_mock,
            sources=req.sources,
        )
        return {"query": req.query, "count": len(papers), "papers": papers}
    except Exception as exc:
        logger.exception("Literature search failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Literature search failed: {exc}") from exc


# ---------------------------------------------------------------------------
# Citation Manager
# ---------------------------------------------------------------------------
@app.get("/citations", tags=["citations"])
async def get_citations(request: Request, limit: int = 100) -> dict[str, Any]:
    """List all saved citations."""
    from backend.citation_manager import list_citations
    citations = await list_citations(limit=limit, user_id=request.state.user["id"])
    return {"count": len(citations), "citations": citations}


@app.post("/citations", tags=["citations"])
async def create_citation(citation: dict[str, Any], request: Request) -> dict[str, Any]:
    """Save a citation to the library."""
    from backend.citation_manager import save_citation
    cid = await save_citation(citation, user_id=request.state.user["id"])
    return {"id": cid, "status": "saved"}


@app.delete("/citations/{citation_id}", tags=["citations"])
async def remove_citation(citation_id: str, request: Request) -> dict[str, Any]:
    """Delete a citation from the library."""
    from backend.citation_manager import delete_citation
    deleted = await delete_citation(citation_id, user_id=request.state.user["id"])
    if not deleted:
        raise HTTPException(status_code=404, detail="Citation not found")
    return {"status": "deleted", "id": citation_id}


# ---------------------------------------------------------------------------
# PDF Processor
# ---------------------------------------------------------------------------
from fastapi import UploadFile, File  # noqa: E402

@app.post("/pdf/upload", tags=["pdf"])
async def upload_pdf(request: Request, file: UploadFile = File(...)) -> dict[str, Any]:
    """Upload a PDF and extract its text content."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="Only PDF files are accepted")
    pdf_bytes = await file.read()
    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(status_code=422, detail="Uploaded file is not a valid PDF document")
    if len(pdf_bytes) > 50 * 1024 * 1024:  # 50 MB limit
        raise HTTPException(status_code=413, detail="PDF file too large (max 50 MB)")
    try:
        from backend.pdf_processor import save_pdf_document
        doc = await save_pdf_document(filename=file.filename, pdf_bytes=pdf_bytes, user_id=request.state.user["id"])
        return doc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("PDF upload failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"PDF processing failed: {exc}") from exc


@app.get("/pdf/documents", tags=["pdf"])
async def list_pdf_docs(request: Request) -> dict[str, Any]:
    """List all uploaded PDF documents."""
    from backend.pdf_processor import list_pdf_documents
    docs = await list_pdf_documents(user_id=request.state.user["id"])
    return {"count": len(docs), "documents": docs}


class PDFChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    mock: bool | None = None


@app.get("/pdf/{doc_id}", tags=["pdf"])
async def get_pdf_doc(doc_id: str, request: Request) -> dict[str, Any]:
    """Return extracted text for the selected PDF document."""
    from backend.pdf_processor import get_pdf_document
    document = await get_pdf_document(doc_id, user_id=request.state.user["id"])
    if document is None:
        raise HTTPException(status_code=404, detail="PDF document not found")
    return document


@app.post("/pdf/{doc_id}/chat", tags=["pdf"])
async def chat_pdf(doc_id: str, req: PDFChatRequest, request: Request) -> dict[str, Any]:
    """Chat with a PDF document using AI."""
    use_mock = req.mock if req.mock is not None else settings.mock_mode
    from backend.pdf_processor import chat_with_pdf, get_chat_history, get_pdf_document
    if not req.message.strip():
        raise HTTPException(status_code=422, detail="message must not be empty")
    if await get_pdf_document(doc_id, user_id=request.state.user["id"]) is None:
        raise HTTPException(status_code=404, detail="PDF document not found")
    response = await chat_with_pdf(doc_id=doc_id, user_message=req.message.strip(), mock_mode=use_mock, user_id=request.state.user["id"])
    history = await get_chat_history(doc_id, limit=40)
    return {"response": response, "history": history}


@app.get("/pdf/{doc_id}/chat", tags=["pdf"])
async def get_pdf_chat_history(doc_id: str, request: Request) -> dict[str, Any]:
    """Retrieve chat history for a PDF document."""
    from backend.pdf_processor import get_chat_history
    from backend.pdf_processor import get_pdf_document
    if await get_pdf_document(doc_id, user_id=request.state.user["id"]) is None:
        raise HTTPException(status_code=404, detail="PDF document not found")
    history = await get_chat_history(doc_id, limit=40)
    return {"doc_id": doc_id, "history": history}


# ---------------------------------------------------------------------------
# Literature Review Generator
# ---------------------------------------------------------------------------
class LiteratureReviewRequest(BaseModel):
    topic: str
    papers: list[dict[str, Any]]  # list of paper dicts with title + abstract
    style: str = "thematic"       # thematic | chronological | methodological
    mock: bool | None = None


@app.post("/literature/review", tags=["literature"])
async def generate_literature_review(req: LiteratureReviewRequest, request: Request) -> dict[str, Any]:
    """Generate a structured literature review from a set of papers using Gemini."""
    if not req.topic.strip():
        raise HTTPException(status_code=422, detail="topic must not be empty")
    if not req.papers:
        raise HTTPException(status_code=422, detail="At least one paper is required")

    use_mock = req.mock if req.mock is not None else settings.mock_mode

    if use_mock:
        review_md = _mock_literature_review(req.topic, req.papers, req.style)
    else:
        review_md = await _generate_review_with_gemini(req.topic, req.papers, req.style)

    # Persist
    rev_id = str(uuid.uuid4())
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            import json as _json
            await db.execute(
                "INSERT INTO literature_reviews (id, topic, paper_ids, review_md, user_id) VALUES (?, ?, ?, ?, ?)",
                (rev_id, req.topic, _json.dumps([p.get("doi", p.get("title", "")) for p in req.papers]), review_md, request.state.user["id"]),
            )
            await db.commit()
    except Exception as exc:
        logger.warning("Literature review DB save failed: %s", exc)

    return {"id": rev_id, "topic": req.topic, "review_md": review_md}


def _mock_literature_review(
    topic: str,
    papers: list[dict[str, Any]],
    style: str = "thematic",
) -> str:
    """Return a transparent evidence inventory instead of fabricated synthesis."""
    paper_sections = []
    for index, paper in enumerate(papers, start=1):
        authors = ", ".join(paper.get("authors", [])) or "Authors not supplied"
        abstract = (paper.get("abstract") or "").strip()
        paper_sections.append(
            f"### {index}. {paper.get('title', 'Untitled')}\n"
            f"**Authors:** {authors}\n"
            f"**Year:** {paper.get('year') or 'Not supplied'}\n"
            f"**Venue:** {paper.get('venue') or 'Not supplied'}\n\n"
            f"**Abstract supplied:** {abstract if abstract else 'No abstract was supplied.'}"
        )

    guidance = {
        "thematic": "Group the selected papers by recurring research questions, methods, and findings.",
        "chronological": "Arrange the selected papers by publication year and explain how the work develops over time.",
        "methodological": "Compare the selected papers' datasets, methods, evaluation protocols, and limitations.",
    }.get(style, "Organize the selected papers and compare their evidence.")

    return (
        f"# Literature Review Evidence Inventory: {topic}\n\n"
        "## Mock-mode notice\n\n"
        "This is an evidence inventory, not an AI-generated literature review. "
        "Mock mode does not infer findings, agreement, contradictions, or research gaps. "
        "Only the metadata and abstracts supplied with the selected references are shown.\n\n"
        f"## Selected papers ({len(papers)})\n\n"
        + "\n\n".join(paper_sections)
        + "\n\n## Suggested organization\n\n"
        + f"**{style.title()} approach:** {guidance}\n\n"
        + "## Analysis still required\n\n"
        "A real synthesis should compare claims against the full papers, verify methods and results, "
        "and cite the exact supporting passages. Run with a configured live model to request that analysis.\n"
    )


async def _generate_review_with_gemini(
    topic: str,
    papers: list[dict[str, Any]],
    style: str,
) -> str:
    """Call Gemini to generate a structured literature review."""
    from google import genai
    from google.genai import types
    from backend.config import settings

    paper_summaries = "\n\n".join(
        f"Paper {i+1}: {p.get('title', 'Untitled')} ({p.get('year', 'n.d.')})\n"
        f"Authors: {', '.join(p.get('authors', []))}\n"
        f"Abstract: {(p.get('abstract', ''))[:500]}"
        for i, p in enumerate(papers[:10])
    )

    prompt = f"""Write a comprehensive academic literature review on the topic: "{topic}"

Organization style: {style}

Papers to synthesise:
{paper_summaries}

Structure the review with:
1. Abstract (150 words)
2. Introduction
3. Thematic analysis (3-4 themes with subsections)
4. Research gaps and future directions
5. Conclusion
6. References (numbered list)

Use academic prose. Cite papers as [1], [2], etc. Be specific about findings."""

    client = genai.Client(api_key=settings.gemini_api_key)
    response = await client.aio.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.4,
            max_output_tokens=4096,
        ),
    )
    return response.text or "Literature review generation failed."


# ---------------------------------------------------------------------------
# Research Reproducibility Twin
# ---------------------------------------------------------------------------
class ReproducibilityAuditRequest(BaseModel):
    document_id: str = Field(min_length=1, max_length=80)
    repository_url: str = Field(min_length=10, max_length=500)


@app.post("/reproducibility/audit", tags=["reproducibility"])
async def audit_reproducibility(req: ReproducibilityAuditRequest, request: Request) -> dict[str, Any]:
    """Compare extracted paper methodology against a public GitHub repository.

    The repository is inspected through GitHub's API. No repository code is run.
    """
    if not req.document_id.strip() or not req.repository_url.strip():
        raise HTTPException(status_code=422, detail="A PDF document and GitHub repository URL are required")

    from backend.pdf_processor import get_pdf_document
    from backend.reproducibility import RepositoryAuditError, run_reproducibility_audit

    document = await get_pdf_document(req.document_id.strip(), user_id=request.state.user["id"])
    if document is None:
        raise HTTPException(status_code=404, detail="PDF document not found")

    try:
        result = await run_reproducibility_audit(
            paper_text=document.get("full_text", ""),
            repository_url=req.repository_url.strip(),
        )
        result["paper"] = {
            "document_id": document["id"],
            "title": document.get("title") or document.get("filename") or "Uploaded paper",
            "filename": document.get("filename"),
        }
        return result
    except RepositoryAuditError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        from httpx import HTTPError
        if isinstance(exc, HTTPError):
            logger.warning("GitHub request failed during reproducibility audit: %s", exc)
            raise HTTPException(
                status_code=502,
                detail="Could not reach GitHub. Check your connection and try again.",
            ) from exc
        logger.exception("Reproducibility audit failed: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="The reproducibility audit could not be completed.",
        ) from exc
