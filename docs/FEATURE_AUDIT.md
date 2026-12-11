# Feature audit and UI simplification

## Existing platform

The repository contains a FastAPI + LangGraph backend, SQLite persistence, a React/TypeScript/Vite workspace, a legacy Streamlit interface, academic search adapters, citation CRUD, PDF upload/chat, and automated tests.

## Backend and data-integrity findings

- PDF chat previously supplied only the first 15,000 characters of a document. The upgrade adds query-focused passage selection over the complete extracted text, with a bounded context budget.
- PDF upload now checks the PDF signature in addition to the filename extension. PDF chat validates message length and reports unknown document IDs as 404.
- PDF retrieval is lexical, not embedding-based vector RAG, and does not yet provide page-accurate citations.
- Authentication and per-user data isolation are not implemented. Treat the current platform as a local/single-user development tool.
- Historical mock-mode evaluation data is not evidence of live provider accuracy.

## UI audit and simplification

The React navigation is now limited to seven focused destinations:

1. Dashboard
2. Research Workspace (combines Deep Research and Academic Paper Discovery in tabs)
3. Document Analysis (PDF upload and chat)
4. Literature Review
5. Draft Editor
6. Reference Library
7. Research Library (actual saved research sessions)

Removed from the visible navigation or deleted because they were duplicate, misleading, disconnected, or not implemented:

- Separate AI Search and Academic Paper Finder navigation entries: consolidated into the Research Workspace's Paper Discovery tab.
- Separate Chat with PDF and Paper Summarizer entries: consolidated into Document Analysis.
- Separate Projects and History entries: represented by the Research Library session archive.
- Analytics/verification telemetry cards: removed because the repository does not persist the claimed confidence, latency or corpus-size metrics.
- Collaboration, Knowledge Graph, Citation Verification and Settings navigation entries: removed until real workflows exist.
- Evidence Extraction / Paper Comparison screen: deleted from the React app because it displayed hard-coded sample paper rows rather than extracting evidence from user documents.
- Fake dashboard counts and a static date: replaced with real research entry points and workflow shortcuts.
- Fake user profile, notifications, global search and upgrade/storage footer controls: removed from the header/sidebar because they had no working backing services.
- AI Writer sample paper and "Auto-Citing Active" claims: replaced with a blank local Markdown Draft Editor that clearly states AI generation, citation insertion and cloud persistence are not connected.

The legacy Streamlit UI remains available temporarily for compatibility; it should only be removed after its useful workflows have been migrated or intentionally retired.

## Remaining implementation work

- Authentication, authorization, tenant isolation and protected workspaces.
- Semantic/vector PDF RAG, document chunk metadata, page-level source citations and robust handling of scanned PDFs.
- AI writing/generation endpoint, citation grounding, autosave and document persistence.
- Evidence extraction from uploaded papers with provenance and editable structured outputs.
- Evidence-derived analytics only after the backend records measurable metrics.
- Real knowledge graph and collaboration features only if they are product priorities.
- Production deployment, secrets management, rate limiting, observability, backups and security review.

## Validation

The repository has GitHub Actions configured to run backend `pytest -q` and the frontend TypeScript/Vite production build. CI status must be checked for the latest branch commit before merging. No test result should be represented as passing until GitHub Actions reports success.
