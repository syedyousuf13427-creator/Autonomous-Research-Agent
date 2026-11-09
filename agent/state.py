"""
agent/state.py — LangGraph shared state schema.

All list fields use operator.add reducers so partial node updates
are merged safely by the graph runtime.
"""
from __future__ import annotations

import operator
from typing import Annotated, Any
from typing_extensions import TypedDict


# ---------------------------------------------------------------------------
# Verification label — the only three values a verifier may produce.
# NEVER accept an LLM's self-reported confidence score as proof;
# the label must be derived from comparing claim text to snippet text.
# ---------------------------------------------------------------------------
LABEL_SUPPORTED    = "supported"       # claim is directly stated in snippet
LABEL_CONTRADICTED = "contradicted"    # snippet explicitly negates the claim
LABEL_INSUFFICIENT = "insufficient"    # snippet related but doesn't confirm claim


class EvidenceChunk(TypedDict):
    """One piece of grounded evidence tied to a real source passage."""
    id: str                      # UUID
    subtask: str                 # research subtask that produced this
    claim: str                   # single declarative sentence
    snippet: str                 # verbatim passage from the source page
    source_url: str              # canonical URL — preserved always
    source_title: str            # page <title> or search result title
    retrieved_at: str            # ISO-8601 UTC timestamp of page fetch
    retrieval_ms: int            # milliseconds taken to fetch + parse
    verification_label: str      # one of LABEL_* constants above
    verification_reason: str     # one-sentence justification (mandatory)
    contradicts: list[str]       # chunk IDs this chunk contradicts


class SearchResult(TypedDict):
    """Raw hit from the search adapter, before extraction."""
    url: str
    title: str
    snippet: str        # provider excerpt (≤400 chars)
    raw_content: str    # page body text (fetched by page_extractor)


def _merge_evidence(left: list[EvidenceChunk], right: list[EvidenceChunk]) -> list[EvidenceChunk]:
    """Merge evidence chunks by ID: update existing chunk if ID matches, else append."""
    if not left:
        return list(right or [])
    if not right:
        return list(left)
    merged = {c["id"]: c for c in left}
    for c in right:
        merged[c["id"]] = c
    return list(merged.values())


class ResearchState(TypedDict):
    # ── Inputs ────────────────────────────────────────────────────────────
    session_id: str
    query: str

    # ── Planner ───────────────────────────────────────────────────────────
    subtasks: Annotated[list[str], operator.add]

    # ── Searcher ──────────────────────────────────────────────────────────
    search_results: Annotated[list[SearchResult], operator.add]

    # ── Extractor + Verifier ──────────────────────────────────────────────
    evidence: Annotated[list[EvidenceChunk], _merge_evidence]

    # ── Gap detector ──────────────────────────────────────────────────────
    gaps: Annotated[list[str], operator.add]
    # Subtasks the gap detector wants searched next (consumed by searcher)
    subtasks_pending: Annotated[list[str], operator.add]

    # ── Contradiction detector ─────────────────────────────────────────────
    contradictions: Annotated[list[dict[str, Any]], operator.add]

    # ── Reporter ──────────────────────────────────────────────────────────
    report_md: str

    # ── Loop-control ──────────────────────────────────────────────────────
    search_iteration: int        # how many search→extract cycles have run
    verified_count: int          # chunks whose label == "supported"

    # ── Bookkeeping ───────────────────────────────────────────────────────
    errors: Annotated[list[str], operator.add]
    status: str                  # pending | running | done | error
