-- migrations/003_platform.sql
-- Platform extensions: citations library, saved papers, PDF documents
-- Applied automatically by backend/database.py init_db()

-- ── Saved/cited papers library ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS citations (
    id          TEXT    PRIMARY KEY,           -- UUID
    title       TEXT    NOT NULL,
    authors     TEXT,                          -- JSON array of author name strings
    abstract    TEXT,
    venue       TEXT,                          -- journal / conference name
    year        INTEGER,
    doi         TEXT,
    arxiv_id    TEXT,
    url         TEXT,
    citation_key TEXT,                         -- e.g. "smith2024llm"
    tags        TEXT,                          -- JSON array of tag strings
    notes       TEXT,
    source      TEXT DEFAULT 'manual',         -- manual | search | pdf | litreview
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
    updated_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

-- ── Uploaded PDF documents ────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pdf_documents (
    id          TEXT    PRIMARY KEY,           -- UUID
    filename    TEXT    NOT NULL,
    file_size   INTEGER,
    title       TEXT,
    authors     TEXT,                          -- JSON array
    abstract    TEXT,
    full_text   TEXT,                          -- extracted plain text
    page_count  INTEGER,
    metadata    TEXT,                          -- JSON blob (DOI, year, venue, etc.)
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

-- ── Chat messages for PDF Q&A sessions ───────────────────────────────────────
CREATE TABLE IF NOT EXISTS pdf_chat_messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_id      TEXT    NOT NULL REFERENCES pdf_documents(id) ON DELETE CASCADE,
    role        TEXT    NOT NULL,              -- user | assistant
    content     TEXT    NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

-- ── Literature review sessions ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS literature_reviews (
    id          TEXT    PRIMARY KEY,           -- UUID
    topic       TEXT    NOT NULL,
    paper_ids   TEXT,                          -- JSON array of citation IDs
    review_md   TEXT,                          -- generated Markdown review
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

-- ── Indexes ──────────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_citations_created  ON citations      (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_pdf_docs_created   ON pdf_documents  (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_pdf_chat_doc       ON pdf_chat_messages (doc_id);
CREATE INDEX IF NOT EXISTS idx_litreview_created  ON literature_reviews (created_at DESC);
