-- migrations/001_init.sql
-- SQLite schema for Autonomous Research Agent
-- Apply: sqlite3 data/research.db < migrations/001_init.sql
-- Or:    called automatically by backend/database.py init_db()

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- ── Research sessions ────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS research_sessions (
    id          TEXT    PRIMARY KEY,           -- UUID
    query       TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'pending',
                                               -- pending | running | done | error
    subtasks    TEXT,                          -- JSON array of strings
    gaps        TEXT,                          -- JSON array of strings
    report_md   TEXT,                          -- final Markdown report
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
    updated_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

-- ── Evidence chunks (extracted from search results) ──────────────────────────
CREATE TABLE IF NOT EXISTS evidence_chunks (
    id          TEXT    PRIMARY KEY,           -- UUID
    session_id  TEXT    NOT NULL REFERENCES research_sessions(id) ON DELETE CASCADE,
    claim       TEXT    NOT NULL,
    snippet     TEXT    NOT NULL,
    source_url  TEXT    NOT NULL,
    source_title TEXT,
    verified    INTEGER NOT NULL DEFAULT 0,    -- 0 = unverified, 1 = verified
    contradicts TEXT,                          -- JSON list of chunk IDs it contradicts
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

-- ── Audit trail ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS audit_events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  TEXT    NOT NULL REFERENCES research_sessions(id) ON DELETE CASCADE,
    node        TEXT    NOT NULL,              -- e.g. "planner", "searcher"
    event_type  TEXT    NOT NULL,              -- node_start | node_end | error
    payload     TEXT,                          -- JSON blob
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

-- ── Indexes ──────────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_evidence_session  ON evidence_chunks (session_id);
CREATE INDEX IF NOT EXISTS idx_audit_session     ON audit_events    (session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_created  ON research_sessions (created_at DESC);
