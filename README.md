# Autonomous Research Agent

> **Final-Year Engineering Project**: An autonomous, multi-agent research system powered by LangGraph, Google Gemini, FastAPI and a React/TypeScript workspace. It decomposes complex queries, gathers web evidence, checks factual claims against source passages and synthesises research reports.

---

## Architecture Overview

```
                                      ┌──────────────────────┐
                                      │   Streamlit Web UI   │
                                      │   (frontend/app.py)  │
                                      └──────────┬───────────┘
                                                 │ HTTP
                                                 ▼
                                      ┌──────────────────────┐
                                      │   FastAPI Backend    │
                                      │  (backend/main.py)   │
                                      └──────────┬───────────┘
                                                 │
                                                 ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        LangGraph Research Workflow (agent/graph.py)                    │
│                                                                                        │
│   [START]                                                                              │
│      │                                                                                 │
│      ▼                                                                                 │
│  [planner]       Decomposes research question into 1–5 focused subtasks                │
│      │                                                                                 │
│      ▼                                                                                 │
│  [searcher]      Fetches search results via Tavily / Serper / MockProvider             │
│      │                                                                                 │
│      ▼                                                                                 │
│  [extractor]     Extracts factual claims and verbatim source snippets                  │
│      │                                                                                 │
│      ▼                                                                                 │
│  [verifier]      Compares claims against text passages (supported / contradicted)      │
│      │                                                                                 │
│      ▼                                                                                 │
│ [gap_detector]   Identifies unanswered subtasks and missing literature                 │
│      │                                                                                 │
│      ├────────► (Loop back to [searcher] if gaps exist AND iteration < 3)              │
│      │                                                                                 │
│      ▼                                                                                 │
│  [reporter]      Synthesises cited Markdown report with references                     │
│      │                                                                                 │
│    [END]                                                                               │
└────────────────────────────────────────┬───────────────────────────────────────────────┘
                                         │
                                         ▼
                      ┌─────────────────────────────────────┐
                      │    SQLite Database & Audit Trail    │
                      │         (data/research.db)          │
                      │  - research_sessions                │
                      │  - evidence_chunks                  │
                      │  - audit_events                     │
                      └─────────────────────────────────────┘
```

---

## Key Features

1. **Grounded Verification Engine**: Every claim is verified against actual verbatim source snippets, classifying assertions as *Supported*, *Contradicted*, or *Insufficient Evidence*.
2. **Infinite-Loop Protection**: Hard iteration limits (`max_search_iterations = 3`) guarantee timely completion.
3. **Dual Execution Modes**:
   - **Mock Mode (Default)**: Instant, deterministic offline demonstration requiring zero API keys and zero network calls.
   - **Live Mode**: Real-time research orchestrated via Google Gemini (`gemini-3.8-flash`) and Tavily Search API.
4. **Persistent Session History**: Full research sessions, evidence chunks, and node-level audit trails are stored in SQLite and reloadable from the UI.
5. **Research workspace**: A React/TypeScript interface for academic paper discovery, autonomous investigations, PDF analysis, literature reviews, reference management and research-session history.
6. **Research Reproducibility Twin**: A read-only, evidence-linked comparison of experimental settings extracted from an uploaded PDF against a bounded set of files in a public GitHub repository. It flags matches, possible conflicts, missing settings and ambiguous configurations. It does not execute repository code or claim to reproduce experiments.
7. **Automated Quality Benchmark**: Includes an offline-reproducible 10-question evaluation benchmark measuring grounding, source relevance, and coverage.

---

## Project Structure

```
Autonomous-Research-Agent/
├── agent/                        # Core agent logic and state machine
│   ├── nodes/                   # LangGraph nodes
│   │   ├── planner.py           # Task decomposition node
│   │   ├── searcher.py          # Web search invocation node
│   │   ├── extractor.py         # Evidence extraction node
│   │   ├── verifier.py          # Grounded verification node
│   │   ├── gap_detector.py      # Research gap detection node
│   │   └── reporter.py          # Markdown synthesis node
│   ├── audit.py                 # SQLite audit logger
│   ├── graph.py                 # StateGraph definition and workflow runner
│   ├── llm_adapter.py           # Gemini, Anthropic, OpenAI, and Mock LLM adapters
│   ├── search_adapter.py        # Tavily, Serper, and Mock search providers
│   └── state.py                 # ResearchState TypedDict schema
├── backend/                     # FastAPI backend
│   ├── config.py                # Pydantic settings management
│   ├── database.py              # SQLite connection, migrations, and query helpers
│   ├── main.py                  # API routes (/health, /research, /sessions)
│   └── mock_data.py             # Deterministic mock response generator
├── frontend/                    # Streamlit interface
│   ├── api_client.py            # Typed HTTP client with custom error classes
│   └── app.py                   # Academic research dashboard
├── migrations/                  # SQLite schema definitions
│   ├── 001_init.sql             # Base tables (sessions, evidence, audit)
│   └── 002_verification.sql    # Extended verification columns
├── eval/                        # Benchmark evaluation framework
│   ├── dataset.py               # 10 diverse benchmark questions
│   ├── rubric.py                # 5-dimensional scoring engine
│   ├── evaluator.py             # Benchmark runner and results serializer
│   └── results.json             # Benchmark output metrics
├── tests/                       # Automated test suite (97 tests)
│   ├── conftest.py              # Fixtures and ASGI transport client
│   ├── test_api.py              # FastAPI endpoint integration tests
│   ├── test_e2e_scenarios.py    # 12 end-to-end integration and failure recovery tests
│   ├── test_evaluation.py       # Benchmark evaluation engine tests
│   ├── test_frontend_client.py  # Frontend client error handling tests
│   ├── test_gemini_adapter.py   # Gemini adapter and factory unit tests
│   ├── test_graph.py            # LangGraph routing and loop tests
│   ├── test_mock_adapters.py    # Mock adapters and prompt format tests
│   ├── test_nodes.py            # Individual workflow node tests
│   └── test_live_llm.py         # Optional live API integration tests
├── .env.example                 # Example environment configuration
├── pytest.ini                   # Pytest configuration
└── requirements.txt             # Project dependencies
```

---

## Getting Started

### 1. Prerequisites
- Python 3.11 or higher
- `pip` and `virtualenv`

### 2. Environment Setup

```bash
# Clone or navigate to the project directory
cd Autonomous-Research-Agent

# Create and activate a virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy the example environment file
cp .env.example .env
```

By default, `MOCK_MODE=true` in `.env`. This allows immediate demonstration without any external API keys.

To run with live LLM and search APIs:
1. Set `MOCK_MODE=false` in `.env`.
2. Add your Google Gemini API key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   LLM_MODEL=gemini-3.8-flash
   ```
3. Add your Tavily Search API key:
   ```env
   TAVILY_API_KEY=your_tavily_api_key_here
   ```

---

## Running the Application

### Step 1: Start the FastAPI Backend
Open a terminal and run:
```bash
source .venv/bin/activate
uvicorn backend.main:app --reload --port 8000
```
- API will be accessible at: `http://localhost:8000`
- Interactive Swagger documentation: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

### Step 2: Start the Web Frontend

The recommended interface is the focused **React Research Workspace**. The legacy Streamlit dashboard remains available temporarily for compatibility while feature parity is reviewed:

#### Option A: React Research Workspace (Recommended)
Open a second terminal and run:
```bash
cd web
npm install
npm run dev
```
- Web Application will be live at: `http://localhost:3000`
- Navigation is intentionally limited to Dashboard, Research Workspace (Deep Research + Paper Discovery), Document Analysis, Literature Review, Draft Editor, Reference Library, Research Library, and Reproducibility Twin.
- The Draft Editor is a local Markdown editor; it does not currently provide AI generation, citation insertion or cloud persistence.
- Reproducibility Twin compares paper-extracted model, dataset, epoch, batch size, learning rate, optimizer, seed and metric signals with selected README/configuration/training files. Findings include excerpts and file/line references; this is a static heuristic audit, not a reproduction run.
- Evidence extraction, paper comparison, knowledge graph, collaboration and unsupported analytics were removed from the visible navigation until their underlying workflows are implemented and validated.

#### Option B: Legacy Streamlit Dashboard (Compatibility)
```bash
source .venv/bin/activate
streamlit run frontend/app.py
```
- Dashboard will open at: `http://localhost:8501`

---

## Running Tests

The test suite contains **116 automated tests** covering unit nodes, adapters, graph routing, API endpoints, PDF processing, literature discovery, reference management, literature review generation, frontend client error handling, and end-to-end stress scenarios.

```bash
# Run all tests
source .venv/bin/activate
python -m pytest -q

# Run verbose with per-test details
python -m pytest -v
```

---

## Running the Quality Benchmark Evaluation

The reproducible evaluation framework tests the agent against 10 diverse academic and technical questions:

```bash
# Execute evaluation and print summary markdown table
python -c "import asyncio; from eval.evaluator import run_benchmark_evaluation, format_markdown_table; summary = asyncio.run(run_benchmark_evaluation(mock=True)); print(format_markdown_table(summary))"
```

Results are persisted to `eval/results.json`.

---

## API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Service health status |
| `GET` | `/` | Service root and docs pointer |
| `POST` | `/research` | Trigger autonomous multi-agent research workflow |
| `GET` | `/research/{session_id}` | Retrieve research results, evidence, and report |
| `GET` | `/sessions` | List all historical research sessions |
| `POST` | `/literature/search` | Multi-source academic search (Semantic Scholar, arXiv, CrossRef, OpenAlex) |
| `GET` | `/citations` | Retrieve saved citations in reference library |
| `POST` | `/citations` | Save a paper or evidence citation |
| `DELETE` | `/citations/{id}` | Remove a citation from library |
| `POST` | `/pdf/upload` | Upload and parse research paper PDF |
| `GET` | `/pdf/documents` | List uploaded PDF documents |
| `POST` | `/pdf/{doc_id}/chat` | Ask questions with sentence-level citation pins |
| `GET` | `/pdf/{doc_id}/chat` | Get chat history for document |
| `POST` | `/literature/review` | Generate structured PRISMA-style literature review |

---

## License & Attribution
Developed as an Autonomous Multi-Agent AI Engineering Final-Year Project.


## Authentication setup

The React workspace requires sign-in by default. Copy `.env.example` to `.env` and set `AUTH_SECRET_KEY` to a private random value generated with `openssl rand -hex 32`. Keep `.env` private and never commit it. Set `AUTH_REQUIRED=true` (the default). Accounts use salted scrypt password hashes and HttpOnly session cookies. Research sessions, citations, uploaded PDFs and literature reviews are scoped to the signed-in account.

For forgot-password email delivery, configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` and `SMTP_FROM_EMAIL`. Without SMTP, the endpoint returns a generic response but cannot send an email. Restart the backend after pulling the changes so database migration 004 can run. Pre-authentication data is retained but is not automatically assigned to an account.
