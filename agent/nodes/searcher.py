"""
agent/nodes/searcher.py
Fetches live or mock search results for pending research subtasks.
"""
from __future__ import annotations

import logging
from typing import Any

from agent.search_adapter import SearchProvider, get_search_provider
from agent.state import ResearchState, SearchResult
from backend.config import settings
from backend.url_validator import validate_source_url

logger = logging.getLogger(__name__)


async def searcher_node(
    state: ResearchState,
    search_provider: SearchProvider | None = None,
) -> dict[str, Any]:
    """Execute search for pending research subtasks and collect SearchResult objects."""
    provider = search_provider or get_search_provider()
    results_per_subtask = getattr(settings, "results_per_subtask", 3)

    # Determine subtasks to search in this iteration
    subtasks = state.get("subtasks_pending", [])
    if not subtasks:
        subtasks = state.get("subtasks", [])

    # Identify which queries have already been searched to avoid repeating work
    existing_searches = {
        res.get("snippet", "")[:60] for res in state.get("search_results", [])
    }

    # Process up to 2 pending subtasks per iteration to stay focused
    to_search = subtasks[:2] if subtasks else [state.get("query", "")]

    new_results: list[SearchResult] = []
    errors: list[str] = []

    for query in to_search:
        if not query.strip():
            continue
        try:
            hits = await provider.search(query=query, max_results=results_per_subtask)
            for hit in hits:
                # Reject invalid, empty, or placeholder URLs
                is_valid, norm_url = validate_source_url(hit.url, allow_placeholder=False)
                if not is_valid:
                    logger.debug("searcher_node: skipping invalid or placeholder URL: %r", hit.url)
                    continue

                # Deduplicate by URL within the batch and previous state
                if any(r["url"] == norm_url for r in new_results) or any(
                    r["url"] == norm_url for r in state.get("search_results", [])
                ):
                    continue

                new_results.append(
                    SearchResult(
                        url=norm_url,
                        title=hit.title,
                        snippet=hit.snippet,
                        raw_content=hit.snippet,
                    )
                )
        except Exception as exc:
            msg = f"Search failed for query {query!r}: {exc}"
            logger.warning(msg)
            errors.append(msg)

    current_iter = state.get("search_iteration", 0)
    logger.info(
        "Searcher iteration %d yielded %d new results (%d errors)",
        current_iter + 1,
        len(new_results),
        len(errors),
    )

    update: dict[str, Any] = {
        "search_results": new_results,
        "search_iteration": current_iter + 1,
    }
    if errors:
        update["errors"] = errors
    return update
