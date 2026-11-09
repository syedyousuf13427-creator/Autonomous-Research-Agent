"""
agent/search_adapter.py
Pluggable web-search adapter.

Strategy
--------
* One abstract base class (SearchProvider) so we can swap providers via config.
* TavilyProvider  — primary; returns structured evidence snippets.
* SerperProvider  — fallback; wraps Google Search JSON API.
* MockProvider    — for tests and MOCK_MODE=true; zero network calls.

Retry / rate-limit policy
--------------------------
* Up to MAX_RETRIES attempts with exponential back-off (1 s, 2 s, 4 s).
* HTTP 429 triggers the same back-off.
* Per-request timeout of REQUEST_TIMEOUT_S seconds (default 15 s).
* All provider errors are re-raised as SearchError so callers handle one type.
"""
from __future__ import annotations

import asyncio
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import httpx

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)

MAX_RETRIES: int = 3
REQUEST_TIMEOUT_S: float = 15.0
BACKOFF_BASE_S: float = 1.0


# ── Domain types ────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class SearchHit:
    """One result from the search provider (before page extraction)."""
    url: str
    title: str
    snippet: str            # provider-supplied excerpt (≤ 300 chars)
    score: float = 0.0      # relevance score if available


class SearchError(RuntimeError):
    """Raised when all retries for a search query are exhausted."""


# ── Abstract base ────────────────────────────────────────────────────────────

class SearchProvider(ABC):
    """Interface every provider must implement."""

    @abstractmethod
    async def search(self, query: str, max_results: int = 5) -> list[SearchHit]:
        """Return up to *max_results* hits for *query*."""


# ── Retry helper ─────────────────────────────────────────────────────────────

async def _with_retry(coro_factory, label: str):
    """Call `coro_factory()` up to MAX_RETRIES times with exponential back-off."""
    last_exc: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return await coro_factory()
        except (httpx.TimeoutException, httpx.NetworkError) as exc:
            last_exc = exc
            wait = BACKOFF_BASE_S * (2 ** (attempt - 1))
            logger.warning("[%s] attempt %d/%d timed out; retrying in %.1fs", label, attempt, MAX_RETRIES, wait)
            await asyncio.sleep(wait)
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 429:
                retry_after = float(exc.response.headers.get("Retry-After", BACKOFF_BASE_S * attempt))
                logger.warning("[%s] rate-limited (429); sleeping %.1fs", label, retry_after)
                await asyncio.sleep(retry_after)
                last_exc = exc
            else:
                raise SearchError(f"HTTP {exc.response.status_code} from {label}: {exc}") from exc
    raise SearchError(f"{label} failed after {MAX_RETRIES} attempts") from last_exc


# ── Tavily provider ──────────────────────────────────────────────────────────

class TavilyProvider(SearchProvider):
    """
    Tavily Research API — returns structured evidence snippets ideal for RAG.
    https://docs.tavily.com/docs/python-sdk/tavily-search/api-reference
    """
    _BASE = "https://api.tavily.com/search"

    def __init__(self, api_key: str) -> None:
        if not api_key:
            raise ValueError("TAVILY_API_KEY is required for TavilyProvider")
        self._api_key = api_key

    async def search(self, query: str, max_results: int = 5) -> list[SearchHit]:
        payload = {
            "api_key": self._api_key,
            "query": query,
            "max_results": max_results,
            "search_depth": "advanced",
            "include_raw_content": False,
        }

        async def _call():
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_S) as client:
                resp = await client.post(self._BASE, json=payload)
                resp.raise_for_status()
                data = resp.json()
                return [
                    SearchHit(
                        url=r["url"],
                        title=r.get("title", r["url"]),
                        snippet=r.get("content", "")[:400],
                        score=r.get("score", 0.0),
                    )
                    for r in data.get("results", [])
                ]

        return await _with_retry(_call, "Tavily")


# ── Serper provider (fallback) ───────────────────────────────────────────────

class SerperProvider(SearchProvider):
    """
    Google Search via Serper.dev.
    https://serper.dev/
    """
    _BASE = "https://google.serper.dev/search"

    def __init__(self, api_key: str) -> None:
        if not api_key:
            raise ValueError("SERPER_API_KEY is required for SerperProvider")
        self._api_key = api_key

    async def search(self, query: str, max_results: int = 5) -> list[SearchHit]:
        headers = {"X-API-KEY": self._api_key, "Content-Type": "application/json"}
        payload = {"q": query, "num": max_results}

        async def _call():
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_S) as client:
                resp = await client.post(self._BASE, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
                hits = []
                for r in data.get("organic", [])[:max_results]:
                    hits.append(SearchHit(
                        url=r.get("link", ""),
                        title=r.get("title", ""),
                        snippet=r.get("snippet", "")[:400],
                    ))
                return hits

        return await _with_retry(_call, "Serper")


# ── Mock provider (tests / MOCK_MODE) ────────────────────────────────────────

_MOCK_HITS: list[SearchHit] = [
    SearchHit(
        url="https://arxiv.org/abs/2401.00001",
        title="Advances in Autonomous Research Agents (2024)",
        snippet=(
            "We present a comprehensive survey of autonomous research agents, "
            "covering planning, retrieval, and evidence verification. Our analysis "
            "of 120 systems shows a 3× improvement in factual accuracy when "
            "agents verify claims against source passages before reporting."
        ),
        score=0.95,
    ),
    SearchHit(
        url="https://proceedings.neurips.cc/paper/2023/ara-benchmark",
        title="ARA-Bench: Benchmarking Research Agents at Scale",
        snippet=(
            "ARA-Bench evaluates 40 research agent pipelines on 500 queries. "
            "Systems without claim verification hallucinate citations in 34 % "
            "of cases; verification-gated systems reduce this to 4 %."
        ),
        score=0.91,
    ),
    SearchHit(
        url="https://doi.org/10.1145/3580305.3599441",
        title="Research Gap Detection via Contrastive Embeddings",
        snippet=(
            "We show that contrastive embedding of evidence clusters identifies "
            "underexplored research areas with 78 % precision, outperforming "
            "keyword-frequency baselines by 22 percentage points."
        ),
        score=0.87,
    ),
]


class MockProvider(SearchProvider):
    """Returns a fixed list of hits — zero network I/O."""

    async def search(self, query: str, max_results: int = 5) -> list[SearchHit]:
        # Simulate slight latency so tests exercise async paths
        await asyncio.sleep(0.01)
        return _MOCK_HITS[:max_results]


# ── Factory ──────────────────────────────────────────────────────────────────

def make_search_provider(
    mock_mode: bool,
    tavily_api_key: str = "",
    serper_api_key: str = "",
) -> SearchProvider:
    """
    Return the best available provider in priority order:
    MockProvider > TavilyProvider > SerperProvider.
    Raises RuntimeError if no provider can be configured.
    """
    if mock_mode:
        logger.info("search_adapter: using MockProvider (MOCK_MODE=true)")
        return MockProvider()
    if tavily_api_key:
        logger.info("search_adapter: using TavilyProvider")
        return TavilyProvider(tavily_api_key)
    if serper_api_key:
        logger.info("search_adapter: using SerperProvider")
        return SerperProvider(serper_api_key)
    raise RuntimeError(
        "No search provider configured. "
        "Set TAVILY_API_KEY or SERPER_API_KEY in .env, or set MOCK_MODE=true."
    )


def get_search_provider(custom_settings=None) -> SearchProvider:
    """Convenience helper to instantiate a SearchProvider from backend.config.settings."""
    from backend.config import settings

    s = custom_settings or settings
    return make_search_provider(
        mock_mode=s.mock_mode,
        tavily_api_key=s.tavily_api_key,
        serper_api_key=s.serper_api_key,
    )
