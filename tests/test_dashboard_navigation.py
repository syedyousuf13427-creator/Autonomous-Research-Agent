"""
tests/test_dashboard_navigation.py
Unit tests verifying dashboard navigation, link formatting, citation targets,
URL validation, placeholder rejection, and safe source rendering.
"""
from __future__ import annotations

import re
import pytest
from frontend.components import _format_academic_report, _safe_external_url
from backend.url_validator import (
    is_placeholder_url,
    validate_source_url,
    sanitize_external_url,
    PLACEHOLDER_DOMAINS,
)
from agent.nodes.reporter import _build_fallback_report
from agent.state import LABEL_SUPPORTED, ResearchState


# ---------------------------------------------------------------------------
# 1. URL Validator & Placeholder Rejection Tests
# ---------------------------------------------------------------------------
def test_placeholder_domain_rejection():
    """Verify that RFC documentation and placeholder domains are correctly identified."""
    placeholders = [
        "https://example.com",
        "http://example.com/path",
        "https://subdomain.example.com",
        "http://example.org/test",
        "https://example.net/doc",
        "http://example.edu/paper",
        "https://test.com/survey",
        "http://localhost:8080/page",
        "http://127.0.0.1:8000",
        "",
        None,
        "#",
    ]
    for p in placeholders:
        assert is_placeholder_url(p) is True, f"Expected {p} to be detected as placeholder"


def test_genuine_domains_accepted():
    """Verify that real academic, preprint, and web domains are not marked as placeholders."""
    genuine_urls = [
        "https://arxiv.org/abs/2401.00001",
        "https://proceedings.neurips.cc/paper/2023/hash/abc",
        "https://doi.org/10.1145/3580305.3599441",
        "https://en.wikipedia.org/wiki/Artificial_intelligence",
        "https://nature.com/articles/nature12345",
        "https://github.com/langchain-ai/langgraph",
    ]
    for url in genuine_urls:
        assert is_placeholder_url(url) is False, f"Expected {url} to be genuine"


def test_validate_source_url_protocols_and_hostnames():
    """Verify URL validation checks for HTTP/HTTPS scheme and valid hostnames."""
    # Valid URLs
    is_valid, norm = validate_source_url("https://arxiv.org/abs/123")
    assert is_valid is True
    assert norm == "https://arxiv.org/abs/123"

    # Auto-prefixes https if scheme omitted
    is_valid, norm = validate_source_url("proceedings.neurips.cc/paper/1")
    assert is_valid is True
    assert norm == "https://proceedings.neurips.cc/paper/1"

    # Rejection of invalid schemes
    assert validate_source_url("ftp://files.org/data")[0] is False
    assert validate_source_url("file:///etc/passwd")[0] is False
    assert validate_source_url("javascript:alert(1)")[0] is False

    # Rejection of placeholders when allow_placeholder=False
    assert validate_source_url("https://example.com/test", allow_placeholder=False)[0] is False
    assert validate_source_url("https://example.org/test", allow_placeholder=False)[0] is False

    # Malformed hostnames
    assert validate_source_url("https://not-a-domain")[0] is False
    assert validate_source_url("https://...")[0] is False
    assert validate_source_url("")[0] is False
    assert validate_source_url(None)[0] is False


def test_sanitize_external_url():
    """Verify URL sanitization returns safe URL or '#'."""
    assert sanitize_external_url("https://arxiv.org/abs/123") == "https://arxiv.org/abs/123"
    assert sanitize_external_url("javascript:void(0)") == "#"
    assert sanitize_external_url("") == "#"
    assert sanitize_external_url(None) == "#"


def test_safe_external_url_rejects_placeholders():
    """Verify _safe_external_url normalizes genuine URLs and returns '#' for placeholders."""
    assert _safe_external_url("") == "#"
    assert _safe_external_url(None) == "#"
    assert _safe_external_url("#") == "#"
    # Placeholder domains must never open in browser
    assert _safe_external_url("https://example.com/paper") == "#"
    assert _safe_external_url("example.com/paper") == "#"
    assert _safe_external_url("https://example.org") == "#"
    # Genuine domains are preserved
    assert _safe_external_url("https://arxiv.org/abs/2401.00001") == "https://arxiv.org/abs/2401.00001"
    assert _safe_external_url("proceedings.neurips.cc/paper") == "https://proceedings.neurips.cc/paper"


# ---------------------------------------------------------------------------
# 2. Report Formatting & Anchor Navigation Tests
# ---------------------------------------------------------------------------
def test_format_academic_report_anchor_targets():
    """Verify section anchors are injected for Table of Contents jump links."""
    report_md = """# Research Report: Test Topic

## Executive Summary
This is the executive summary.

## Key Findings
Finding 1 on test topic.

## Research Gaps
Gap 1 identified.

## References
| # | Title | URL |
|---|-------|-----|
| 1 | Paper A | https://arxiv.org/abs/2401.00001 |
"""
    evidence = [
        {"id": "ev-1", "source_url": "https://arxiv.org/abs/2401.00001", "source_title": "Paper A", "verified": True}
    ]

    formatted = _format_academic_report(report_md, evidence)

    assert '<div id="executive-summary"></div>' in formatted
    assert '<div id="key-findings"></div>' in formatted
    assert '<div id="research-gaps"></div>' in formatted
    assert '<div id="references"></div>' in formatted


def test_format_academic_report_inline_citations():
    """Verify inline citations [1], [2] are rendered with target=_self and anchor targets."""
    report_md = "Key finding supported by literature [1] and another study [2]."
    evidence = []

    formatted = _format_academic_report(report_md, evidence)

    assert 'href="#reference-1"' in formatted
    assert 'target="_self"' in formatted
    assert 'class="citation-pill"' in formatted
    assert 'href="#reference-2"' in formatted


def test_format_academic_report_genuine_links_open_target_blank():
    """Verify genuine external links open in a new tab with rel='noopener noreferrer'."""
    report_md = """
Refer to [NeurIPS Paper](https://proceedings.neurips.cc/paper/123).
Also table below:
| 1 | ArXiv Survey | https://arxiv.org/abs/2401.00001 |
"""
    evidence = []
    formatted = _format_academic_report(report_md, evidence)

    # Markdown links have target="_blank" and rel="noopener noreferrer"
    assert 'href="https://proceedings.neurips.cc/paper/123"' in formatted
    assert 'target="_blank"' in formatted
    assert 'rel="noopener noreferrer"' in formatted

    # Bare URLs in tables have target="_blank"
    assert 'href="https://arxiv.org/abs/2401.00001"' in formatted


def test_format_academic_report_labels_placeholder_links_as_demo():
    """Verify any placeholder domain in report markdown is safely converted to a demo badge rather than an active link to example.com."""
    report_md = """
Refer to legacy source [Legacy Example Survey](https://example.com/survey-2024).
Also bare URL: https://example.com/old-paper
"""
    evidence = []
    formatted = _format_academic_report(report_md, evidence)

    # Must NOT contain a clickable link to example.com
    assert 'href="https://example.com/survey-2024"' not in formatted
    assert 'href="https://example.com/old-paper"' not in formatted

    # Must clearly label as demo data
    assert "Demo Source" in formatted
    assert "Demo Data" in formatted


# ---------------------------------------------------------------------------
# 3. Citation Preservation & Fallback Report Generation Tests
# ---------------------------------------------------------------------------
def test_build_fallback_report_citation_numbering():
    """Verify that fallback report preserves 1:1 citation numbering and handles missing/demo URLs."""
    state: ResearchState = {
        "session_id": "test-session-123",
        "query": "Quantum Computing",
        "evidence": [
            {
                "id": "chunk-1",
                "claim": "Quantum supremacy demonstrated.",
                "source_title": "Nature Physics",
                "source_url": "https://nature.com/articles/qp123",
                "verification_label": LABEL_SUPPORTED,
            },
            {
                "id": "chunk-2",
                "claim": "Error correction remains an engineering bottleneck.",
                "source_title": "Internal Working Paper",
                "source_url": "",  # Missing URL
                "verification_label": LABEL_SUPPORTED,
            },
            {
                "id": "chunk-3",
                "claim": "Simulated hardware benchmark.",
                "source_title": "Synthetic Benchmark",
                "source_url": "https://example.com/benchmark",  # Placeholder URL
                "verification_label": "unverified",
            },
        ],
        "gaps": ["Fault tolerance threshold"],
    }

    report = _build_fallback_report(state)

    # Citation numbering preserved in findings
    assert "[1]" in report
    assert "[2]" in report
    assert "[3]" in report

    # References table contains all 3 entries mapped 1:1
    assert "| 1 | Nature Physics | https://nature.com/articles/qp123 |" in report
    assert "| 2 | Internal Working Paper | [No canonical URL provided] |" in report
    assert "[Demo Source]" in report
    assert "[Demo Data — https://example.com/benchmark]" in report
