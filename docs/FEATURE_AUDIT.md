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

The React navigation now contains eight focused destinations:

1. Dashboard
2. Research Workspace (combines Deep Research and Academic Paper Discovery in tabs)
3. Document Analysis (PDF upload and chat)
4. Literature Review
5. Draft Editor
6. Reference Library
7. Research Library (actual saved research sessions)
8. Reproducibility Twin (static paper-to-public-GitHub comparison)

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

## Research Reproducibility Twin

The first release adds `POST /reproducibility/audit` and a React workspace. Users select an already uploaded PDF and paste a public GitHub repository root URL.

- Reads extracted PDF text from the existing PDF document store.
- Accepts only HTTPS repository-root URLs on `github.com`; it rejects arbitrary hosts, paths, query strings, and credentials.
- Uses GitHub's API to inspect repository metadata and a bounded selection (up to 12) of small text files such as README, requirements, training scripts, and configuration files.
- Never clones, imports, installs, or executes repository code.
- Extracts common signals (model, dataset, epochs, batch size, learning rate, optimizer, random seed and reported metrics) with deterministic patterns.
- Returns paper excerpts and repository path/line excerpts, with statuses for match, possible conflict, not found in inspected files, or multiple values requiring review.

Set `GITHUB_TOKEN` in the backend environment to improve GitHub API rate limits. The token is read only on the server and must never be placed in frontend variables or committed to the repository.

### Interpretation and limitations

This is a static heuristic comparison, not proof of reproducibility. A match does not prove that the code produced the paper's result; a conflict may refer to another experiment, branch, or configuration. It does not execute training, inspect datasets or notebooks, perform OCR on scanned PDFs, or provide semantic interpretation of every experimental description. Human review is required before treating any finding as definitive.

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
