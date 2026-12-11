"""
tests/test_api.py
Integration tests for FastAPI endpoints in mock mode.
"""
from __future__ import annotations

import aiosqlite
import httpx
import pytest

from backend.database import DB_PATH


async def test_health_check(async_client: httpx.AsyncClient):
    resp = await async_client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert isinstance(data["mock_mode"], bool)


async def test_root_endpoint(async_client: httpx.AsyncClient):
    resp = await async_client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert "Autonomous Research Agent API" in data["message"]
    assert data["docs"] == "/docs"


async def test_post_research_success(async_client: httpx.AsyncClient):
    payload = {"query": "Latest breakthroughs in quantum computing", "mock": True}
    resp = await async_client.post("/research", json=payload)
    assert resp.status_code == 200

    data = resp.json()
    assert "session_id" in data
    assert data["query"] == payload["query"]
    assert data["status"] == "done"
    assert data["message"] == "Research completed (mock mode)"


async def test_post_research_empty_query(async_client: httpx.AsyncClient):
    # Empty string
    resp = await async_client.post("/research", json={"query": ""})
    assert resp.status_code == 422
    assert "query must not be empty" in resp.json()["detail"]

    # Whitespace only
    resp_whitespace = await async_client.post("/research", json={"query": "   \n\t  "})
    assert resp_whitespace.status_code == 422
    assert "query must not be empty" in resp_whitespace.json()["detail"]


async def test_get_research_session_found(async_client: httpx.AsyncClient):
    # Create a session first
    create_resp = await async_client.post(
        "/research",
        json={"query": "Autonomous agent architectures", "mock": True},
    )
    assert create_resp.status_code == 200
    session_id = create_resp.json()["session_id"]

    # Fetch details
    fetch_resp = await async_client.get(f"/research/{session_id}")
    assert fetch_resp.status_code == 200

    data = fetch_resp.json()
    assert data["session_id"] == session_id
    assert data["query"] == "Autonomous agent architectures"
    assert data["status"] == "done"

    # Verify structured fields
    assert isinstance(data["subtasks"], list)
    assert len(data["subtasks"]) > 0

    assert isinstance(data["evidence"], list)
    assert len(data["evidence"]) > 0
    first_evidence = data["evidence"][0]
    for required_key in ("id", "claim", "snippet", "source_url", "source_title", "verified"):
        assert required_key in first_evidence

    assert isinstance(data["gaps"], list)
    assert isinstance(data["contradictions"], list)
    assert isinstance(data["report_md"], str)
    assert "# Research Report:" in data["report_md"]
    assert "created_at" in data
    assert "updated_at" in data


async def test_get_research_session_not_found(async_client: httpx.AsyncClient):
    resp = await async_client.get("/research/non-existent-session-id")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Session not found"


async def test_list_sessions(async_client: httpx.AsyncClient):
    # Isolate this test from sessions created by earlier endpoint tests.
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM evidence_chunks")
        await db.execute("DELETE FROM research_sessions")
        await db.commit()

    # Initially empty due to isolated database and autouse memory fixture.
    empty_resp = await async_client.get("/sessions")
    assert empty_resp.status_code == 200
    assert empty_resp.json() == {"count": 0, "sessions": []}

    # Create two sessions
    await async_client.post("/research", json={"query": "Topic A"})
    await async_client.post("/research", json={"query": "Topic B"})

    # Verify the library reads durable records, not only the process cache.
    from backend.main import _sessions
    _sessions.clear()

    list_resp = await async_client.get("/sessions")
    assert list_resp.status_code == 200
    data = list_resp.json()
    assert data["count"] == 2
    assert len(data["sessions"]) == 2
    queries = {s["query"] for s in data["sessions"]}
    assert queries == {"Topic A", "Topic B"}


async def test_post_research_structured_response_fields(async_client: httpx.AsyncClient):
    """Verify that POST /research returns structured fields in response model."""
    resp = await async_client.post("/research", json={"query": "Quantum AI", "mock": True})
    assert resp.status_code == 200
    data = resp.json()

    assert data["status"] == "done"
    assert isinstance(data["subtasks"], list)
    assert len(data["subtasks"]) > 0
    assert isinstance(data["source_urls"], list)
    assert len(data["source_urls"]) > 0
    assert isinstance(data["evidence"], list)
    assert len(data["evidence"]) > 0
    assert isinstance(data["gaps"], list)
    assert isinstance(data["report_md"], str)
    assert len(data["report_md"]) > 0


async def test_post_research_unconfigured_credentials_returns_503(
    async_client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch
):
    """When mock=False and no credentials are configured, endpoint returns 503."""
    from backend.config import settings

    monkeypatch.setattr(settings, "mock_mode", False)
    monkeypatch.setattr(settings, "openai_api_key", "")
    monkeypatch.setattr(settings, "anthropic_api_key", "")
    monkeypatch.setattr(settings, "gemini_api_key", "")

    resp = await async_client.post("/research", json={"query": "Test without keys", "mock": False})
    assert resp.status_code == 503
    assert "unavailable or unconfigured" in resp.json()["detail"].lower()


async def test_post_research_real_graph_workflow_mock_adapters(
    async_client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch
):
    """
    Test real LangGraph workflow execution invoked through FastAPI endpoint
    using mock adapters for LLM and search.
    """
    from agent.llm_adapter import MockLLMAdapter
    from agent.search_adapter import MockProvider

    monkeypatch.setattr("agent.llm_adapter.get_llm_adapter", lambda: MockLLMAdapter())
    monkeypatch.setattr("agent.search_adapter.get_search_provider", lambda: MockProvider())

    resp = await async_client.post(
        "/research",
        json={"query": "Autonomous agent graph architecture", "mock": False},
    )
    assert resp.status_code == 200
    data = resp.json()

    assert data["status"] == "done"
    assert data["message"] == "Research completed"
    assert len(data["subtasks"]) > 0
    assert len(data["source_urls"]) > 0
    assert len(data["evidence"]) > 0
    assert "# Research Report" in data["report_md"]

    # Verify session can be retrieved via GET endpoint
    session_id = data["session_id"]
    get_resp = await async_client.get(f"/research/{session_id}")
    assert get_resp.status_code == 200
    get_data = get_resp.json()
    assert get_data["session_id"] == session_id
    assert get_data["status"] == "done"


async def test_get_research_session_database_fallback(async_client: httpx.AsyncClient):
    """Verify that GET /research/{session_id} falls back to DB if removed from memory."""
    from backend.main import _sessions

    # Create session
    create_resp = await async_client.post(
        "/research",
        json={"query": "Database fallback test", "mock": True},
    )
    assert create_resp.status_code == 200
    session_id = create_resp.json()["session_id"]

    # Remove from in-memory cache
    assert session_id in _sessions
    del _sessions[session_id]

    # GET request should load from database
    fetch_resp = await async_client.get(f"/research/{session_id}")
    assert fetch_resp.status_code == 200
    data = fetch_resp.json()
    assert data["session_id"] == session_id
    assert data["query"] == "Database fallback test"
    assert data["status"] == "done"
    assert len(data["evidence"]) > 0

