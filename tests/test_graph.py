"""
tests/test_graph.py
Workflow integration tests for the LangGraph research graph.
Tests routing, iteration-limit termination, empty search handling, and end-to-end execution.
"""
from __future__ import annotations

import pytest

from agent.graph import build_research_graph, run_research_workflow, should_continue
from agent.llm_adapter import MockLLMAdapter
from agent.search_adapter import MockProvider, SearchProvider
from agent.state import LABEL_SUPPORTED, ResearchState
from backend.config import settings


def _make_state(**kwargs) -> ResearchState:
    base: ResearchState = {
        "session_id": "test-graph-session",
        "query": "Autonomous research agents",
        "subtasks": ["Define agents", "Explore verification"],
        "search_results": [],
        "evidence": [],
        "gaps": [],
        "subtasks_pending": [],
        "contradictions": [],
        "report_md": "",
        "search_iteration": 1,
        "verified_count": 0,
        "errors": [],
        "status": "running",
    }
    base.update(kwargs)
    return base


# ---------------------------------------------------------------------------
# Routing and Condition Tests
# ---------------------------------------------------------------------------

def test_should_continue_iteration_limit():
    # If search_iteration reaches max_search_iterations, must route to "reporter"
    state = _make_state(
        search_iteration=settings.max_search_iterations,
        subtasks_pending=["Another pending topic"],
        verified_count=0,
    )
    assert should_continue(state) == "reporter"


def test_should_continue_sufficient_evidence_no_pending():
    # If minimum verified evidence met and no pending subtasks, route to "reporter"
    state = _make_state(
        search_iteration=1,
        verified_count=settings.min_verified_evidence,
        subtasks_pending=[],
    )
    assert should_continue(state) == "reporter"


def test_should_continue_loops_to_searcher():
    # If pending subtasks exist and under iteration limit, route to "searcher"
    state = _make_state(
        search_iteration=1,
        verified_count=0,
        subtasks_pending=["Pending subtask query"],
    )
    assert should_continue(state) == "searcher"


# ---------------------------------------------------------------------------
# Workflow End-to-End Execution Tests
# ---------------------------------------------------------------------------

async def test_graph_compiles_successfully():
    graph = build_research_graph(llm=MockLLMAdapter(), search_provider=MockProvider())
    assert graph is not None


async def test_full_research_workflow_mock():
    # Run entire workflow end-to-end with mock adapters
    final_state = await run_research_workflow(
        query="State-of-the-art in autonomous research agents",
        llm=MockLLMAdapter(),
        search_provider=MockProvider(),
    )

    assert final_state["status"] == "done"
    assert len(final_state["subtasks"]) > 0
    assert len(final_state["search_results"]) > 0
    assert len(final_state["evidence"]) > 0
    assert isinstance(final_state["report_md"], str)
    assert len(final_state["report_md"]) > 100
    assert "# Research Report" in final_state["report_md"]
    assert final_state["search_iteration"] <= settings.max_search_iterations


async def test_workflow_handles_empty_search_provider():
    # Test graceful degradation when search provider returns no hits
    class EmptySearchProvider(SearchProvider):
        async def search(self, query: str, max_results: int = 5):
            return []

    final_state = await run_research_workflow(
        query="Obscure query with no web results",
        llm=MockLLMAdapter(),
        search_provider=EmptySearchProvider(),
    )

    # Workflow must not crash; should still terminate at "done" with report
    assert final_state["status"] == "done"
    assert final_state["search_iteration"] <= settings.max_search_iterations
    assert "# Research Report" in final_state["report_md"]


async def test_workflow_strict_iteration_limit():
    # Force gap detector to always create new pending subtasks
    class PersistentGapLLM(MockLLMAdapter):
        async def chat(self, system: str, user: str, *args, **kwargs) -> str:
            if "gap" in system.lower() or "missing" in system.lower():
                return '["Never-ending gap A", "Never-ending gap B"]'
            return await super().chat(system, user, *args, **kwargs)

    final_state = await run_research_workflow(
        query="Query that keeps finding gaps",
        llm=PersistentGapLLM(),
        search_provider=MockProvider(),
    )

    # Even with endless gaps, the workflow must strictly terminate when max_search_iterations is reached
    assert final_state["status"] == "done"
    assert final_state["search_iteration"] == settings.max_search_iterations


async def test_workflow_audit_logging(temp_db):
    session_id = "test-audit-workflow-session"
    await temp_db.execute("INSERT INTO research_sessions (id, query) VALUES (?, ?)", (session_id, "Audit test"))
    await temp_db.commit()

    final_state = await run_research_workflow(
        query="Audit test query",
        session_id=session_id,
        llm=MockLLMAdapter(),
        search_provider=MockProvider(),
        db=temp_db,
    )
    assert final_state["status"] == "done"

    # Verify audit events were written
    async with temp_db.execute("SELECT node, event_type FROM audit_events WHERE session_id = ?", (session_id,)) as cursor:
        rows = await cursor.fetchall()
        assert len(rows) > 0
        nodes = {r["node"] for r in rows}
        assert "planner" in nodes
        assert "reporter" in nodes
