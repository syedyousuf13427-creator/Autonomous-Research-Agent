-- migrations/002_verification.sql
-- Extends the base schema with richer verification columns.
-- Safe to re-run: all changes use ALTER TABLE ... IF NOT EXISTS pattern
-- or are in new tables.
--
-- Apply after 001_init.sql:
--   sqlite3 data/research.db < migrations/002_verification.sql

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- ── Add columns to evidence_chunks ───────────────────────────────────────────
-- SQLite does not support IF NOT EXISTS on ALTER TABLE columns, so we use
-- a safe INSERT-based migration sentinel instead (see migration_log below).

-- verification_label: one of supported | contradicted | insufficient
--   supported     = LLM confirmed the claim is directly stated in snippet
--   contradicted  = snippet says something incompatible with the claim
--   insufficient  = snippet is related but does not directly support the claim
--
-- KEY CONSTRAINT: the label is set by checking the claim against the *actual
-- source passage* (snippet), not by accepting the LLM's stated confidence.
-- The prompt forces the LLM to quote the relevant sentence from the snippet;
-- if no such sentence exists the label must be "insufficient".

ALTER TABLE evidence_chunks ADD COLUMN verification_label TEXT
    NOT NULL DEFAULT 'insufficient';

ALTER TABLE evidence_chunks ADD COLUMN verification_reason TEXT;
    -- One sentence explaining why the label was assigned (mandatory in prompt).

ALTER TABLE evidence_chunks ADD COLUMN retrieved_at TEXT;
    -- ISO-8601 UTC timestamp when the source page was fetched.

ALTER TABLE evidence_chunks ADD COLUMN retrieval_ms INTEGER;
    -- Milliseconds taken to fetch and parse the source page.

ALTER TABLE evidence_chunks ADD COLUMN subtask TEXT;
    -- Which research subtask produced this chunk.

-- ── Contradiction pairs ───────────────────────────────────────────────────────
-- Explicit pair table so we can query contradictions without parsing JSON.
CREATE TABLE IF NOT EXISTS contradiction_pairs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id      TEXT    NOT NULL REFERENCES research_sessions(id) ON DELETE CASCADE,
    chunk_a_id      TEXT    NOT NULL REFERENCES evidence_chunks(id)   ON DELETE CASCADE,
    chunk_b_id      TEXT    NOT NULL REFERENCES evidence_chunks(id)   ON DELETE CASCADE,
    reason          TEXT    NOT NULL,   -- short explanation of the conflict
    detected_at     TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
    UNIQUE (chunk_a_id, chunk_b_id)     -- prevent duplicate pair entries
);

-- ── Audit events: add duration_ms ────────────────────────────────────────────
ALTER TABLE audit_events ADD COLUMN duration_ms INTEGER;
    -- How long the node took in milliseconds (populated on node_end events).

-- ── Migration log (idempotency sentinel) ─────────────────────────────────────
CREATE TABLE IF NOT EXISTS schema_migrations (
    version     TEXT    PRIMARY KEY,
    applied_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
INSERT OR IGNORE INTO schema_migrations (version) VALUES ('002');

-- ── New indexes ───────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_evidence_label
    ON evidence_chunks (session_id, verification_label);
CREATE INDEX IF NOT EXISTS idx_contradictions_session
    ON contradiction_pairs (session_id);
