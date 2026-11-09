"""
tests/test_live_llm.py
Optional live connection tests for LLM providers.

These tests ONLY run when a valid API key is set in the environment:
    ANTHROPIC_API_KEY=sk-ant-... pytest tests/test_live_llm.py
    OPENAI_API_KEY=sk-... pytest tests/test_live_llm.py

Otherwise, these tests are automatically skipped without failure.
"""
from __future__ import annotations

import os
import pytest

from agent.llm_adapter import AnthropicAdapter, OpenAIAdapter


@pytest.mark.skipif(
    not os.environ.get("ANTHROPIC_API_KEY"),
    reason="Live test requires ANTHROPIC_API_KEY environment variable",
)
async def test_live_anthropic_single_call():
    """Verify live connectivity and text response from Anthropic Claude API."""
    api_key = os.environ["ANTHROPIC_API_KEY"]
    model = os.environ.get("LLM_MODEL", "claude-3-haiku-20240307")
    
    adapter = AnthropicAdapter(api_key=api_key, model=model, timeout=20.0)
    response = await adapter.chat(
        system="You are a test probe responding to health checks.",
        user="Respond with the single word: PONG",
    )
    assert isinstance(response, str)
    assert len(response.strip()) > 0
    assert "PONG" in response.upper()


@pytest.mark.skipif(
    not os.environ.get("OPENAI_API_KEY"),
    reason="Live test requires OPENAI_API_KEY environment variable",
)
async def test_live_openai_single_call():
    """Verify live connectivity and text response from OpenAI API."""
    api_key = os.environ["OPENAI_API_KEY"]
    model = os.environ.get("LLM_MODEL", "gpt-4o-mini")
    
    adapter = OpenAIAdapter(api_key=api_key, model=model, timeout=20.0)
    response = await adapter.chat(
        system="You are a test probe responding to health checks.",
        user="Respond with the single word: PONG",
    )
    assert isinstance(response, str)
    assert len(response.strip()) > 0
    assert "PONG" in response.upper()
