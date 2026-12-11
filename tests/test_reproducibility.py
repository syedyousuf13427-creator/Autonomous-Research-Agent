"""Tests for safe, read-only paper-to-repository reproducibility audits."""
from __future__ import annotations

import base64
import json

import httpx
import pytest

from backend.reproducibility import (
    RepositoryAuditError,
    build_comparison,
    extract_experimental_signals,
    fetch_repository_snapshot,
    parse_github_repository_url,
    select_repository_files,
)


def test_github_repository_url_accepts_only_repo_roots():
    assert parse_github_repository_url("https://github.com/Org/Research.git") == (
        "Org",
        "Research",
        "https://github.com/Org/Research",
    )
    for value in (
        "http://github.com/org/repo",
        "https://github.com.evil.example/org/repo",
        "https://example.com/org/repo",
        "https://github.com/org/repo/tree/main",
        "https://github.com/org/repo?redirect=https://evil.example",
        "https://user:pass@github.com/org/repo",
    ):
        with pytest.raises(RepositoryAuditError):
            parse_github_repository_url(value)


def test_extract_experimental_signals_finds_common_ml_settings():
    text = (
        "We trained a ResNet-18 model on the GTSRB benchmark for 100 epochs.\n"
        "The batch_size was 32 and learning_rate was 0.001 with AdamW.\n"
        "The random seed was 42 and accuracy reached 94.5%."
    )
    signals = extract_experimental_signals(text)

    assert signals["model"][0].value == "ResNet-18"
    assert signals["dataset"][0].value == "GTSRB"
    assert signals["epochs"][0].value == "100"
    assert signals["batch_size"][0].value == "32"
    assert signals["learning_rate"][0].value == "0.001"
    assert signals["optimizer"][0].value == "AdamW"
    assert signals["seed"][0].value == "42"
    assert signals["metric"][0].value == "accuracy: 94.5%"


def test_comparison_marks_matches_conflicts_and_missing_values():
    paper = (
        "The experiment used ResNet-18 on GTSRB for 100 epochs, "
        "batch_size 32, learning_rate 0.001 and AdamW. Accuracy: 94.5%."
    )
    repository = [
        {
            "path": "train.py",
            "content": (
                "model = ResNet18()\n"
                "dataset = GTSRB()\n"
                "epochs = 20\n"
                "learning_rate = 1e-3\n"
                "optimizer = AdamW()\n"
                "accuracy = 94.5%\n"
            ),
        }
    ]

    findings = {item["field"]: item for item in build_comparison(paper, repository)}
    assert findings["model"]["status"] == "matched"
    assert findings["dataset"]["status"] == "matched"
    assert findings["epochs"]["status"] == "conflict"
    assert findings["batch_size"]["status"] == "missing_in_repo"
    assert findings["learning_rate"]["status"] == "matched"
    assert findings["optimizer"]["status"] == "matched"
    assert findings["metric"]["status"] == "matched"
    assert "train.py:1" in findings["model"]["repository_values"][0]["excerpt"]


def test_multiple_repository_values_are_flagged_for_review():
    paper = "Training used 100 epochs."
    files = [
        {"path": "config_a.py", "content": "epochs = 100"},
        {"path": "config_b.py", "content": "epochs = 50"},
    ]
    result = build_comparison(paper, files)
    assert result[0]["status"] == "needs_review"


def test_repository_file_selection_is_bounded_and_skips_data_files():
    entries = [
        {"type": "blob", "path": "README.md", "sha": "1", "size": 100},
        {"type": "blob", "path": "train.py", "sha": "2", "size": 200},
        {"type": "blob", "path": "data/train.txt", "sha": "3", "size": 50},
        {"type": "blob", "path": "image.png", "sha": "4", "size": 50},
        {"type": "tree", "path": "src", "sha": "5"},
    ]
    selected = select_repository_files(entries)
    assert {item["path"] for item in selected} == {"README.md", "train.py"}


@pytest.mark.asyncio
async def test_fetch_snapshot_reads_only_github_api_blobs():
    readme = "# Reproducibility demo\n"
    training = "epochs = 100\nbatch_size = 32\n"
    blobs = {
        "readme-sha": readme,
        "train-sha": training,
    }

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/repos/example/research":
            return httpx.Response(200, json={
                "full_name": "example/research",
                "description": "Reproducibility fixture",
                "default_branch": "main",
                "html_url": "https://github.com/example/research",
            })
        if path == "/repos/example/research/git/trees/main":
            return httpx.Response(200, json={"truncated": False, "tree": [
                {"type": "blob", "path": "README.md", "sha": "readme-sha", "size": len(readme)},
                {"type": "blob", "path": "train.py", "sha": "train-sha", "size": len(training)},
                {"type": "blob", "path": "data/raw.txt", "sha": "data-sha", "size": 30},
            ]})
        if path.startswith("/repos/example/research/git/blobs/"):
            sha = path.rsplit("/", 1)[-1]
            value = blobs[sha]
            return httpx.Response(200, json={
                "content": base64.b64encode(value.encode()).decode(),
                "encoding": "base64",
            })
        return httpx.Response(404, json={"message": "Not Found"})

    snapshot = await fetch_repository_snapshot(
        "https://github.com/example/research",
        transport=httpx.MockTransport(handler),
    )
    assert snapshot["name"] == "example/research"
    assert snapshot["default_branch"] == "main"
    assert [item["path"] for item in snapshot["files"]] == ["README.md", "train.py"]
    assert snapshot["files"][1]["content"] == training


@pytest.mark.asyncio
async def test_fetch_snapshot_maps_missing_repository_to_safe_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"message": "Not Found"})

    with pytest.raises(RepositoryAuditError, match="could not find"):
        await fetch_repository_snapshot(
            "https://github.com/example/missing",
            transport=httpx.MockTransport(handler),
        )


@pytest.mark.asyncio
async def test_reproducibility_endpoint_returns_paper_and_audit(monkeypatch, async_client: httpx.AsyncClient):
    from backend import pdf_processor, reproducibility

    async def fake_get_pdf_document(document_id: str):
        return {
            "id": document_id,
            "filename": "experiment.pdf",
            "title": "A Reproducibility Paper",
            "full_text": "Paper text with enough content to audit the model and training settings.",
        }

    async def fake_run_audit(paper_text: str, repository_url: str):
        assert "Paper text" in paper_text
        assert repository_url == "https://github.com/example/research"
        return {
            "audit_id": "audit-test",
            "repository": {"name": "example/research"},
            "summary": {"matched": 1, "conflict": 0, "missing_in_repo": 0, "needs_review": 0},
            "findings": [],
        }

    monkeypatch.setattr(pdf_processor, "get_pdf_document", fake_get_pdf_document)
    monkeypatch.setattr(reproducibility, "run_reproducibility_audit", fake_run_audit)

    response = await async_client.post(
        "/reproducibility/audit",
        json={
            "document_id": "paper-test-id",
            "repository_url": "https://github.com/example/research",
        },
    )

    assert response.status_code == 200
    assert response.json()["audit_id"] == "audit-test"
    assert response.json()["paper"]["title"] == "A Reproducibility Paper"


@pytest.mark.asyncio
async def test_reproducibility_endpoint_returns_404_for_unknown_pdf(monkeypatch, async_client: httpx.AsyncClient):
    from backend import pdf_processor

    async def fake_get_pdf_document(document_id: str):
        return None

    monkeypatch.setattr(pdf_processor, "get_pdf_document", fake_get_pdf_document)
    response = await async_client.post(
        "/reproducibility/audit",
        json={
            "document_id": "missing-paper",
            "repository_url": "https://github.com/example/research",
        },
    )
    assert response.status_code == 404
