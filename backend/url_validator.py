"""
backend/url_validator.py
URL validation and sanitization utilities for the Autonomous Research Agent.
Ensures source URLs use HTTP/HTTPS, have valid hostnames, and rejects placeholder
documentation domains (e.g. example.com, example.org) in genuine research evidence.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

# RFC 2606 and RFC 6761 reserved placeholder/documentation domains
PLACEHOLDER_DOMAINS: set[str] = {
    "example.com",
    "example.org",
    "example.net",
    "example.edu",
    "placeholder.com",
    "test.com",
    "invalid",
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
}


def is_placeholder_url(url: str | None) -> bool:
    """
    Check if a URL uses a known placeholder or documentation domain
    (e.g., example.com, example.org, test.com).
    """
    if not url:
        return True
    clean = url.strip()
    if not clean or clean == "#":
        return True

    try:
        parsed = urlparse(clean if "://" in clean else f"https://{clean}")
        netloc = (parsed.netloc or "").lower().split(":")[0]
        if not netloc:
            return True
        for placeholder in PLACEHOLDER_DOMAINS:
            if netloc == placeholder or netloc.endswith(f".{placeholder}"):
                return True
        return False
    except Exception:
        return True


def validate_source_url(url: str | None, allow_placeholder: bool = False) -> tuple[bool, str]:
    """
    Validate that a source URL uses HTTP or HTTPS and has a valid hostname.
    Returns (is_valid, normalized_url).

    If allow_placeholder is False (default), returns False for documentation domains
    like example.com or example.org.
    """
    if not url:
        return False, ""

    clean = url.strip()
    if not clean or clean == "#":
        return False, ""

    try:
        # Prepend https:// if scheme is missing
        candidate = clean if "://" in clean else f"https://{clean}"
        parsed = urlparse(candidate)

        # Must be http or https
        if parsed.scheme.lower() not in ("http", "https"):
            return False, ""

        # Validate hostname
        netloc = (parsed.netloc or "").lower().split(":")[0]
        if not netloc or "." not in netloc:
            return False, ""

        # Hostname should have valid characters and at least a 2-char TLD
        tld = netloc.split(".")[-1]
        if len(tld) < 2 or not tld.isalpha():
            return False, ""

        # Disallow loopback / local IPs
        if netloc in ("localhost", "127.0.0.1", "0.0.0.0"):
            return False, ""

        # Check placeholder domains
        if not allow_placeholder and is_placeholder_url(candidate):
            return False, ""

        normalized = parsed.geturl()
        return True, normalized
    except Exception:
        return False, ""


def sanitize_external_url(url: str | None) -> str:
    """
    Ensure an external URL has a safe http/https protocol.
    Returns '#' if invalid or empty.
    """
    is_valid, normalized = validate_source_url(url, allow_placeholder=True)
    if is_valid:
        return normalized
    return "#"
