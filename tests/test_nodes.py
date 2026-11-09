"""
tests/test_nodes.py
Unit tests for each LangGraph workflow node (planner, searcher, extractor, verifier, gap detector, reporter).
"""
from __future__ import annotations

import pytest

from agent.llm_adapter import MockLLMAdapter
from agent.nodes.extractor import extractor_node
from agent.nodes.gap_detector import gap_detector_node
from agent.nodes.planner import planner_node
from agent.nodes.reporter import reporter_node
from agent.nodes.searcher import searcher_node
from agent.nodes.verifier import verifier_node
from agent.search_adapter import MockProvider, SearchHit, SearchProvider
from agent.state import (
    EvidenceChunk,
    LABEL_CONTRADICTED,
    LABEL_INSUFFICIENT,
    LABEL_SUPPORTED,
    ResearchState,
    SearchResult,
)


def _base_state(**kwargs) -> ResearchState:
    defaults: ResearchState = {
        "session_id": "test-session-123",
        "query": "Autonomous research agents",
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
    defaults.update(kwargs)
    return defaults


# ---------------------------------------------------------------------------
# Planner Node Tests
# ---------------------------------------------------------------------------

async def test_planner_node_success():
    state = _base_state()
    llm = MockLLMAdapter()
    result = await planner_node(state, llm=llm)

    assert "subtasks" in result
    assert len(result["subtasks"]) > 0
    assert result["subtasks_pending"] == result["subtasks"]
    assert result["status"] == "running"


async def test_planner_node_empty_query():
    state = _base_state(query="")
    result = await planner_node(state, llm=MockLLMAdapter())

    assert result["subtasks"] == []
    assert len(result.get("errors", [])) > 0


async def test_planner_node_malformed_llm_output():
    class BrokenLLM(MockLLMAdapter):
        async def chat(self, *args, **kwargs) -> str:
            return "not json at all"

    state = _base_state(query="AI Safety")
    result = await planner_node(state, llm=BrokenLLM())

    assert len(result["subtasks"]) > 0
    assert any("AI Safety" in s for s in result["subtasks"])


# ---------------------------------------------------------------------------
# Searcher Node Tests
# ---------------------------------------------------------------------------

async def test_searcher_node_success():
    state = _base_state(subtasks=["Survey autonomous agents"], subtasks_pending=["Survey autonomous agents"])
    provider = MockProvider()
    result = await searcher_node(state, search_provider=provider)

    assert "search_results" in result
    assert len(result["search_results"]) > 0
    assert result["search_iteration"] == 1
    first = result["search_results"][0]
    assert first["url"].startswith("http")
    assert len(first["snippet"]) > 0


async def test_searcher_node_handles_error():
    class FailingSearchProvider(SearchProvider):
        async def search(self, query: str, max_results: int = 5):
            raise ConnectionError("Network unreachable")

    state = _base_state(subtasks_pending=["Failing query"])
    result = await searcher_node(state, search_provider=FailingSearchProvider())

    assert result["search_results"] == []
    assert len(result.get("errors", [])) > 0
    assert result["search_iteration"] == 1


# ---------------------------------------------------------------------------
# Extractor Node Tests
# ---------------------------------------------------------------------------

async def test_extractor_node_success():
    search_results = [
        SearchResult(
            url="https://example.com/test",
            title="Test Title",
            snippet="Autonomous agents verify claims against passages to improve accuracy.",
            raw_content="...",
        )
    ]
    state = _base_state(search_results=search_results)
    llm = MockLLMAdapter()
    result = await extractor_node(state, llm=llm)

    assert "evidence" in result
    assert len(result["evidence"]) > 0
    chunk = result["evidence"][0]
    assert chunk["source_url"] == "https://example.com/test"
    assert chunk["source_title"] == "Test Title"
    assert len(chunk["claim"]) > 0


async def test_extractor_node_empty_search_results():
    state = _base_state(search_results=[])
    result = await extractor_node(state, llm=MockLLMAdapter())
    assert result["evidence"] == []


async def test_extractor_node_malformed_llm():
    class BrokenLLM(MockLLMAdapter):
        async def chat(self, *args, **kwargs) -> str:
            raise RuntimeError("Extraction failed")

    search_results = [
        SearchResult(
            url="https://example.com/fallback",
            title="Fallback Title",
            snippet="Valid snippet that should be preserved as fallback claim.",
            raw_content="",
        )
    ]
    state = _base_state(search_results=search_results)
    result = await extractor_node(state, llm=BrokenLLM())

    assert len(result["evidence"]) == 1
    assert result["evidence"][0]["source_url"] == "https://example.com/fallback"
    assert "Valid snippet" in result["evidence"][0]["claim"]


# ---------------------------------------------------------------------------
# Verifier Node Tests
# ---------------------------------------------------------------------------

async def test_verifier_node_supported():
    chunk: EvidenceChunk = {
        "id": "chunk-1",
        "subtask": "test",
        "claim": "Autonomous research agents improve factual accuracy.",
        "snippet": "Passage confirms agents improve factual accuracy by verifying claims.",
        "source_url": "https://example.com/1",
        "source_title": "Source 1",
        "retrieved_at": "2026-10-19T00:00:00Z",
        "retrieval_ms": 100,
        "verification_label": LABEL_INSUFFICIENT,
        "verification_reason": "",
        "contradicts": [],
    }
    state = _base_state(evidence=[chunk])
    result = await verifier_node(state, llm=MockLLMAdapter())

    assert len(result["evidence"]) == 1
    verified_chunk = result["evidence"][0]
    assert verified_chunk["verification_label"] == LABEL_SUPPORTED
    assert result["verified_count"] == 1


async def test_verifier_node_contradicted():
    class ContradictionLLM(MockLLMAdapter):
        async def chat(self, *args, **kwargs) -> str:
            return '{"label": "contradicted", "reason": "The snippet contradicts the claim directly."}'

    chunk: EvidenceChunk = {
        "id": "chunk-contradicted",
        "subtask": "test",
        "claim": "Earth is flat.",
        "snippet": "Satellite imagery proves the Earth is an oblate spheroid.",
        "source_url": "https://example.com/earth",
        "source_title": "NASA",
        "retrieved_at": "2026-10-19T00:00:00Z",
        "retrieval_ms": 100,
        "verification_label": LABEL_INSUFFICIENT,
        "verification_reason": "",
        "contradicts": [],
    }
    state = _base_state(evidence=[chunk])
    result = await verifier_node(state, llm=ContradictionLLM())

    assert result["evidence"][0]["verification_label"] == LABEL_CONTRADICTED
    assert "contradictions" in result
    assert len(result["contradictions"]) == 1


# ---------------------------------------------------------------------------
# Gap Detector Node Tests
# ---------------------------------------------------------------------------

async def test_gap_detector_node_identifies_gaps():
    state = _base_state(
        subtasks=["Topic A", "Topic B"],
        evidence=[],
        search_iteration=1,
    )
    result = await gap_detector_node(state, llm=MockLLMAdapter())

    assert "gaps" in result
    assert len(result["gaps"]) > 0
    assert "subtasks_pending" in result


# ---------------------------------------------------------------------------
# Reporter Node Tests
# ---------------------------------------------------------------------------

async def test_reporter_node_generates_markdown():
    state = _base_state(
        evidence=[
            {
                "id": "chunk-1",
                "subtask": "test",
                "claim": "Verification improves accuracy.",
                "snippet": "Studies show 3x improvement.",
                "source_url": "https://arxiv.org/abs/2401.00001",
                "source_title": "Advances in Autonomous Agents",
                "retrieved_at": "2026-10-19T00:00:00Z",
                "retrieval_ms": 50,
                "verification_label": LABEL_SUPPORTED,
                "verification_reason": "Verified",
                "contradicts": [],
            }
        ],
        gaps=["Longitudinal studies missing."],
    )
    result = await reporter_node(state, llm=MockLLMAdapter())

    assert "report_md" in result
    assert "# Research Report" in result["report_md"]
    assert result["status"] == "done"
