import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import aiosqlite

logger = logging.getLogger(__name__)

DB_PATH = Path("data/research.db")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


async def get_db():
    """Dependency-injectable async connection (used by FastAPI routes)."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = await aiosqlite.connect(DB_PATH)
    conn.row_factory = aiosqlite.Row
    try:
        yield conn
    finally:
        await conn.close()


async def init_db(db_path: Path | str = DB_PATH) -> None:
    """Run once at application startup to create tables and apply migrations safely."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(path) as conn:
        conn.row_factory = aiosqlite.Row
        ddl_001 = Path("migrations/001_init.sql").read_text(encoding="utf-8")
        await conn.executescript(ddl_001)
        await conn.commit()

        # Check if migration 002 has been applied
        await conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at TEXT)"
        )
        async with conn.execute("SELECT 1 FROM schema_migrations WHERE version = '002'") as cursor:
            applied = await cursor.fetchone()

        if not applied and Path("migrations/002_verification.sql").exists():
            try:
                ddl_002 = Path("migrations/002_verification.sql").read_text(encoding="utf-8")
                await conn.executescript(ddl_002)
                await conn.commit()
            except Exception as exc:
                logger.warning("Migration 002 skipped or already partially present: %s", exc)

        # Migration 003 — platform tables (citations, pdf_documents, etc.)
        async with conn.execute("SELECT 1 FROM schema_migrations WHERE version = '003'") as cursor:
            applied_003 = await cursor.fetchone()

        if not applied_003 and Path("migrations/003_platform.sql").exists():
            try:
                ddl_003 = Path("migrations/003_platform.sql").read_text(encoding="utf-8")
                await conn.executescript(ddl_003)
                await conn.execute(
                    "INSERT OR IGNORE INTO schema_migrations (version, applied_at) VALUES ('003', ?)",
                    (datetime.now(timezone.utc).isoformat(),),
                )
                await conn.commit()
                logger.info("Migration 003 (platform tables) applied successfully")
            except Exception as exc:
                logger.warning("Migration 003 skipped or already partially present: %s", exc)

        # Migration 004 — authentication and per-user ownership.
        async with conn.execute("SELECT 1 FROM schema_migrations WHERE version = '004'") as cursor:
            applied_004 = await cursor.fetchone()
        if not applied_004 and Path("migrations/004_auth.sql").exists():
            ddl_004 = Path("migrations/004_auth.sql").read_text(encoding="utf-8")
            await conn.executescript(ddl_004)
            await conn.execute("INSERT OR IGNORE INTO schema_migrations (version, applied_at) VALUES ('004', ?)", (datetime.now(timezone.utc).isoformat(),))
            await conn.commit()
            logger.info("Migration 004 (authentication) applied successfully")


async def create_session_record(
    conn: aiosqlite.Connection,
    session_id: str,
    query: str,
    status: str = "running",
    user_id: str | None = None,
) -> None:
    """Insert initial session record so foreign keys in audit_events and evidence_chunks are valid."""
    now_iso = _now()
    await conn.execute(
        """
        INSERT INTO research_sessions (id, query, status, created_at, updated_at, user_id)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            status = excluded.status,
            updated_at = excluded.updated_at,
            user_id = COALESCE(research_sessions.user_id, excluded.user_id)
        """,
        (session_id, query, status, now_iso, now_iso, user_id),
    )
    await conn.commit()


async def save_session_results(
    conn: aiosqlite.Connection,
    session_id: str,
    data: dict[str, Any],
    user_id: str | None = None,
) -> None:
    """Persist session summary and evidence chunks to the database."""
    now_iso = _now()
    subtasks_json = json.dumps(data.get("subtasks", []))
    gaps_json = json.dumps(data.get("gaps", []))
    report_md = data.get("report_md", "")
    status = data.get("status", "done")
    query = data.get("query", "")

    await conn.execute(
        """
        INSERT INTO research_sessions (id, query, status, subtasks, gaps, report_md, updated_at, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            status = excluded.status,
            subtasks = excluded.subtasks,
            gaps = excluded.gaps,
            report_md = excluded.report_md,
            updated_at = excluded.updated_at,
            user_id = COALESCE(research_sessions.user_id, excluded.user_id)
        """,
        (session_id, query, status, subtasks_json, gaps_json, report_md, now_iso, user_id),
    )

    evidence_list = data.get("evidence", [])
    for chunk in evidence_list:
        chunk_id = chunk.get("id") or str(uuid.uuid4())
        is_verified = 1 if (
            chunk.get("verified") is True
            or chunk.get("verification_label") == "supported"
        ) else 0
        contradicts_json = json.dumps(chunk.get("contradicts", []))
        created_at = chunk.get("created_at") or chunk.get("retrieved_at") or now_iso

        await conn.execute(
            """
            INSERT INTO evidence_chunks (
                id, session_id, claim, snippet, source_url, source_title, verified, contradicts, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                claim = excluded.claim,
                snippet = excluded.snippet,
                source_url = excluded.source_url,
                source_title = excluded.source_title,
                verified = excluded.verified,
                contradicts = excluded.contradicts
            """,
            (
                chunk_id,
                session_id,
                chunk.get("claim", ""),
                chunk.get("snippet", ""),
                chunk.get("source_url", ""),
                chunk.get("source_title", ""),
                is_verified,
                contradicts_json,
                created_at,
            ),
        )

    await conn.commit()


async def fetch_session_from_db(
    session_id: str,
    db_path: Path | str = DB_PATH,
    user_id: str | None = None,
) -> dict[str, Any] | None:
    """Load a session and its evidence chunks from SQLite."""
    path = Path(db_path)
    if not path.exists():
        return None

    async with aiosqlite.connect(path) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            "SELECT * FROM research_sessions WHERE id = ? AND (? IS NULL OR user_id = ?)", (session_id, user_id, user_id)
        ) as cursor:
            row = await cursor.fetchone()
            if not row:
                return None
            session = dict(row)

        session["session_id"] = session["id"]
        session["subtasks"] = json.loads(session["subtasks"]) if session.get("subtasks") else []
        session["gaps"] = json.loads(session["gaps"]) if session.get("gaps") else []

        async with conn.execute(
            "SELECT * FROM evidence_chunks WHERE session_id = ?", (session_id,)
        ) as cursor:
            chunk_rows = await cursor.fetchall()
            evidence = []
            for c in chunk_rows:
                cd = dict(c)
                cd["verified"] = bool(cd.get("verified", 0))
                cd["contradicts"] = (
                    json.loads(cd["contradicts"]) if cd.get("contradicts") else []
                )
                evidence.append(cd)
            session["evidence"] = evidence
            session["source_urls"] = list(dict.fromkeys(
                e["source_url"] for e in evidence if e.get("source_url")
            ))
            session["contradictions"] = []

        return session
