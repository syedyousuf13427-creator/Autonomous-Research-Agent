"""
frontend/db_reader.py
Safe, direct SQLite interface to data/research.db for instant historical session discovery,
audit trail retrieval, and real analytics aggregation.
"""
from __future__ import annotations

import json
import logging
import sqlite3
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

logger = logging.getLogger(__name__)
DB_PATH = Path("data/research.db")


def _get_connection() -> sqlite3.Connection | None:
    if not DB_PATH.exists():
        return None
    try:
        conn = sqlite3.connect(str(DB_PATH), timeout=5.0)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as exc:
        logger.debug("Failed to connect to SQLite DB: %s", exc)
        return None


def get_historical_summary() -> dict[str, Any]:
    """Retrieve high-level aggregate statistics across all recorded sessions."""
    conn = _get_connection()
    if not conn:
        return {
            "total_sessions": 0,
            "total_evidence": 0,
            "verified_count": 0,
            "verified_rate": 0.0,
            "total_gaps": 0,
            "unique_sources": 0,
        }

    try:
        cur = conn.cursor()
        cur.execute("SELECT count(*) FROM research_sessions")
        total_sessions = cur.fetchone()[0] or 0

        cur.execute("""
            SELECT 
                count(*) as total_ev,
                SUM(CASE WHEN verified = 1 OR verification_label = 'supported' THEN 1 ELSE 0 END) as verified_ev,
                COUNT(DISTINCT source_url) as unique_src
            FROM evidence_chunks
        """)
        ev_row = cur.fetchone()
        total_evidence = ev_row[0] or 0
        verified_count = ev_row[1] or 0
        unique_sources = ev_row[2] or 0

        verified_rate = (
            round((verified_count / total_evidence) * 100, 1)
            if total_evidence > 0
            else 0.0
        )

        return {
            "total_sessions": total_sessions,
            "total_evidence": total_evidence,
            "verified_count": verified_count,
            "verified_rate": verified_rate,
            "total_gaps": 0,
            "unique_sources": unique_sources,
        }
    except Exception as exc:
        logger.debug("Error computing historical summary: %s", exc)
        return {
            "total_sessions": 0,
            "total_evidence": 0,
            "verified_count": 0,
            "verified_rate": 0.0,
            "total_gaps": 0,
            "unique_sources": 0,
        }
    finally:
        conn.close()


def get_recent_sessions_db(limit: int = 30, search_query: str = "") -> list[dict[str, Any]]:
    """Fetch recent sessions with precomputed evidence counts and status."""
    conn = _get_connection()
    if not conn:
        return []

    try:
        cur = conn.cursor()
        sql = """
            SELECT 
                s.id as session_id,
                s.query,
                s.status,
                s.created_at,
                COUNT(e.id) as evidence_count,
                SUM(CASE WHEN e.verified = 1 OR e.verification_label = 'supported' THEN 1 ELSE 0 END) as verified_count
            FROM research_sessions s
            LEFT JOIN evidence_chunks e ON s.id = e.session_id
        """
        params: list[Any] = []
        if search_query.strip():
            sql += " WHERE s.query LIKE ? "
            params.append(f"%{search_query.strip()}%")

        sql += " GROUP BY s.id ORDER BY s.created_at DESC LIMIT ?"
        params.append(limit)

        cur.execute(sql, params)
        rows = cur.fetchall()

        results = []
        for r in rows:
            results.append({
                "session_id": r["session_id"],
                "query": r["query"] or "Untitled Query",
                "status": r["status"] or "done",
                "created_at": r["created_at"] or "",
                "evidence_count": r["evidence_count"] or 0,
                "verified_count": r["verified_count"] or 0,
            })
        return results
    except Exception as exc:
        logger.debug("Error querying recent sessions: %s", exc)
        return []
    finally:
        conn.close()


def get_session_by_id_db(session_id: str) -> dict[str, Any] | None:
    """Fetch complete session details from SQLite."""
    conn = _get_connection()
    if not conn:
        return None

    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM research_sessions WHERE id = ?", (session_id,))
        row = cur.fetchone()
        if not row:
            return None

        session = dict(row)
        session["session_id"] = session["id"]

        try:
            session["subtasks"] = json.loads(session["subtasks"]) if session.get("subtasks") else []
        except Exception:
            session["subtasks"] = []

        try:
            session["gaps"] = json.loads(session["gaps"]) if session.get("gaps") else []
        except Exception:
            session["gaps"] = []

        cur.execute("SELECT * FROM evidence_chunks WHERE session_id = ?", (session_id,))
        chunk_rows = cur.fetchall()
        evidence = []
        for c in chunk_rows:
            cd = dict(c)
            cd["verified"] = bool(cd.get("verified", 0))
            try:
                cd["contradicts"] = json.loads(cd["contradicts"]) if cd.get("contradicts") else []
            except Exception:
                cd["contradicts"] = []
            evidence.append(cd)

        session["evidence"] = evidence
        session["source_urls"] = list(dict.fromkeys(
            e["source_url"] for e in evidence if e.get("source_url")
        ))
        session["contradictions"] = []

        return session
    except Exception as exc:
        logger.debug("Error fetching session %s: %s", session_id, exc)
        return None
    finally:
        conn.close()


def get_session_audit_events_db(session_id: str) -> list[dict[str, Any]]:
    """Retrieve audit events and node timing for a given session."""
    conn = _get_connection()
    if not conn:
        return []

    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT node, event_type, duration_ms, created_at, payload
            FROM audit_events
            WHERE session_id = ?
            ORDER BY id ASC
            """,
            (session_id,),
        )
        rows = cur.fetchall()
        return [dict(r) for r in rows]
    except Exception as exc:
        logger.debug("Error querying audit events: %s", exc)
        return []
    finally:
        conn.close()


def get_analytics_metrics() -> dict[str, Any]:
    """Retrieve distribution data for real charts in the Analytics tab."""
    conn = _get_connection()
    if not conn:
        return {}

    try:
        cur = conn.cursor()

        # 1. Verification label distribution
        cur.execute("""
            SELECT 
                CASE 
                    WHEN verified = 1 OR verification_label = 'supported' THEN 'Supported (Verified)'
                    WHEN verification_label = 'contradicted' THEN 'Contradicted'
                    ELSE 'Insufficient Evidence'
                END as status_category,
                COUNT(*) as count
            FROM evidence_chunks
            GROUP BY status_category
        """)
        verif_rows = cur.fetchall()
        verification_dist = [
            {"Category": r["status_category"], "Count": r["count"]}
            for r in verif_rows
        ]

        # 2. Activity by date (last 14 days or recent records)
        cur.execute("""
            SELECT 
                SUBSTR(created_at, 1, 10) as session_date,
                COUNT(*) as sessions_count
            FROM research_sessions
            WHERE created_at IS NOT NULL AND created_at != ''
            GROUP BY session_date
            ORDER BY session_date DESC
            LIMIT 15
        """)
        act_rows = cur.fetchall()
        activity_dist = [
            {"Date": r["session_date"], "Sessions": r["sessions_count"]}
            for r in reversed(act_rows)
        ]

        # 3. Top cited domains
        cur.execute("""
            SELECT source_url FROM evidence_chunks 
            WHERE source_url IS NOT NULL AND source_url != ''
        """)
        url_rows = cur.fetchall()
        domain_counts: dict[str, int] = {}
        for row in url_rows:
            url = row[0]
            try:
                parsed = urlparse(url)
                netloc = parsed.netloc or url.split("/")[0]
                if netloc:
                    domain_counts[netloc] = domain_counts.get(netloc, 0) + 1
            except Exception:
                continue

        sorted_domains = sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)[:8]
        domain_dist = [{"Domain": d, "Citations": c} for d, c in sorted_domains]

        return {
            "verification_dist": verification_dist,
            "activity_dist": activity_dist,
            "domain_dist": domain_dist,
        }
    except Exception as exc:
        logger.debug("Error computing analytics: %s", exc)
        return {}
    finally:
        conn.close()
