"""
agent/audit.py
Structured audit-trail logger.

Writes JSON-serialised events to the audit_events table so every node
transition is recorded with its input/output payload.  The database
connection is passed in at call-time (not imported) so this module is
testable without a real DB.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


async def log_event(
    db,                     # aiosqlite.Connection — typed loosely to avoid circular import
    session_id: str,
    node: str,
    event_type: str,        # node_start | node_end | error
    payload: dict[str, Any] | None = None,
) -> None:
    """Insert one audit row.  Never raises — logs errors instead."""
    if db is None:
        return
    try:
        payload_str = json.dumps(payload or {}, default=str)
        await db.execute(
            """
            INSERT INTO audit_events (session_id, node, event_type, payload, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, node, event_type, payload_str, _now()),
        )
        await db.commit()
    except Exception as exc:  # noqa: BLE001
        logger.warning("audit log failed: %s", exc)
