"""
agent/graph.py
LangGraph research workflow compiling planner, searcher, extractor, verifier, gap detector, and reporter.
"""
from __future__ import annotations

import logging
import uuid
from typing import Any, Callable

from langgraph.graph import END, START, StateGraph

from agent.audit import log_event
from agent.llm_adapter import LLMAdapter
from agent.nodes.extractor import extractor_node
from agent.nodes.gap_detector import gap_detector_node
from agent.nodes.planner import planner_node
from agent.nodes.reporter import reporter_node
from agent.nodes.searcher import searcher_node
from agent.nodes.verifier import verifier_node
from agent.search_adapter import SearchProvider
from agent.state import ResearchState
from backend.config import settings

logger = logging.getLogger(__name__)


def should_continue(state: ResearchState) -> str:
    """
    Decide whether to loop back for another search iteration or proceed to report.
    Guarantees termination via strict iteration limit.
    """
    max_iters = getattr(settings, "max_search_iterations", 3)
    min_verified = getattr(settings, "min_verified_evidence", 2)

    current_iter = state.get("search_iteration", 0)
    verified_count = state.get("verified_count", 0)
    pending_subtasks = [s for s in state.get("subtasks_pending", []) if s.strip()]

    # 1. Hard iteration cap reached
    if current_iter >= max_iters:
        logger.info("should_continue: iteration cap reached (%d/%d) -> reporter", current_iter, max_iters)
        return "reporter"

    # 2. Sufficient verified evidence and no critical pending follow-ups
    if verified_count >= min_verified and not pending_subtasks:
        logger.info("should_continue: satisfied with %d verified chunks -> reporter", verified_count)
        return "reporter"

    # 3. Follow-up subtasks exist and we are within iteration limit
    if pending_subtasks and current_iter < max_iters:
        logger.info(
            "should_continue: looping to searcher (iter %d/%d, %d pending subtasks)",
            current_iter,
            max_iters,
            len(pending_subtasks),
        )
        return "searcher"

    return "reporter"


def build_research_graph(
    llm: LLMAdapter | None = None,
    search_provider: SearchProvider | None = None,
    db: Any = None,
) -> Any:
    """
    Assemble and compile the ResearchState LangGraph workflow.
    Supports dependency injection for testing.
    """
    graph = StateGraph(ResearchState)

    # Wrap nodes with bound dependencies if provided
    async def _planner(state: ResearchState) -> dict[str, Any]:
        sid = state.get("session_id", "")
        await log_event(db, sid, "planner", "node_start")
        update = await planner_node(state, llm=llm)
        await log_event(db, sid, "planner", "node_end", {"subtasks_count": len(update.get("subtasks", []))})
        return update

    async def _searcher(state: ResearchState) -> dict[str, Any]:
        sid = state.get("session_id", "")
        await log_event(db, sid, "searcher", "node_start")
        update = await searcher_node(state, search_provider=search_provider)
        await log_event(db, sid, "searcher", "node_end", {"results_count": len(update.get("search_results", []))})
        return update

    async def _extractor(state: ResearchState) -> dict[str, Any]:
        sid = state.get("session_id", "")
        await log_event(db, sid, "extractor", "node_start")
        update = await extractor_node(state, llm=llm)
        await log_event(db, sid, "extractor", "node_end", {"evidence_count": len(update.get("evidence", []))})
        return update

    async def _verifier(state: ResearchState) -> dict[str, Any]:
        sid = state.get("session_id", "")
        await log_event(db, sid, "verifier", "node_start")
        update = await verifier_node(state, llm=llm)
        await log_event(db, sid, "verifier", "node_end", {"verified_count": update.get("verified_count", 0)})
        return update

    async def _gap_detector(state: ResearchState) -> dict[str, Any]:
        sid = state.get("session_id", "")
        await log_event(db, sid, "gap_detector", "node_start")
        update = await gap_detector_node(state, llm=llm)
        await log_event(db, sid, "gap_detector", "node_end", {"gaps_count": len(update.get("gaps", []))})
        return update

    async def _reporter(state: ResearchState) -> dict[str, Any]:
        sid = state.get("session_id", "")
        await log_event(db, sid, "reporter", "node_start")
        update = await reporter_node(state, llm=llm)
        await log_event(db, sid, "reporter", "node_end", {"report_len": len(update.get("report_md", ""))})
        return update

    # Add nodes
    graph.add_node("planner", _planner)
    graph.add_node("searcher", _searcher)
    graph.add_node("extractor", _extractor)
    graph.add_node("verifier", _verifier)
    graph.add_node("gap_detector", _gap_detector)
    graph.add_node("reporter", _reporter)

    # Add edges
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "searcher")
    graph.add_edge("searcher", "extractor")
    graph.add_edge("extractor", "verifier")
    graph.add_edge("verifier", "gap_detector")

    # Conditional feedback loop edge
    graph.add_conditional_edges(
        "gap_detector",
        should_continue,
        {
            "searcher": "searcher",
            "reporter": "reporter",
        },
    )

    graph.add_edge("reporter", END)

    return graph.compile()


async def run_research_workflow(
    query: str,
    session_id: str | None = None,
    llm: LLMAdapter | None = None,
    search_provider: SearchProvider | None = None,
    db: Any = None,
) -> ResearchState:
    """Convenience helper to run an entire research workflow from start to finish."""
    app = build_research_graph(llm=llm, search_provider=search_provider, db=db)
    init_state: ResearchState = {
        "session_id": session_id or str(uuid.uuid4()),
        "query": query,
        "subtasks": [],
        "search_results": [],
        "evidence": [],
        "gaps": [],
        "subtasks_pending": [],
        "contradictions": [],
        "report_md": "",
        "search_iteration": 0,
        "verified_count": 0,
        "errors": [],
        "status": "pending",
    }
    return await app.ainvoke(init_state)
