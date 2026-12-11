"""
backend/citation_manager.py
Citation library — CRUD operations for saved academic papers.
Provides async helpers for saving, retrieving, deleting, and exporting citations.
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


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _generate_citation_key(title: str, authors: list[str], year: int | None) -> str:
    """Generate a BibTeX-style citation key like 'smith2024transformers'."""
    first_author = authors[0].split()[-1].lower() if authors else "unknown"
    first_author = re.sub(r"[^a-z]", "", first_author)[:12]
    yr = str(year)[-2:] if year else "xx"
    # first significant word of title
    stop_words = {"a", "an", "the", "of", "in", "on", "for", "and", "with", "to"}
    words = [w.lower() for w in re.split(r"\W+", title) if w and w.lower() not in stop_words]
    title_word = re.sub(r"[^a-z]", "", words[0])[:10] if words else "paper"
    return f"{first_author}{yr}{title_word}"


async def save_citation(
    citation: dict[str, Any],
    db_path: Path = DB_PATH,
    user_id: str | None = None,
) -> str:
    """Persist a citation to SQLite. Returns the citation ID."""
    cid = citation.get("id") or str(uuid.uuid4())
    authors = citation.get("authors", [])
    if isinstance(authors, str):
        authors = [a.strip() for a in authors.split(",") if a.strip()]
    tags = citation.get("tags", [])
    year = citation.get("year")
    citation_key = citation.get("citation_key") or _generate_citation_key(
        citation.get("title", ""), authors, year
    )
    now = _now()

    async with aiosqlite.connect(db_path) as conn:
        await conn.execute(
            """
            INSERT INTO citations (
                id, title, authors, abstract, venue, year, doi, arxiv_id,
                url, citation_key, tags, notes, source, created_at, updated_at, user_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                title       = excluded.title,
                authors     = excluded.authors,
                abstract    = excluded.abstract,
                venue       = excluded.venue,
                year        = excluded.year,
                doi         = excluded.doi,
                arxiv_id    = excluded.arxiv_id,
                url         = excluded.url,
                citation_key = excluded.citation_key,
                tags        = excluded.tags,
                notes       = excluded.notes,
                updated_at  = excluded.updated_at
            WHERE citations.user_id = excluded.user_id
            """,
            (
                cid,
                citation.get("title", "Untitled"),
                json.dumps(authors),
                citation.get("abstract", ""),
                citation.get("venue", ""),
                year,
                citation.get("doi", ""),
                citation.get("arxiv_id", ""),
                citation.get("url", ""),
                citation_key,
                json.dumps(tags),
                citation.get("notes", ""),
                citation.get("source", "manual"),
                now,
                now,
                user_id,
            ),
        )
        await conn.commit()

    logger.info("Saved citation %s: %s", cid, citation.get("title", ""))
    return cid


async def list_citations(
    limit: int = 100,
    db_path: Path = DB_PATH,
    user_id: str | None = None,
) -> list[dict[str, Any]]:
    """Return citations ordered by most recently saved."""
    if not db_path.exists():
        return []
    async with aiosqlite.connect(db_path) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            "SELECT * FROM citations WHERE (? IS NULL OR user_id = ?) ORDER BY created_at DESC LIMIT ?", (user_id, user_id, limit)
        ) as cur:
            rows = await cur.fetchall()
    results = []
    for row in rows:
        d = dict(row)
        d["authors"] = json.loads(d.get("authors") or "[]")
        d["tags"] = json.loads(d.get("tags") or "[]")
        results.append(d)
    return results


async def delete_citation(citation_id: str, db_path: Path = DB_PATH, user_id: str | None = None) -> bool:
    """Delete a citation by ID. Returns True if deleted."""
    async with aiosqlite.connect(db_path) as conn:
        cur = await conn.execute("DELETE FROM citations WHERE id = ? AND (? IS NULL OR user_id = ?)", (citation_id, user_id, user_id))
        await conn.commit()
        return cur.rowcount > 0


async def get_citation(citation_id: str, db_path: Path = DB_PATH, user_id: str | None = None) -> dict[str, Any] | None:
    """Retrieve a single citation by ID."""
    if not db_path.exists():
        return None
    async with aiosqlite.connect(db_path) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            "SELECT * FROM citations WHERE id = ? AND (? IS NULL OR user_id = ?)", (citation_id, user_id, user_id)
        ) as cur:
            row = await cur.fetchone()
    if not row:
        return None
    d = dict(row)
    d["authors"] = json.loads(d.get("authors") or "[]")
    d["tags"] = json.loads(d.get("tags") or "[]")
    return d


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------

def _format_authors_apa(authors: list[str]) -> str:
    """Format author list in APA style."""
    if not authors:
        return "Unknown Author"
    parts = []
    for name in authors:
        tokens = name.strip().split()
        if len(tokens) > 1:
            last = tokens[-1]
            initials = ". ".join(t[0].upper() for t in tokens[:-1]) + "."
            parts.append(f"{last}, {initials}")
        else:
            parts.append(name)
    if len(parts) > 7:
        return ", ".join(parts[:6]) + ", ... " + parts[-1]
    return ", ".join(parts[:-1]) + (" & " + parts[-1] if len(parts) > 1 else parts[0])


def format_citation_apa(c: dict[str, Any]) -> str:
    """Format a citation dict as an APA 7th edition string."""
    authors = _format_authors_apa(c.get("authors", []))
    year = f"({c['year']})" if c.get("year") else "(n.d.)"
    title = c.get("title", "Untitled")
    venue = c.get("venue", "")
    doi = c.get("doi", "")
    doi_part = f" https://doi.org/{doi}" if doi and not doi.startswith("http") else (f" {doi}" if doi else "")
    return f"{authors} {year}. {title}. *{venue}*.{doi_part}"


def format_citation_mla(c: dict[str, Any]) -> str:
    """Format a citation dict as an MLA 9th edition string."""
    authors = c.get("authors", [])
    if not authors:
        author_str = "Unknown Author"
    elif len(authors) == 1:
        name = authors[0].strip().split()
        author_str = f"{name[-1]}, {' '.join(name[:-1])}" if len(name) > 1 else authors[0]
    else:
        name = authors[0].strip().split()
        first = f"{name[-1]}, {' '.join(name[:-1])}" if len(name) > 1 else authors[0]
        author_str = first + (f", and {authors[1]}" if len(authors) == 2 else ", et al.")

    title = f'"{c.get("title", "Untitled")}"'
    venue = f"*{c['venue']}*" if c.get("venue") else ""
    year = str(c.get("year", "n.d."))
    url = c.get("url", "") or (f"https://doi.org/{c['doi']}" if c.get("doi") else "")
    url_part = f" {url}." if url else ""
    return f"{author_str}. {title}. {venue}, {year}.{url_part}"


def format_citation_bibtex(c: dict[str, Any]) -> str:
    """Format a citation dict as a BibTeX entry."""
    key = c.get("citation_key", "unknown2024paper")
    authors = c.get("authors", [])
    author_str = " and ".join(authors) if authors else "Unknown Author"
    lines = [f"@article{{{key},"]
    lines.append(f'  author = {{{author_str}}},')
    lines.append(f'  title  = {{{c.get("title", "Untitled")}}},')
    if c.get("venue"):
        lines.append(f'  journal = {{{c["venue"]}}},')
    if c.get("year"):
        lines.append(f'  year   = {{{c["year"]}}},')
    if c.get("doi"):
        lines.append(f'  doi    = {{{c["doi"]}}},')
    if c.get("url"):
        lines.append(f'  url    = {{{c["url"]}}},')
    lines.append("}")
    return "\n".join(lines)


def generate_bibtex(citations: list[dict[str, Any]]) -> str:
    """Format multiple citations into a single BibTeX file content string."""
    return "\n\n".join(format_citation_bibtex(c) for c in citations)



def format_citation_chicago(c: dict[str, Any]) -> str:
    """Format a citation dict as a Chicago 17th edition note."""
    authors = c.get("authors", [])
    author_str = ", ".join(authors) if authors else "Unknown Author"
    title = f'"{c.get("title", "Untitled")}"'
    venue = f"*{c['venue']}*" if c.get("venue") else ""
    year = str(c.get("year", "n.d."))
    doi = c.get("doi", "")
    doi_part = f" https://doi.org/{doi}." if doi else ""
    return f"{author_str}. {title}. {venue} ({year}).{doi_part}"
