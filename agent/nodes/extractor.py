"""
agent/nodes/extractor.py
Extracts grounded factual claims and verbatim source passages from search results.
"""
from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from agent.llm_adapter import LLMAdapter, get_llm_adapter, parse_json_response
from agent.state import EvidenceChunk, LABEL_INSUFFICIENT, ResearchState
from backend.config import settings

logger = logging.getLogger(__name__)

EXTRACTOR_SYSTEM_PROMPT = (
    "You are an evidence extractor. For each search result, extract factual claims "
    "and verbatim quotes from the passage. Return a JSON list of objects with "
    "'claim' and 'relevant_quote' keys."
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


async def extractor_node(
    state: ResearchState,
    llm: LLMAdapter | None = None,
) -> dict[str, Any]:
    """Extract evidence chunks from unextracted search results."""
    search_results = state.get("search_results", [])
    if not search_results:
        return {"evidence": []}

    # Only extract from search results not already represented in evidence
    existing_urls = {e["source_url"] for e in state.get("evidence", [])}
    unprocessed = [r for r in search_results if r["url"] not in existing_urls]

    if not unprocessed:
        return {"evidence": []}

    adapter = llm or get_llm_adapter()
    new_chunks: list[EvidenceChunk] = []
    errors: list[str] = []

    for result in unprocessed:
        t0 = time.perf_counter()
        snippet = result.get("snippet", "").strip()
        url = result.get("url", "")
        title = result.get("title", "")

        if not snippet:
            continue

        try:
            raw = await adapter.chat(
                system=EXTRACTOR_SYSTEM_PROMPT,
                user=f"Search passage:\n{snippet}\nSource URL: {url}\nSource Title: {title}",
                expect_json=True,
                timeout=getattr(settings, "llm_timeout_s", 30.0),
            )
            parsed = parse_json_response(raw, context="extractor")
            if isinstance(parsed, list):
                for item in parsed:
                    if isinstance(item, dict) and "claim" in item:
                        elapsed_ms = int((time.perf_counter() - t0) * 1000)
                        quote = item.get("relevant_quote", "") or snippet[:200]
                        new_chunks.append(
                            EvidenceChunk(
                                id=str(uuid.uuid4()),
                                subtask=state.get("query", ""),
                                claim=str(item["claim"]).strip(),
                                snippet=str(quote).strip(),
                                source_url=url,
                                source_title=title,
                                retrieved_at=_now(),
                                retrieval_ms=elapsed_ms,
                                verification_label=LABEL_INSUFFICIENT,
                                verification_reason="",
                                contradicts=[],
                            )
                        )
        except Exception as exc:
            msg = f"Extraction failed for {url!r}: {exc}"
            logger.warning(msg)
            errors.append(msg)
            # Resilient fallback: preserve the passage directly as a candidate claim
            elapsed_ms = int((time.perf_counter() - t0) * 1000)
            new_chunks.append(
                EvidenceChunk(
                    id=str(uuid.uuid4()),
                    subtask=state.get("query", ""),
                    claim=snippet[:180].strip(),
                    snippet=snippet,
                    source_url=url,
                    source_title=title,
                    retrieved_at=_now(),
                    retrieval_ms=elapsed_ms,
                    verification_label=LABEL_INSUFFICIENT,
                    verification_reason="Extracted via passage fallback",
                    contradicts=[],
                )
            )

    logger.info("Extractor produced %d new evidence chunks", len(new_chunks))
    update: dict[str, Any] = {"evidence": new_chunks}
    if errors:
        update["errors"] = errors
    return update
