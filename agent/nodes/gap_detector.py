"""
agent/nodes/gap_detector.py
Identifies unanswered subtasks and creates targeted queries for iterative research.
"""
from __future__ import annotations

import logging
from typing import Any

from agent.llm_adapter import LLMAdapter, get_llm_adapter, parse_json_response
from agent.state import LABEL_SUPPORTED, ResearchState
from backend.config import settings

logger = logging.getLogger(__name__)

GAP_SYSTEM_PROMPT = (
    "You are a research gap detector. Compare the research subtasks against the verified "
    "evidence chunks collected so far. Identify which aspects are still unanswered or missing. "
    "Return a JSON list of missing topic or question strings."
)


async def gap_detector_node(
    state: ResearchState,
    llm: LLMAdapter | None = None,
) -> dict[str, Any]:
    """Identify research gaps and generate follow-up search queries."""
    subtasks = state.get("subtasks", [])
    evidence = state.get("evidence", [])
    verified_chunks = [c for c in evidence if c.get("verification_label") == LABEL_SUPPORTED]

    min_verified = getattr(settings, "min_verified_evidence", 2)
    current_iter = state.get("search_iteration", 0)
    max_iters = getattr(settings, "max_search_iterations", 3)

    # If we already have enough verified evidence or reached max iterations, stop generating gaps
    if len(verified_chunks) >= min_verified and current_iter >= max_iters:
        return {"gaps": [], "subtasks_pending": []}

    adapter = llm or get_llm_adapter()
    summary_of_evidence = "\n".join(
        f"- [{c.get('source_title', 'Source')}]: {c.get('claim', '')}" for c in verified_chunks
    ) or "(No verified evidence gathered yet)"

    user_prompt = (
        f"Original Query: {state.get('query', '')}\n"
        f"Planned Subtasks:\n" + "\n".join(f"- {s}" for s in subtasks) + "\n\n"
        f"Verified Evidence:\n{summary_of_evidence}"
    )

    new_gaps: list[str] = []
    try:
        raw = await adapter.chat(
            system=GAP_SYSTEM_PROMPT,
            user=user_prompt,
            expect_json=True,
            timeout=getattr(settings, "llm_timeout_s", 30.0),
        )
        parsed = parse_json_response(raw, context="gap_detector")
        if isinstance(parsed, list):
            new_gaps = [str(g).strip() for g in parsed if str(g).strip()]
    except Exception as exc:
        logger.warning("Gap detector call failed: %s; using heuristic fallback", exc)
        # Heuristic fallback: if we have subtasks with no matching evidence, flag them as gaps
        covered_text = " ".join(c.get("claim", "") + " " + c.get("snippet", "") for c in evidence).lower()
        new_gaps = [
            f"Insufficient coverage on: {s}" for s in subtasks if not any(w in covered_text for w in s.lower().split()[:2])
        ]

    # Only create follow-up subtasks if we have not reached max iterations
    follow_up_subtasks = new_gaps[:2] if current_iter < max_iters else []

    logger.info("Gap detector identified %d gaps (%d follow-up queries)", len(new_gaps), len(follow_up_subtasks))
    return {
        "gaps": new_gaps,
        "subtasks_pending": follow_up_subtasks,
    }
