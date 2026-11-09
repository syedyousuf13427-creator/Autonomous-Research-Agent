"""
tests/test_frontend_client.py
Unit tests for the frontend API client (frontend/api_client.py).
Tests error handling, connection failures, validation, and endpoint integration.
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import httpx
import pytest

from frontend.api_client import (
    APIClientError,
    ConnectionFailedError,
    RequestTimeoutError,
    ServerError,
    ServiceUnavailableError,
    SessionNotFoundError,
    ValidationError,
    check_health,
    get_session_details,
    list_sessions,
    submit_research,
)


def test_check_health_online():
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = {"status": "ok"}
    with patch("httpx.get", return_value=mock_resp):
        assert check_health("http://localhost:8000") is True


def test_check_health_offline():
    with patch("httpx.get", side_effect=httpx.ConnectError("Connection refused")):
        assert check_health("http://localhost:8000") is False


def test_check_health_non_200():
    mock_resp = MagicMock(status_code=500)
    with patch("httpx.get", return_value=mock_resp):
        assert check_health("http://localhost:8000") is False


def test_submit_research_empty_query_raises_validation_error():
    with pytest.raises(ValidationError, match="must not be empty"):
        submit_research("http://localhost:8000", "   \t\n  ")


def test_submit_research_success():
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = {
        "session_id": "session-123",
        "query": "Quantum AI",
        "status": "done",
        "message": "Research completed",
        "report_md": "# Research Report",
        "subtasks": ["Subtask 1"],
        "source_urls": ["https://arxiv.org/abs/2401.00001"],
        "evidence": [],
        "gaps": [],
    }
    with patch("httpx.post", return_value=mock_resp) as mock_post:
        result = submit_research("http://localhost:8000", "Quantum AI", mock=True)
        assert result["session_id"] == "session-123"
        assert result["status"] == "done"
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        assert kwargs["json"] == {"query": "Quantum AI", "mock": True}


def test_submit_research_connection_error():
    with patch("httpx.post", side_effect=httpx.ConnectError("Offline")):
        with pytest.raises(ConnectionFailedError, match="Cannot connect to backend"):
            submit_research("http://localhost:8000", "Quantum AI")


def test_submit_research_timeout():
    with patch("httpx.post", side_effect=httpx.TimeoutException("Timeout")):
        with pytest.raises(RequestTimeoutError, match="timed out"):
            submit_research("http://localhost:8000", "Quantum AI")


def test_submit_research_503_service_unavailable():
    mock_resp = MagicMock(status_code=503)
    mock_resp.json.return_value = {"detail": "No LLM API key configured"}
    with patch("httpx.post", return_value=mock_resp):
        with pytest.raises(ServiceUnavailableError, match="No LLM API key"):
            submit_research("http://localhost:8000", "Quantum AI", mock=False)


def test_submit_research_500_server_error():
    mock_resp = MagicMock(status_code=500, text="Internal error")
    mock_resp.json.return_value = {"detail": "Workflow failed unexpectedly"}
    with patch("httpx.post", return_value=mock_resp):
        with pytest.raises(ServerError, match="Workflow failed unexpectedly"):
            submit_research("http://localhost:8000", "Quantum AI")


def test_get_session_details_success():
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = {"session_id": "session-1", "query": "Agents", "status": "done"}
    with patch("httpx.get", return_value=mock_resp):
        details = get_session_details("http://localhost:8000", "session-1")
        assert details["session_id"] == "session-1"


def test_get_session_details_not_found():
    mock_resp = MagicMock(status_code=404)
    with patch("httpx.get", return_value=mock_resp):
        with pytest.raises(SessionNotFoundError, match="Session 'missing' not found"):
            get_session_details("http://localhost:8000", "missing")


def test_list_sessions_success():
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = {"sessions": [{"session_id": "s1", "query": "Q1", "status": "done"}]}
    with patch("httpx.get", return_value=mock_resp):
        sessions = list_sessions("http://localhost:8000")
        assert len(sessions) == 1
        assert sessions[0]["session_id"] == "s1"


def test_list_sessions_error_returns_empty():
    with patch("httpx.get", side_effect=httpx.ConnectError("Offline")):
        sessions = list_sessions("http://localhost:8000")
        assert sessions == []
