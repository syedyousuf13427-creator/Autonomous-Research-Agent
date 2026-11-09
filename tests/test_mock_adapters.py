"""
tests/test_mock_adapters.py
Unit tests for mock adapters (LLM, search, audit) when MOCK_MODE=True.
"""
from __future__ import annotations

import json
import pytest

from agent.llm_adapter import (
    AnthropicAdapter,
    LLMError,
    MockLLMAdapter,
    OpenAIAdapter,
    get_llm_adapter,
    make_llm_adapter,
    parse_json_response,
)
from agent.search_adapter import (
    MockProvider,
    SearchHit,
    TavilyProvider,
    SerperProvider,
    make_search_provider,
)
from agent.audit import log_event


# ---------------------------------------------------------------------------
# MockLLMAdapter tests
# ---------------------------------------------------------------------------

async def test_mock_llm_planner_prompt():
    adapter = MockLLMAdapter()
    resp = await adapter.chat(
        system="Generate subtasks and a plan for the query",
        user='Research topic: "Quantum Computing in Drug Discovery"',
    )
    subtasks = json.loads(resp)
    assert isinstance(subtasks, list)
    assert len(subtasks) == 5
    assert any("Quantum Computing in Drug Discovery" in s for s in subtasks)


async def test_mock_llm_extractor_prompt():
    adapter = MockLLMAdapter()
    resp = await adapter.chat(
        system="Extract claims and evidence from the passage",
        user="Passage text goes here...",
        expect_json=True,
    )
    extracted = json.loads(resp)
    assert isinstance(extracted, list)
    assert len(extracted) >= 1
    assert "claim" in extracted[0]
    assert "relevant_quote" in extracted[0]


async def test_mock_llm_verifier_prompt():
    adapter = MockLLMAdapter()
    resp = await adapter.chat(
        system="Verify if the claim is supported by the passage",
        user="Check claim vs snippet",
        expect_json=True,
    )
    data = json.loads(resp)
    assert data["label"] == "supported"
    assert "reason" in data
    assert "quoted_sentence" in data


async def test_mock_llm_gap_detector_prompt():
    adapter = MockLLMAdapter()
    resp = await adapter.chat(
        system="Detect missing gaps in the research evidence",
        user="Evidence collected so far...",
    )
    gaps = json.loads(resp)
    assert isinstance(gaps, list)
    assert len(gaps) >= 1


async def test_mock_llm_contradiction_prompt():
    adapter = MockLLMAdapter()
    resp = await adapter.chat(
        system="Identify contradictions or conflict between claims",
        user="Claim pairs...",
    )
    contradictions = json.loads(resp)
    assert isinstance(contradictions, list)
    assert len(contradictions) == 0


async def test_mock_llm_reporter_prompt():
    adapter = MockLLMAdapter()
    resp = await adapter.chat(
        system="Write a final markdown research report",
        user="Context and evidence...",
    )
    assert "# Research Report" in resp
    assert "## Executive Summary" in resp
    assert "## Key Findings" in resp
    assert "## References" in resp


async def test_mock_llm_fallback_prompt():
    adapter = MockLLMAdapter()
    resp_text = await adapter.chat(
        system="Unknown task instructions",
        user="Some input",
        expect_json=False,
    )
    assert resp_text == "Done."

    resp_json = await adapter.chat(
        system="Unknown task instructions",
        user="Some input",
        expect_json=True,
    )
    parsed = json.loads(resp_json)
    assert parsed == {"result": "ok"}


def test_make_llm_adapter_factory():
    # Mock mode should return MockLLMAdapter
    adapter = make_llm_adapter(mock_mode=True)
    assert isinstance(adapter, MockLLMAdapter)

    # Real mode without API keys must raise RuntimeError
    with pytest.raises(RuntimeError, match="No LLM provider configured"):
        make_llm_adapter(mock_mode=False, openai_api_key="", anthropic_api_key="")

    # Real mode with Anthropic API key and Claude model
    anthropic_adapter = make_llm_adapter(
        mock_mode=False,
        anthropic_api_key="test-anthropic-key",
        model="claude-3-5-sonnet-20240620",
    )
    assert isinstance(anthropic_adapter, AnthropicAdapter)

    # Real mode with OpenAI API key and GPT model
    openai_adapter = make_llm_adapter(
        mock_mode=False,
        openai_api_key="test-openai-key",
        model="gpt-4o-mini",
    )
    assert isinstance(openai_adapter, OpenAIAdapter)


def test_get_llm_adapter_with_backend_settings():
    from backend.config import settings

    # Default settings has mock_mode=True
    adapter = get_llm_adapter()
    assert isinstance(adapter, MockLLMAdapter)

    # When mock_mode=False with custom Settings override
    from backend.config import Settings
    custom_anthropic = Settings(
        mock_mode=False,
        anthropic_api_key="sk-ant-test",
        llm_model="claude-3-5-sonnet-20240620",
    )
    adapter_anthropic = get_llm_adapter(custom_anthropic)
    assert isinstance(adapter_anthropic, AnthropicAdapter)


def test_openai_adapter_missing_key():
    with pytest.raises(ValueError, match="OPENAI_API_KEY is required"):
        OpenAIAdapter(api_key="")


def test_anthropic_adapter_missing_key():
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY is required"):
        AnthropicAdapter(api_key="")


async def test_anthropic_adapter_chat_mocked():
    from unittest.mock import AsyncMock, patch
    from langchain_anthropic import ChatAnthropic
    from langchain_core.messages import AIMessage

    adapter = AnthropicAdapter(api_key="sk-ant-test", model="claude-3-5-sonnet-20240620")
    with patch.object(ChatAnthropic, "ainvoke", new_callable=AsyncMock) as mock_ainvoke:
        mock_ainvoke.return_value = AIMessage(content="Simulated Anthropic response")
        resp = await adapter.chat(system="System test", user="User test")
        assert resp == "Simulated Anthropic response"
        mock_ainvoke.assert_awaited_once()


async def test_anthropic_adapter_chat_list_content_mocked():
    from unittest.mock import AsyncMock, patch
    from langchain_anthropic import ChatAnthropic
    from langchain_core.messages import AIMessage

    adapter = AnthropicAdapter(api_key="sk-ant-test", model="claude-3-5-sonnet-20240620")
    # Anthropic sometimes returns content as a list of text blocks
    with patch.object(ChatAnthropic, "ainvoke", new_callable=AsyncMock) as mock_ainvoke:
        mock_ainvoke.return_value = AIMessage(
            content=[{"type": "text", "text": "Block 1 "}, {"type": "text", "text": "Block 2"}]
        )
        resp = await adapter.chat(system="System test", user="User test")
        assert resp == "Block 1 Block 2"


async def test_anthropic_adapter_timeout():
    import asyncio
    from unittest.mock import patch
    from langchain_anthropic import ChatAnthropic

    adapter = AnthropicAdapter(api_key="sk-ant-test", timeout=0.01)

    async def slow_ainvoke(*args, **kwargs):
        await asyncio.sleep(0.05)
        return None

    with patch.object(ChatAnthropic, "ainvoke", side_effect=slow_ainvoke):
        with pytest.raises(LLMError, match="timed out"):
            await adapter.chat(system="Sys", user="User", timeout=0.01)


async def test_anthropic_adapter_failure():
    from unittest.mock import AsyncMock, patch
    from langchain_anthropic import ChatAnthropic

    adapter = AnthropicAdapter(api_key="sk-ant-test")
    with patch.object(ChatAnthropic, "ainvoke", new_callable=AsyncMock) as mock_ainvoke:
        mock_ainvoke.side_effect = RuntimeError("API connection reset")
        with pytest.raises(LLMError, match="LLM call failed: API connection reset"):
            await adapter.chat(system="Sys", user="User")


async def test_openai_adapter_chat_mocked():
    from unittest.mock import AsyncMock, patch
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import AIMessage

    adapter = OpenAIAdapter(api_key="sk-openai-test", model="gpt-4o-mini")
    with patch.object(ChatOpenAI, "ainvoke", new_callable=AsyncMock) as mock_ainvoke:
        mock_ainvoke.return_value = AIMessage(content="Simulated OpenAI response")
        resp = await adapter.chat(system="System test", user="User test")
        assert resp == "Simulated OpenAI response"
        mock_ainvoke.assert_awaited_once()


def test_parse_json_response_success():
    # Direct JSON object
    data = parse_json_response('{"status": "ok", "value": 42}')
    assert data == {"status": "ok", "value": 42}

    # Direct JSON array
    arr = parse_json_response('[1, 2, "three"]')
    assert arr == [1, 2, "three"]

    # Fenced markdown code block with json tag
    fenced = parse_json_response('```json\n{"label": "supported"}\n```')
    assert fenced == {"label": "supported"}

    # Fenced markdown code block without json tag
    fenced_raw = parse_json_response('```\n["a", "b"]\n```')
    assert fenced_raw == ["a", "b"]


def test_parse_json_response_failure():
    with pytest.raises(ValueError, match="Could not parse JSON from LLM response"):
        parse_json_response("This is not valid JSON at all", context="verifier")


# ---------------------------------------------------------------------------
# MockProvider (Search) tests
# ---------------------------------------------------------------------------

async def test_mock_search_provider_returns_hits():
    provider = MockProvider()
    hits = await provider.search("Autonomous research agents", max_results=3)

    assert isinstance(hits, list)
    assert len(hits) == 3
    for hit in hits:
        assert isinstance(hit, SearchHit)
        assert hit.url.startswith("http")
        assert len(hit.title) > 0
        assert len(hit.snippet) > 0
        assert isinstance(hit.score, float)


async def test_mock_search_provider_limits_results():
    provider = MockProvider()
    hits_1 = await provider.search("Test query", max_results=1)
    assert len(hits_1) == 1

    hits_2 = await provider.search("Test query", max_results=2)
    assert len(hits_2) == 2


def test_make_search_provider_factory():
    provider = make_search_provider(mock_mode=True)
    assert isinstance(provider, MockProvider)

    with pytest.raises(RuntimeError, match="No search provider configured"):
        make_search_provider(mock_mode=False, tavily_api_key="", serper_api_key="")


def test_real_search_providers_missing_keys():
    with pytest.raises(ValueError, match="TAVILY_API_KEY is required"):
        TavilyProvider(api_key="")

    with pytest.raises(ValueError, match="SERPER_API_KEY is required"):
        SerperProvider(api_key="")


# ---------------------------------------------------------------------------
# Audit Logger tests
# ---------------------------------------------------------------------------

async def test_audit_log_event(temp_db):
    session_id = "test-session-123"
    
    # First insert a parent research_session to satisfy foreign key constraints
    await temp_db.execute(
        "INSERT INTO research_sessions (id, query) VALUES (?, ?)",
        (session_id, "Test query"),
    )
    await temp_db.commit()

    # Log an audit event
    await log_event(
        db=temp_db,
        session_id=session_id,
        node="planner",
        event_type="node_start",
        payload={"subtasks_count": 5},
    )

    async with temp_db.execute(
        "SELECT session_id, node, event_type, payload FROM audit_events WHERE session_id = ?",
        (session_id,),
    ) as cursor:
        row = await cursor.fetchone()
        assert row is not None
        assert row["session_id"] == session_id
        assert row["node"] == "planner"
        assert row["event_type"] == "node_start"
        payload = json.loads(row["payload"])
        assert payload == {"subtasks_count": 5}
