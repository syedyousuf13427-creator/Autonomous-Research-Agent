"""
tests/test_e2e_scenarios.py
End-to-End Integration and Stress Scenario Tests for Phase 6.

Validates the complete research pipeline:
Frontend API Client -> FastAPI Backend -> LangGraph Research Workflow -> SQLite Persistence -> History Retrieval
across all edge cases and failure modes.
"""
from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import httpx
import pytest

from agent.llm_adapter import LLMAdapter, MockLLMAdapter
from agent.search_adapter import MockProvider, SearchHit, SearchProvider
from agent.state import LABEL_CONTRADICTED, LABEL_INSUFFICIENT, LABEL_SUPPORTED
from backend.config import settings
from backend.main import _sessions, app
from frontend.api_client import (
    ConnectionFailedError,
    RequestTimeoutError,
    ServerError,
    ServiceUnavailableError,
    SessionNotFoundError,
    ValidationError,
    get_session_details,
    list_sessions,
    submit_research,
)


from fastapi.testclient import TestClient

# ---------------------------------------------------------------------------
# Test Fixture: Frontend-to-Backend Direct Transport Client
# ---------------------------------------------------------------------------
@pytest.fixture
def api_client_transport():
    """Provides a monkeypatched submit_research environment pointing to in-memory FastAPI app."""
    with TestClient(app) as client:
        def _custom_post(url, *args, **kwargs):
            path = url.replace("http://localhost:8000", "").replace("http://testserver", "")
            return client.post(path, *args, **kwargs)

        def _custom_get(url, *args, **kwargs):
            path = url.replace("http://localhost:8000", "").replace("http://testserver", "")
            return client.get(path, *args, **kwargs)

        with patch("httpx.post", side_effect=_custom_post), patch("httpx.get", side_effect=_custom_get):
            yield


# ---------------------------------------------------------------------------
# Scenario 1: Normal Successful Research Request (Mock Mode)
# ---------------------------------------------------------------------------
def test_e2e_successful_research_mock_mode(api_client_transport):
    """Full lifecycle: user submits research question in mock mode."""
    query = "Explain quantum error correction surface codes"
    resp = submit_research("http://localhost:8000", query=query, mock=True)

    assert resp["status"] == "done"
    assert resp["query"] == query
    assert len(resp["session_id"]) > 0
    assert len(resp["subtasks"]) >= 2
    assert len(resp["evidence"]) >= 1
    assert len(resp["source_urls"]) >= 1
    assert "# Research Report:" in resp["report_md"]

    # Verify session is persisted and retrievable via GET /research/{id}
    session_id = resp["session_id"]
    details = get_session_details("http://localhost:8000", session_id)
    assert details["session_id"] == session_id
    assert details["status"] == "done"
    assert len(details["evidence"]) >= 1

    # Verify session appears in history via GET /sessions
    history = list_sessions("http://localhost:8000")
    assert any(s["session_id"] == session_id for s in history)


# ---------------------------------------------------------------------------
# Scenario 2: Normal Successful Research Request (Real LangGraph Workflow)
# ---------------------------------------------------------------------------
def test_e2e_successful_research_real_langgraph(api_client_transport, monkeypatch):
    """Full lifecycle: invokes real LangGraph workflow through FastAPI."""
    monkeypatch.setattr("agent.llm_adapter.get_llm_adapter", lambda: MockLLMAdapter())
    monkeypatch.setattr("agent.search_adapter.get_search_provider", lambda: MockProvider())

    query = "Autonomous agent multi-loop verification"
    resp = submit_research("http://localhost:8000", query=query, mock=False)

    assert resp["status"] == "done"
    assert resp["message"] == "Research completed"
    assert len(resp["subtasks"]) > 0
    assert len(resp["evidence"]) > 0
    assert len(resp["source_urls"]) > 0
    assert "# Research Report" in resp["report_md"]

    # Verify evidence items have full verification metadata
    for ev in resp["evidence"]:
        assert "claim" in ev
        assert "snippet" in ev
        assert "source_url" in ev
        assert "verified" in ev


# ---------------------------------------------------------------------------
# Scenario 3: Empty and Invalid Queries
# ---------------------------------------------------------------------------
def test_e2e_empty_or_whitespace_queries(api_client_transport):
    """Frontend client rejects empty or whitespace queries before calling backend."""
    with pytest.raises(ValidationError, match="must not be empty"):
        submit_research("http://localhost:8000", query="")

    with pytest.raises(ValidationError, match="must not be empty"):
        submit_research("http://localhost:8000", query="   \t\n  ")


# ---------------------------------------------------------------------------
# Scenario 4: Search Returning No Results
# ---------------------------------------------------------------------------
def test_e2e_search_returning_no_results(api_client_transport, monkeypatch):
    """When search adapter returns 0 hits, workflow must not crash and report gaps."""
    class EmptySearchProvider(SearchProvider):
        async def search(self, query: str, max_results: int = 5):
            return []

    monkeypatch.setattr("agent.llm_adapter.get_llm_adapter", lambda: MockLLMAdapter())
    monkeypatch.setattr("agent.search_adapter.get_search_provider", lambda: EmptySearchProvider())

    resp = submit_research("http://localhost:8000", query="Extremely obscure query with 0 results", mock=False)
    assert resp["status"] == "done"
    assert len(resp["evidence"]) == 0
    assert len(resp["gaps"]) > 0
    assert "# Research Report" in resp["report_md"]
    assert "gaps" in resp["message"].lower() or "completed" in resp["message"].lower()


# ---------------------------------------------------------------------------
# Scenario 5: Contradictory Evidence Detection
# ---------------------------------------------------------------------------
def test_e2e_contradictory_evidence_handling(api_client_transport, monkeypatch):
    """When evidence contradicts claims, verifier marks it and logs contradiction."""
    class ContradictionLLM(MockLLMAdapter):
        async def chat(self, system: str, user: str, *args, **kwargs) -> str:
            if "verifier" in system.lower():
                return json.dumps({
                    "label": "contradicted",
                    "reason": "Empirical data negates the claim directly.",
                    "quoted_sentence": "Data refutes claim.",
                })
            return await super().chat(system, user, *args, **kwargs)

    monkeypatch.setattr("agent.llm_adapter.get_llm_adapter", lambda: ContradictionLLM())
    monkeypatch.setattr("agent.search_adapter.get_search_provider", lambda: MockProvider())

    resp = submit_research("http://localhost:8000", query="Controversial claim testing", mock=False)
    assert resp["status"] == "done"
    assert len(resp["contradictions"]) > 0
    assert any(c["reason"] for c in resp["contradictions"])


# ---------------------------------------------------------------------------
# Scenario 6: Search Provider Network Failure Resilience
# ---------------------------------------------------------------------------
def test_e2e_search_provider_failure_resilience(api_client_transport, monkeypatch):
    """When search provider raises connection error, searcher records error and workflow completes."""
    class FailingSearch(SearchProvider):
        async def search(self, query: str, max_results: int = 5):
            raise ConnectionError("Search API upstream unreachable (502)")

    monkeypatch.setattr("agent.llm_adapter.get_llm_adapter", lambda: MockLLMAdapter())
    monkeypatch.setattr("agent.search_adapter.get_search_provider", lambda: FailingSearch())

    resp = submit_research("http://localhost:8000", query="Query with failing search", mock=False)
    assert resp["status"] == "done"
    assert "# Research Report" in resp["report_md"]


# ---------------------------------------------------------------------------
# Scenario 7: Malformed LLM Output Fallbacks
# ---------------------------------------------------------------------------
def test_e2e_malformed_llm_output_resilience(api_client_transport, monkeypatch):
    """When LLM returns non-JSON garbage, nodes gracefully use heuristic fallbacks."""
    class GarbageLLM(MockLLMAdapter):
        async def chat(self, system: str, user: str, *args, **kwargs) -> str:
            if "planner" in system.lower() or "extractor" in system.lower():
                return "<<< NOT JSON CONTENT >>>"
            return await super().chat(system, user, *args, **kwargs)

    monkeypatch.setattr("agent.llm_adapter.get_llm_adapter", lambda: GarbageLLM())
    monkeypatch.setattr("agent.search_adapter.get_search_provider", lambda: MockProvider())

    resp = submit_research("http://localhost:8000", query="Robustness to garbage LLM text", mock=False)
    assert resp["status"] == "done"
    assert len(resp["subtasks"]) > 0
    assert "# Research Report" in resp["report_md"]


# ---------------------------------------------------------------------------
# Scenario 8: Strict Research Iteration Limit (Anti-Infinite-Loop)
# ---------------------------------------------------------------------------
def test_e2e_strict_iteration_limit(api_client_transport, monkeypatch):
    """Even if gap detector continually detects gaps, graph stops at max_search_iterations."""
    class InfiniteGapLLM(MockLLMAdapter):
        async def chat(self, system: str, user: str, *args, **kwargs) -> str:
            if "gap" in system.lower():
                return '["Never-ending gap 1", "Never-ending gap 2"]'
            return await super().chat(system, user, *args, **kwargs)

    monkeypatch.setattr("agent.llm_adapter.get_llm_adapter", lambda: InfiniteGapLLM())
    monkeypatch.setattr("agent.search_adapter.get_search_provider", lambda: MockProvider())

    resp = submit_research("http://localhost:8000", query="Endless gaps test", mock=False)
    assert resp["status"] == "done"

    # Verify session detail records iteration count <= max_search_iterations
    details = get_session_details("http://localhost:8000", resp["session_id"])
    assert details["search_iteration"] <= settings.max_search_iterations


# ---------------------------------------------------------------------------
# Scenario 9: Missing API Credentials (503 Service Unavailable)
# ---------------------------------------------------------------------------
def test_e2e_missing_credentials_service_unavailable(api_client_transport, monkeypatch):
    """When credentials are empty and mock=False, client raises ServiceUnavailableError."""
    monkeypatch.setattr(settings, "mock_mode", False)
    monkeypatch.setattr(settings, "openai_api_key", "")
    monkeypatch.setattr(settings, "anthropic_api_key", "")
    monkeypatch.setattr(settings, "gemini_api_key", "")

    with pytest.raises(ServiceUnavailableError, match="unavailable or unconfigured"):
        submit_research("http://localhost:8000", query="Query needing live API", mock=False)


# ---------------------------------------------------------------------------
# Scenario 10: Missing or Invalid Source URLs
# ---------------------------------------------------------------------------
def test_e2e_missing_or_invalid_source_urls(api_client_transport, monkeypatch):
    """When search adapter hits have empty or strange URLs, extractor and reporter handle safely."""
    class OddURLSearch(SearchProvider):
        async def search(self, query: str, max_results: int = 5):
            return [
                SearchHit(url="", title="Empty URL hit", snippet="Valid snippet text."),
                SearchHit(url="https://valid-domain.org/paper", title="Good Source", snippet="Another snippet."),
            ]

    monkeypatch.setattr("agent.llm_adapter.get_llm_adapter", lambda: MockLLMAdapter())
    monkeypatch.setattr("agent.search_adapter.get_search_provider", lambda: OddURLSearch())

    resp = submit_research("http://localhost:8000", query="Testing odd URLs", mock=False)
    assert resp["status"] == "done"
    # Ensure valid URLs are preserved and empty ones do not break reporter
    assert "https://valid-domain.org/paper" in resp["source_urls"]
    assert "" not in resp["source_urls"]


# ---------------------------------------------------------------------------
# Scenario 11: SQLite Persistence and Fallback on Purged In-Memory Cache
# ---------------------------------------------------------------------------
def test_e2e_sqlite_persistence_and_cache_purging(api_client_transport):
    """Session can be re-fetched from SQLite even after being purged from in-memory dict."""
    resp = submit_research("http://localhost:8000", query="Persistence verification", mock=True)
    session_id = resp["session_id"]

    # Purge from in-memory dictionary
    assert session_id in _sessions
    del _sessions[session_id]

    # Re-fetch through client; should be loaded from SQLite
    loaded = get_session_details("http://localhost:8000", session_id)
    assert loaded["session_id"] == session_id
    assert loaded["query"] == "Persistence verification"
    assert len(loaded["evidence"]) > 0


# ---------------------------------------------------------------------------
# Scenario 12: Backend Down / Connection Error
# ---------------------------------------------------------------------------
def test_e2e_backend_connection_failure():
    """Client raises ConnectionFailedError with command tips when backend is unreachable."""
    with patch("httpx.post", side_effect=httpx.ConnectError("Connection refused")):
        with pytest.raises(ConnectionFailedError, match="uvicorn backend.main:app"):
            submit_research("http://localhost:8000", query="Test offline")
