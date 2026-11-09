"""
agent/nodes/planner.py
Decomposes a research query into focused subtasks.
"""
from __future__ import annotations

import logging
from typing import Any

from agent.llm_adapter import LLMAdapter, get_llm_adapter, parse_json_response
from agent.state import ResearchState
from backend.config import settings

logger = logging.getLogger(__name__)

PLANNER_SYSTEM_PROMPT = (
    "You are an autonomous research agent planner. Decompose the research question "
    "into clear, focused subtasks. Return a JSON list of subtask strings."
)


async def planner_node(
    state: ResearchState,
    llm: LLMAdapter | None = None,
) -> dict[str, Any]:
    """Generate subtasks for the research query."""
    query = state.get("query", "").strip()
    if not query:
        return {"subtasks": [], "subtasks_pending": [], "errors": ["Empty query provided to planner"]}

    adapter = llm or get_llm_adapter()
    max_subtasks = getattr(settings, "max_subtasks", 5)

    try:
        raw = await adapter.chat(
            system=PLANNER_SYSTEM_PROMPT,
            user=f'Research topic: "{query}"',
            expect_json=True,
            timeout=getattr(settings, "llm_timeout_s", 30.0),
        )
        parsed = parse_json_response(raw, context="planner")
        if isinstance(parsed, list) and all(isinstance(item, str) for item in parsed):
            subtasks = [s.strip() for s in parsed if s.strip()][:max_subtasks]
        else:
            raise ValueError(f"Planner did not return a list of strings: {parsed}")
    except Exception as exc:
        logger.warning("Planner LLM call or parsing failed (%s); using fallback subtasks", exc)
        subtasks = [
            f"Background and definitions of {query}",
            f"Current state of research on {query}",
            f"Practical challenges and limitations of {query}",
            f"Comparative analysis of approaches to {query}",
            f"Future directions and open problems in {query}",
        ][:max_subtasks]

    logger.info("Planner generated %d subtasks for session %s", len(subtasks), state.get("session_id", ""))
    return {
        "subtasks": subtasks,
        "subtasks_pending": subtasks,
        "status": "running",
    }
