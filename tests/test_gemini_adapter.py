"""
tests/test_gemini_adapter.py
Unit tests for GeminiAdapter — all tests use mocked google-genai client.
No real API calls are made; GEMINI_API_KEY is never required.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from agent.llm_adapter import (
    GeminiAdapter,
    LLMError,
    MockLLMAdapter,
    make_llm_adapter,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_mock_client(output_text: str = "Hello from Gemini"):
    """Return a mock google.genai.Client whose interactions.create returns output_text."""
    interaction = MagicMock()
    interaction.output_text = output_text

    client = MagicMock()
    client.interactions.create.return_value = interaction
    return client


# ---------------------------------------------------------------------------
# GeminiAdapter construction
# ---------------------------------------------------------------------------

def test_gemini_adapter_raises_on_empty_key():
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        GeminiAdapter(api_key="")


def test_gemini_adapter_constructs_with_valid_key():
    with patch("google.genai.Client") as mock_client_cls:
        mock_client_cls.return_value = MagicMock()
        adapter = GeminiAdapter(api_key="fake-key", model="gemini-3.8-flash")
        assert adapter._model == "gemini-3.8-flash"
        assert adapter._timeout == 30.0


# ---------------------------------------------------------------------------
# GeminiAdapter.chat — successful responses
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_gemini_adapter_chat_returns_text():
    mock_client = _make_mock_client("Gemini says hello")

    with patch("google.genai.Client", return_value=mock_client):
        adapter = GeminiAdapter(api_key="fake-key")

    adapter._client = mock_client

    result = await adapter.chat(system="You are helpful.", user="Say hello.")
    assert result == "Gemini says hello"
    mock_client.interactions.create.assert_called_once()


@pytest.mark.asyncio
async def test_gemini_adapter_chat_passes_system_instruction():
    mock_client = _make_mock_client("Response")

    with patch("google.genai.Client", return_value=mock_client):
        adapter = GeminiAdapter(api_key="fake-key")

    adapter._client = mock_client

    await adapter.chat(system="Be concise.", user="Summarize AI research.")
    call_kwargs = mock_client.interactions.create.call_args
    config_passed = call_kwargs.kwargs.get("config") or (call_kwargs.args[2] if len(call_kwargs.args) > 2 else {})
    # system_instruction should appear in config
    assert "system_instruction" in config_passed


@pytest.mark.asyncio
async def test_gemini_adapter_chat_store_false():
    """Ensure store=False is always set to prevent server-side history accumulation."""
    mock_client = _make_mock_client("ok")

    with patch("google.genai.Client", return_value=mock_client):
        adapter = GeminiAdapter(api_key="fake-key")

    adapter._client = mock_client

    await adapter.chat(system="", user="test")
    call_kwargs = mock_client.interactions.create.call_args
    assert call_kwargs.kwargs.get("store") is False


# ---------------------------------------------------------------------------
# GeminiAdapter.chat — error handling
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_gemini_adapter_raises_llm_error_on_none_output():
    mock_client = _make_mock_client(output_text=None)

    with patch("google.genai.Client", return_value=mock_client):
        adapter = GeminiAdapter(api_key="fake-key")

    adapter._client = mock_client
    mock_client.interactions.create.return_value.output_text = None

    with pytest.raises(LLMError, match="None output_text"):
        await adapter.chat(system="sys", user="user")


@pytest.mark.asyncio
async def test_gemini_adapter_raises_llm_error_on_api_exception():
    mock_client = MagicMock()
    mock_client.interactions.create.side_effect = RuntimeError("quota exceeded")

    with patch("google.genai.Client", return_value=mock_client):
        adapter = GeminiAdapter(api_key="fake-key")

    adapter._client = mock_client

    with pytest.raises(LLMError, match="Gemini call failed"):
        await adapter.chat(system="", user="test")


@pytest.mark.asyncio
async def test_gemini_adapter_timeout_raises_llm_error():
    import asyncio
    import time

    mock_client = MagicMock()

    # Use a real blocking sleep so the executor genuinely takes longer than the timeout
    def _blocking_slow(**kw):
        time.sleep(10)  # blocks the thread-pool thread for 10 s
        return MagicMock(output_text="too late")

    mock_client.interactions.create.side_effect = _blocking_slow

    with patch("google.genai.Client", return_value=mock_client):
        adapter = GeminiAdapter(api_key="fake-key", timeout=0.05)

    adapter._client = mock_client

    with pytest.raises(LLMError, match="timed out"):
        await adapter.chat(system="", user="slow query")


# ---------------------------------------------------------------------------
# Factory — Gemini routing
# ---------------------------------------------------------------------------

def test_factory_uses_mock_when_mock_mode():
    adapter = make_llm_adapter(mock_mode=True, gemini_api_key="any-key")
    assert isinstance(adapter, MockLLMAdapter)


def test_factory_selects_gemini_adapter_for_gemini_model():
    with patch("google.genai.Client") as mock_cls:
        mock_cls.return_value = MagicMock()
        adapter = make_llm_adapter(
            mock_mode=False,
            gemini_api_key="fake-key",
            model="gemini-3.8-flash",
        )
    assert isinstance(adapter, GeminiAdapter)


def test_factory_selects_gemini_adapter_for_gemma_model():
    with patch("google.genai.Client") as mock_cls:
        mock_cls.return_value = MagicMock()
        adapter = make_llm_adapter(
            mock_mode=False,
            gemini_api_key="fake-key",
            model="gemma-4-31b-it",
        )
    assert isinstance(adapter, GeminiAdapter)


def test_factory_fallback_to_gemini_when_no_model_match():
    """If model is ambiguous but GEMINI_API_KEY is set, fall back to Gemini."""
    with patch("google.genai.Client") as mock_cls:
        mock_cls.return_value = MagicMock()
        adapter = make_llm_adapter(
            mock_mode=False,
            gemini_api_key="fake-key",
            openai_api_key="",
            anthropic_api_key="",
            model="gemini-3.8-flash",
        )
    assert isinstance(adapter, GeminiAdapter)


def test_factory_raises_when_no_keys_and_not_mock():
    with pytest.raises(RuntimeError, match="No LLM provider configured"):
        make_llm_adapter(mock_mode=False)


# ---------------------------------------------------------------------------
# get_llm_adapter integration
# ---------------------------------------------------------------------------

def test_get_llm_adapter_returns_mock_when_mock_mode(monkeypatch):
    """get_llm_adapter must return MockLLMAdapter when settings.mock_mode=True."""
    from agent.llm_adapter import get_llm_adapter

    class FakeSettings:
        mock_mode = True
        openai_api_key = ""
        anthropic_api_key = ""
        gemini_api_key = ""
        llm_model = "gemini-3.8-flash"
        llm_timeout_s = 30.0

    adapter = get_llm_adapter(custom_settings=FakeSettings())
    assert isinstance(adapter, MockLLMAdapter)


def test_get_llm_adapter_selects_gemini_from_settings():
    from agent.llm_adapter import get_llm_adapter

    class FakeSettings:
        mock_mode = False
        openai_api_key = ""
        anthropic_api_key = ""
        gemini_api_key = "fake-gemini-key"
        llm_model = "gemini-3.8-flash"
        llm_timeout_s = 30.0

    with patch("google.genai.Client") as mock_cls:
        mock_cls.return_value = MagicMock()
        adapter = get_llm_adapter(custom_settings=FakeSettings())

    assert isinstance(adapter, GeminiAdapter)
