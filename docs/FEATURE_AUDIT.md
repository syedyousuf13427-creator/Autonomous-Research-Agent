# Feature audit and upgrade notes

## Baseline audit

The repository contains a FastAPI + LangGraph backend, SQLite persistence, a React/TypeScript/Vite workspace, a legacy Streamlit UI, academic search adapters, citation CRUD, PDF upload/chat, and a pytest suite.

The audit identified several prototype behaviours that should not be presented as production functionality:

- PDF chat supplied only the first 15,000 characters of a document to the model. Relevant material later in a paper could never be retrieved.
- The Writer screen contained hard-coded example prose and a static "Auto-Citing Active" indicator; it did not call a generation endpoint or insert citations.
- The extraction screen contained hard-coded paper rows, not data extracted from uploaded documents.
- Analytics displayed fixed verification, latency, and index-size numbers unrelated to persisted session measurements.
- The reference manager populated sample references whenever the real library was empty.
- The application currently has no user authentication or per-user data isolation. It should be treated as a single-user/local development tool, not a multi-user hosted service.
- PDF Q&A uses a lexical passage selector after this upgrade; it is not yet an embedding-based vector RAG system and does not produce page-accurate citations.

## Changes in this branch

- Added query-focused passage selection across the complete extracted PDF text, bounded to a configurable prompt budget.
- Added focused tests for late-document retrieval, ranking/order, and empty/generic inputs.
- Added CI jobs for backend pytest and frontend TypeScript/Vite production build.
- The following frontend screens still need deeper implementation: AI Writer generation and persistence, extraction from uploaded papers, evidence-backed analytics, and knowledge-graph/collaboration workflows.
- Authentication, tenant isolation, production secrets management, rate limiting, and deployment hardening remain required before public hosting.

## Verification status

Changes in this branch are not yet executed in a local checkout in this environment. CI is configured to run the backend and frontend checks on push and pull request. Do not treat the historical evaluation JSON as a live-model benchmark: mock-mode evaluation is not evidence of live provider accuracy.
