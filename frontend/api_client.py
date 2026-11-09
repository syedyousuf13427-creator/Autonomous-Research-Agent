"""
frontend/api_client.py
Typed, resilient HTTP client interface between the Streamlit UI and the FastAPI backend.
"""
from __future__ import annotations

import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Custom Exceptions
# ---------------------------------------------------------------------------
class APIClientError(Exception):
    """Base exception for all API client errors."""


class ConnectionFailedError(APIClientError):
    """Raised when the backend server cannot be reached."""


class RequestTimeoutError(APIClientError):
    """Raised when the backend request exceeds the configured timeout."""


class ServiceUnavailableError(APIClientError):
    """Raised when the backend returns 503 (e.g., missing API credentials)."""


class ValidationError(APIClientError):
    """Raised when the backend returns 422 for invalid request parameters."""


class SessionNotFoundError(APIClientError):
    """Raised when the requested research session does not exist (404)."""


class ServerError(APIClientError):
    """Raised when the backend returns a 500 error."""


# ---------------------------------------------------------------------------
# API Client Functions
# ---------------------------------------------------------------------------
def check_health(backend_url: str, timeout: float = 5.0) -> bool:
    """
    Check if the FastAPI backend is online and healthy.
    Returns True if healthy, False otherwise.
    """
    url = f"{backend_url.rstrip('/')}/health"
    try:
        resp = httpx.get(url, timeout=timeout)
        return resp.status_code == 200 and resp.json().get("status") == "ok"
    except Exception as exc:
        logger.debug("Health check failed for %s: %s", url, exc)
        return False


def submit_research(
    backend_url: str,
    query: str,
    mock: bool = True,
    timeout: float = 120.0,
) -> dict[str, Any]:
    """
    Submit a research query to POST /research.
    Returns the parsed JSON response dictionary.
    """
    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValidationError("Research question must not be empty.")

    url = f"{backend_url.rstrip('/')}/research"
    payload = {"query": cleaned_query, "mock": mock}

    try:
        resp = httpx.post(url, json=payload, timeout=timeout)
    except httpx.ConnectError as exc:
        raise ConnectionFailedError(
            f"Cannot connect to backend at {backend_url}. Make sure FastAPI is running "
            "(uvicorn backend.main:app --port 8000)."
        ) from exc
    except httpx.TimeoutException as exc:
        raise RequestTimeoutError(
            f"Research request timed out after {timeout:.0f} seconds."
        ) from exc
    except Exception as exc:
        raise APIClientError(f"Network error: {exc}") from exc

    if resp.status_code == 200:
        return resp.json()
    elif resp.status_code == 422:
        detail = resp.json().get("detail", "Validation error")
        raise ValidationError(f"Invalid request: {detail}")
    elif resp.status_code == 503:
        detail = resp.json().get("detail", "Service unavailable")
        raise ServiceUnavailableError(detail)
    elif resp.status_code >= 500:
        detail = resp.json().get("detail", resp.text)
        raise ServerError(f"Backend internal error ({resp.status_code}): {detail}")
    else:
        raise APIClientError(f"Unexpected response ({resp.status_code}): {resp.text}")


def get_session_details(
    backend_url: str,
    session_id: str,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """
    Fetch full results for a completed session by ID from GET /research/{session_id}.
    """
    url = f"{backend_url.rstrip('/')}/research/{session_id}"
    try:
        resp = httpx.get(url, timeout=timeout)
    except httpx.ConnectError as exc:
        raise ConnectionFailedError(f"Cannot connect to backend: {exc}") from exc
    except httpx.TimeoutException as exc:
        raise RequestTimeoutError(f"Request timed out fetching session {session_id}.") from exc
    except Exception as exc:
        raise APIClientError(f"Network error: {exc}") from exc

    if resp.status_code == 200:
        return resp.json()
    elif resp.status_code == 404:
        raise SessionNotFoundError(f"Session '{session_id}' not found.")
    else:
        raise APIClientError(f"Failed to fetch session ({resp.status_code}): {resp.text}")


def list_sessions(backend_url: str, timeout: float = 10.0) -> list[dict[str, Any]]:
    """
    List previous sessions from GET /sessions.
    Returns list of session summary dictionaries.
    """
    url = f"{backend_url.rstrip('/')}/sessions"
    try:
        resp = httpx.get(url, timeout=timeout)
        if resp.status_code == 200:
            return resp.json().get("sessions", [])
        return []
    except Exception as exc:
        logger.debug("Failed to list sessions from %s: %s", url, exc)
        return []


# ---------------------------------------------------------------------------
# Literature Search
# ---------------------------------------------------------------------------
def search_literature(
    backend_url: str,
    query: str,
    limit: int = 20,
    mock: bool = True,
    sources: list[str] | None = None,
    timeout: float = 30.0,
) -> list[dict[str, Any]]:
    """Search academic literature via POST /literature/search."""
    url = f"{backend_url.rstrip('/')}/literature/search"
    payload: dict[str, Any] = {"query": query, "limit": limit, "mock": mock}
    if sources:
        payload["sources"] = sources
    try:
        resp = httpx.post(url, json=payload, timeout=timeout)
        if resp.status_code == 200:
            return resp.json().get("papers", [])
        logger.warning("Literature search error %d: %s", resp.status_code, resp.text)
        return []
    except Exception as exc:
        logger.warning("Literature search failed: %s", exc)
        return []


# ---------------------------------------------------------------------------
# Citation Manager
# ---------------------------------------------------------------------------
def get_citations(backend_url: str, timeout: float = 10.0) -> list[dict[str, Any]]:
    """Fetch all saved citations from GET /citations."""
    url = f"{backend_url.rstrip('/')}/citations"
    try:
        resp = httpx.get(url, timeout=timeout)
        if resp.status_code == 200:
            return resp.json().get("citations", [])
        return []
    except Exception as exc:
        logger.warning("get_citations failed: %s", exc)
        return []


def save_citation_api(
    backend_url: str,
    citation: dict[str, Any],
    timeout: float = 10.0,
) -> str | None:
    """Save a citation via POST /citations. Returns the citation ID or None on error."""
    url = f"{backend_url.rstrip('/')}/citations"
    try:
        resp = httpx.post(url, json=citation, timeout=timeout)
        if resp.status_code == 200:
            return resp.json().get("id")
        logger.warning("save_citation error %d: %s", resp.status_code, resp.text)
        return None
    except Exception as exc:
        logger.warning("save_citation failed: %s", exc)
        return None


def delete_citation_api(
    backend_url: str,
    citation_id: str,
    timeout: float = 10.0,
) -> bool:
    """Delete a citation via DELETE /citations/{id}. Returns True on success."""
    url = f"{backend_url.rstrip('/')}/citations/{citation_id}"
    try:
        resp = httpx.delete(url, timeout=timeout)
        return resp.status_code == 200
    except Exception as exc:
        logger.warning("delete_citation failed: %s", exc)
        return False


# ---------------------------------------------------------------------------
# PDF Processor
# ---------------------------------------------------------------------------
def upload_pdf_api(
    backend_url: str,
    filename: str,
    pdf_bytes: bytes,
    timeout: float = 60.0,
) -> dict[str, Any] | None:
    """Upload a PDF via POST /pdf/upload. Returns the document metadata or None."""
    url = f"{backend_url.rstrip('/')}/pdf/upload"
    try:
        resp = httpx.post(
            url,
            files={"file": (filename, pdf_bytes, "application/pdf")},
            timeout=timeout,
        )
        if resp.status_code == 200:
            return resp.json()
        logger.warning("upload_pdf error %d: %s", resp.status_code, resp.text)
        return None
    except Exception as exc:
        logger.warning("upload_pdf failed: %s", exc)
        return None


def list_pdf_docs_api(backend_url: str, timeout: float = 10.0) -> list[dict[str, Any]]:
    """List uploaded PDF documents from GET /pdf/documents."""
    url = f"{backend_url.rstrip('/')}/pdf/documents"
    try:
        resp = httpx.get(url, timeout=timeout)
        if resp.status_code == 200:
            return resp.json().get("documents", [])
        return []
    except Exception as exc:
        logger.warning("list_pdf_docs failed: %s", exc)
        return []


def chat_pdf_api(
    backend_url: str,
    doc_id: str,
    message: str,
    mock: bool = True,
    timeout: float = 60.0,
) -> dict[str, Any]:
    """Send a chat message for a PDF document via POST /pdf/{doc_id}/chat."""
    url = f"{backend_url.rstrip('/')}/pdf/{doc_id}/chat"
    try:
        resp = httpx.post(url, json={"message": message, "mock": mock}, timeout=timeout)
        if resp.status_code == 200:
            return resp.json()
        return {"response": f"Error {resp.status_code}: {resp.text}", "history": []}
    except Exception as exc:
        logger.warning("chat_pdf failed: %s", exc)
        return {"response": f"Connection error: {exc}", "history": []}


# ---------------------------------------------------------------------------
# Literature Review
# ---------------------------------------------------------------------------
def generate_literature_review_api(
    backend_url: str,
    topic: str,
    papers: list[dict[str, Any]],
    style: str = "thematic",
    mock: bool = True,
    timeout: float = 120.0,
) -> dict[str, Any] | None:
    """Generate a literature review via POST /literature/review."""
    url = f"{backend_url.rstrip('/')}/literature/review"
    payload = {"topic": topic, "papers": papers, "style": style, "mock": mock}
    try:
        resp = httpx.post(url, json=payload, timeout=timeout)
        if resp.status_code == 200:
            return resp.json()
        logger.warning("literature_review error %d: %s", resp.status_code, resp.text)
        return None
    except Exception as exc:
        logger.warning("generate_literature_review failed: %s", exc)
        return None

