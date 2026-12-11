"""
backend/pdf_processor.py
PDF upload, text extraction, and AI-powered document Q&A.

Uses PyMuPDF (fitz) for text extraction with graceful fallback to
pdfminer.six or plain text if unavailable.
"""
from __future__ import annotations

import json
import logging
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import aiosqlite

from backend.database import DB_PATH

logger = logging.getLogger(__name__)

# Try to import PDF parsers — both are optional; we degrade gracefully
_PYMUPDF_AVAILABLE = False
_PDFMINER_AVAILABLE = False

try:
    try:
        import pymupdf as fitz  # Modern PyMuPDF import
    except ImportError:
        import fitz  # Legacy fallback
    _PYMUPDF_AVAILABLE = True
except ImportError:
    pass

try:
    from io import StringIO
    from pdfminer.high_level import extract_text_to_fp  # noqa: F401
    _PDFMINER_AVAILABLE = True
except ImportError:
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Text extraction
# ---------------------------------------------------------------------------

def extract_text_from_bytes(pdf_bytes: bytes) -> tuple[str, int]:
    """
    Extract plain text and page count from raw PDF bytes.

    Returns:
        (full_text, page_count)
    """
    if _PYMUPDF_AVAILABLE:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        pages = [doc[i].get_text() for i in range(len(doc))]
        return "\n\n".join(pages), len(doc)

    if _PDFMINER_AVAILABLE:
        import io
        from pdfminer.high_level import extract_text
        text = extract_text(io.BytesIO(pdf_bytes))
        # Rough page count: pdfminer inserts \x0c between pages
        page_count = text.count("\x0c") + 1
        return text.replace("\x0c", "\n\n"), page_count

    raise RuntimeError(
        "No PDF parser available. Install PyMuPDF: pip install pymupdf"
    )



def select_relevant_context(
    text: str,
    question: str,
    *,
    max_chars: int = 15_000,
    max_chunks: int = 12,
) -> str:
    """Select relevant, bounded passages from the complete extracted document.

    Long paragraphs are split into sentence-sized chunks before ranking so a
    large opening paragraph cannot consume the entire context window and hide
    a relevant passage much later in the paper. This remains lexical retrieval,
    not semantic/vector RAG.
    """
    if not text.strip() or max_chars <= 0 or max_chunks <= 0:
        return ""

    stop_words = {
        "a", "about", "after", "again", "also", "among", "an", "and", "any",
        "are", "as", "at", "be", "because", "been", "before", "being",
        "between", "by", "can", "could", "did", "do", "does", "for", "from",
        "how", "in", "into", "is", "it", "its", "may", "more", "most", "of",
        "on", "or", "other", "our", "over", "should", "that", "the", "their",
        "there", "these", "they", "this", "those", "through", "to", "under",
        "use", "used", "using", "was", "we", "were", "what", "when", "where",
        "which", "while", "who", "why", "with", "would", "you", "your",
    }
    terms = {
        token.lower()
        for token in re.findall(r"[A-Za-z0-9][A-Za-z0-9_-]{1,}", question)
        if token.lower() not in stop_words
    }

    paragraphs = [
        re.sub(r"\s+", " ", part).strip()
        for part in re.split(r"\n\s*\n+", text)
        if part.strip()
    ]
    if not paragraphs:
        paragraphs = [re.sub(r"\s+", " ", text).strip()]

    # Keep chunks small and independently rankable, even when PDF extraction
    # has flattened an entire page or section into one giant paragraph.
    chunks: list[str] = []
    max_chunk_chars = 1_200
    for paragraph in paragraphs:
        sentences = re.split(r"(?<=[.!?])\s+", paragraph)
        current = ""
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(sentence) > max_chunk_chars:
                words = sentence.split()
                sentence_parts: list[str] = []
                part = ""
                for word in words:
                    candidate = (part + " " + word).strip()
                    if len(candidate) > max_chunk_chars and part:
                        sentence_parts.append(part)
                        part = word
                    else:
                        part = candidate
                if part:
                    sentence_parts.append(part)
                sentences_to_add = sentence_parts
            else:
                sentences_to_add = [sentence]

            for piece in sentences_to_add:
                candidate = (current + " " + piece).strip()
                if current and len(candidate) > max_chunk_chars:
                    chunks.append(current)
                    current = piece
                else:
                    current = candidate
        if current:
            chunks.append(current)

    if not chunks:
        return ""

    ranked: list[tuple[int, int, str]] = []
    for index, chunk in enumerate(chunks):
        words = {
            token.lower()
            for token in re.findall(r"[A-Za-z0-9][A-Za-z0-9_-]{1,}", chunk)
        }
        ranked.append((len(terms & words), index, chunk))

    if not terms or max((item[0] for item in ranked), default=0) == 0:
        selected = ranked[:max_chunks]
    else:
        # Do not let zero-score opening paragraphs evict high-relevance
        # passages merely because the final output is restored to source order.
        candidates = [item for item in ranked if item[0] > 0]
        candidates.sort(key=lambda item: (-item[0], item[1]))
        selected = []
        used = 0
        for item in candidates:
            passage_length = len(f"[Passage {item[1] + 1}] {item[2]}") + 2
            if len(selected) >= max_chunks:
                break
            if used + passage_length > max_chars and selected:
                continue
            if passage_length > max_chars:
                continue
            selected.append(item)
            used += passage_length
        selected.sort(key=lambda item: item[1])

    output: list[str] = []
    used = 0
    for _, index, chunk in selected:
        passage = f"[Passage {index + 1}] {chunk}"
        remaining = max_chars - used
        if remaining <= 0:
            break
        if len(passage) > remaining:
            passage = passage[:remaining].rsplit(" ", 1)[0]
        if passage:
            output.append(passage)
            used += len(passage) + 2
    return "\n\n".join(output)

def _extract_abstract(text: str) -> str:
    """Heuristically extract the abstract from extracted PDF text."""
    patterns = [
        r"(?i)abstract\s*[\n:—\-]+\s*(.{100,2000}?)(?=\n\n|\n(?:1\.|introduction|keywords))",
        r"(?i)abstract\s*\n(.+?)(?=\n\n)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.DOTALL)
        if m:
            return m.group(1).strip()[:1200]
    # Fallback: first 500 chars after skipping the title area
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    body_lines = lines[3:20]  # skip title/author lines
    return " ".join(body_lines)[:800]


def _extract_title(text: str, filename: str) -> str:
    """Heuristically extract the paper title from the first lines of text."""
    lines = [l.strip() for l in text.split("\n") if len(l.strip()) > 10]
    # The title is typically the first substantial line (not all-caps header, not a date)
    for line in lines[:8]:
        if len(line) > 20 and not re.match(r"^\d", line):
            return line[:200]
    return Path(filename).stem.replace("_", " ").replace("-", " ").title()


def _extract_authors_hint(text: str) -> list[str]:
    """Very rough author extraction — best-effort from first page lines."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    # Authors often appear in lines 2-8 after the title
    candidate_lines = lines[1:6]
    authors = []
    for line in candidate_lines:
        # Lines with "@" are email lines — skip
        if "@" in line or len(line) > 120:
            continue
        # Lines with comma-separated capitalised names
        parts = [p.strip() for p in re.split(r",|;|and|\n", line) if p.strip()]
        if all(re.match(r"^[A-Z][a-z]", p) for p in parts if p):
            authors.extend(parts)
    return authors[:8]


# ---------------------------------------------------------------------------
# Database persistence
# ---------------------------------------------------------------------------

async def save_pdf_document(
    filename: str,
    pdf_bytes: bytes,
    db_path: Path = DB_PATH,
    user_id: str | None = None,
) -> dict[str, Any]:
    """
    Extract text from PDF bytes, persist to database, and return the doc record.
    """
    full_text, page_count = extract_text_from_bytes(pdf_bytes)
    title = _extract_title(full_text, filename)
    abstract = _extract_abstract(full_text)
    authors = _extract_authors_hint(full_text)

    doc_id = str(uuid.uuid4())
    now = _now()

    async with aiosqlite.connect(db_path) as conn:
        await conn.execute(
            """
            INSERT INTO pdf_documents
                (id, filename, file_size, title, authors, abstract, full_text, page_count, metadata, created_at, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                doc_id,
                filename,
                len(pdf_bytes),
                title,
                json.dumps(authors),
                abstract,
                full_text,
                page_count,
                json.dumps({"extracted_at": now}),
                now,
                user_id,
            ),
        )
        await conn.commit()

    return {
        "id": doc_id,
        "filename": filename,
        "title": title,
        "authors": authors,
        "abstract": abstract,
        "page_count": page_count,
        "file_size": len(pdf_bytes),
        "created_at": now,
    }


async def get_pdf_document(doc_id: str, db_path: Path = DB_PATH, user_id: str | None = None) -> dict[str, Any] | None:
    """Retrieve a PDF document record including full text."""
    if not db_path.exists():
        return None
    async with aiosqlite.connect(db_path) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            "SELECT * FROM pdf_documents WHERE id = ? AND (? IS NULL OR user_id = ?)", (doc_id, user_id, user_id)
        ) as cur:
            row = await cur.fetchone()
    if not row:
        return None
    d = dict(row)
    d["authors"] = json.loads(d.get("authors") or "[]")
    d["metadata"] = json.loads(d.get("metadata") or "{}")
    return d


async def list_pdf_documents(limit: int = 50, db_path: Path = DB_PATH, user_id: str | None = None) -> list[dict[str, Any]]:
    """List PDF documents without full_text to keep response small."""
    if not db_path.exists():
        return []
    async with aiosqlite.connect(db_path) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            """SELECT id, filename, title, authors, abstract, page_count, file_size, created_at
               FROM pdf_documents WHERE (? IS NULL OR user_id = ?) ORDER BY created_at DESC LIMIT ?""",
            (user_id, user_id, limit),
        ) as cur:
            rows = await cur.fetchall()
    results = []
    for row in rows:
        d = dict(row)
        d["authors"] = json.loads(d.get("authors") or "[]")
        results.append(d)
    return results


async def save_chat_message(
    doc_id: str,
    role: str,
    content: str,
    db_path: Path = DB_PATH,
) -> None:
    """Persist a chat message for a PDF Q&A session."""
    async with aiosqlite.connect(db_path) as conn:
        await conn.execute(
            "INSERT INTO pdf_chat_messages (doc_id, role, content) VALUES (?, ?, ?)",
            (doc_id, role, content),
        )
        await conn.commit()


async def get_chat_history(
    doc_id: str,
    limit: int = 40,
    db_path: Path = DB_PATH,
) -> list[dict[str, Any]]:
    """Retrieve chat history for a PDF document."""
    if not db_path.exists():
        return []
    async with aiosqlite.connect(db_path) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            """SELECT role, content, created_at FROM pdf_chat_messages
               WHERE doc_id = ? ORDER BY id DESC LIMIT ?""",
            (doc_id, limit),
        ) as cur:
            rows = await cur.fetchall()
    return [dict(r) for r in reversed(rows)]


# ---------------------------------------------------------------------------
# AI Chat helper (called from FastAPI route)
# ---------------------------------------------------------------------------

async def chat_with_pdf(
    doc_id: str,
    user_message: str,
    db_path: Path = DB_PATH,
    mock_mode: bool = False,
    user_id: str | None = None,
) -> str:
    """
    Answer a user question about a PDF document using Gemini.

    Returns the assistant response string.
    """
    doc = await get_pdf_document(doc_id, db_path, user_id)
    if not doc:
        return "Document not found. Please upload it again."

    full_text = doc.get("full_text", "")
    # Retrieve relevant passages across the complete extracted document.
    context = select_relevant_context(full_text, user_message, max_chars=15_000)
    history = await get_chat_history(doc_id, limit=10, db_path=db_path)

    if mock_mode:
        # Mock mode performs retrieval only; it must not pretend to generate an AI answer.
        response = (
            "Mock mode — retrieved text only (not an AI-generated answer).\n\n"
            + (context if context else "No relevant extracted text was found for this question. Try different keywords.")
        )
        await save_chat_message(doc_id, "user", user_message, db_path)
        await save_chat_message(doc_id, "assistant", response, db_path)
        return response

    try:
        from google import genai
        from google.genai import types
        from backend.config import settings

        client = genai.Client(api_key=settings.gemini_api_key)

        # Build conversation history for the model
        history_parts = []
        for msg in history[-8:]:
            role = "user" if msg["role"] == "user" else "model"
            history_parts.append({"role": role, "parts": [{"text": msg["content"]}]})

        system_prompt = (
            f"You are an expert research assistant helping to analyse an academic PDF.\n\n"
            f"Document title: {doc['title']}\n"
            f"Authors: {', '.join(doc.get('authors', []))}\n\n"
            f"Retrieved document passages (lexical relevance; passage IDs refer to extracted-text order):\n{context}\n\n"
            f"Answer questions about this document clearly and concisely. "
            f"If the answer is not in the document, say so. "
            f"Cite specific sections or quotes where relevant."
        )

        contents = history_parts + [{"role": "user", "parts": [{"text": user_message}]}]

        response = await client.aio.models.generate_content(
            model="gemini-2.0-flash",
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=system_prompt),
        )
        answer = response.text or "No response generated."

    except Exception as exc:
        logger.error("PDF chat Gemini call failed: %s", exc)
        answer = f"I encountered an error processing your question: {exc}"

    await save_chat_message(doc_id, "user", user_message, db_path)
    await save_chat_message(doc_id, "assistant", answer, db_path)
    return answer
