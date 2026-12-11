"""Read-only, evidence-linked comparison of paper methodology and GitHub source.

This module never imports, installs, or executes code from the audited repository.
It inspects a small allowlisted set of text files using GitHub's HTTPS API.
"""
from __future__ import annotations

import asyncio
import base64
import re
import uuid
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote, urlparse

import httpx

from backend.config import settings


GITHUB_API = "https://api.github.com"
MAX_FILES = 12
MAX_FILE_BYTES = 180_000
MAX_TOTAL_BYTES = 900_000
MAX_PAPER_CHARS = 2_000_000

MODEL_RE = re.compile(
    r"\b(ResNet\s*[-]?\s*\d{1,3}|VGG\s*[-]?\s*\d{1,3}|YOLO\s*v?\d+(?:\.\d+)?|"
    r"EfficientNet(?:\s*[-]?\s*[A-Z0-9]+)?|MobileNet(?:\s*v?\d+)?|DenseNet\s*[-]?\s*\d+|"
    r"Vision Transformer|ViT(?:\s*[-]?\s*[A-Z0-9]+)?|BERT(?:\s*[-]?\s*[A-Z0-9]+)?|"
    r"GPT\s*[-]?\s*\d+(?:\.\d+)?|Transformer|U-Net|UNet|XGBoost|Random Forest|"
    r"Support Vector Machine|SVM|LSTM|GRU)\b",
    re.IGNORECASE,
)
DATASET_RE = re.compile(
    r"\b(GTSRB|German Traffic Sign Recognition Benchmark|INRIA(?:\s*Person)?|"
    r"ImageNet(?:\s*[-]?\s*1K)?|CIFAR\s*[-]?\s*(?:10|100)|MNIST|Fashion[- ]MNIST|"
    r"COCO(?:\s*20\d{2})?|MS\s*COCO|KITTI|Cityscapes|Pascal\s*VOC|VOC\s*20\d{2}|"
    r"SQuAD(?:\s*v[12](?:\.\d+)?)?|GLUE|SuperGLUE|Kinetics[- ]?\d{2,3})\b",
    re.IGNORECASE,
)
SIGNAL_PATTERNS: dict[str, tuple[str, re.Pattern[str]]] = {
    "epochs": ("Training epochs", re.compile(
        r"(?:epochs?|training\s+epochs?)\s*(?:=|:|of)?\s*(\d{1,4})\b|"
        r"\b(\d{1,4})\s+epochs?\b", re.IGNORECASE)),
    "batch_size": ("Batch size", re.compile(
        r"\bbatch[\s_-]*size\s*(?:=|:|of|was|is)?\s*(\d{1,5})\b", re.IGNORECASE)),
    "learning_rate": ("Learning rate", re.compile(
        r"\b(?:learning[\s_-]*rate|lr)\s*(?:=|:|of|was|is)?\s*"
        r"(1e[-+]?\d+|0?\.\d+|\d+(?:\.\d+)?(?:e[-+]?\d+)?)\b", re.IGNORECASE)),
    "optimizer": ("Optimizer", re.compile(
        r"\b(AdamW|Adam|SGD|RMSprop|Adagrad|Adadelta|NAdam|LAMB)\b", re.IGNORECASE)),
    "seed": ("Random seed", re.compile(
        r"\b(?:random[\s_-]*seed|manual_seed|random_state|seed)\s*(?:=|:|of|was|is)?\s*(\d{1,9})\b",
        re.IGNORECASE)),
    "metric": ("Reported metric", re.compile(
        r"\b(accuracy|top[- ]?1|top[- ]?5|F1(?:[- ]score)?|precision|recall|"
        r"mAP(?:@[\d.]+)?|BLEU|ROUGE(?:[- ]L)?|AUC|IoU)\s*(?:=|:|of|reached|was|at)?\s*"
        r"(\d+(?:\.\d+)?\s*%?)", re.IGNORECASE)),
}


class RepositoryAuditError(ValueError):
    """A safe, user-displayable error while reading a public GitHub repository."""


@dataclass(frozen=True)
class Signal:
    value: str
    excerpt: str
    line: int


def parse_github_repository_url(repository_url: str) -> tuple[str, str, str]:
    """Accept only a plain github.com/owner/repo URL; reject arbitrary hosts/paths."""
    try:
        parsed = urlparse(repository_url.strip())
        port = parsed.port
    except Exception as exc:
        raise RepositoryAuditError("Enter a valid GitHub repository URL.") from exc

    if (
        parsed.scheme != "https"
        or parsed.hostname != "github.com"
        or port not in (None, 443)
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise RepositoryAuditError(
            "Only public repository URLs in the form https://github.com/owner/repository are supported."
        )

    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) != 2:
        raise RepositoryAuditError(
            "Paste the repository's main GitHub URL, not a file, branch, or pull-request URL."
        )

    owner, repo = parts
    if repo.endswith(".git"):
        repo = repo[:-4]
    valid_part = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")
    if not valid_part.fullmatch(owner) or not valid_part.fullmatch(repo) or repo in {".", ".."}:
        raise RepositoryAuditError("The GitHub repository URL contains an invalid owner or repository name.")

    return owner, repo, f"https://github.com/{owner}/{repo}"


def _file_priority(path: str) -> int:
    lower = path.lower()
    name = lower.rsplit("/", 1)[-1]
    if name in {"readme.md", "readme.rst", "readme.txt"}:
        return 100
    if name in {"requirements.txt", "pyproject.toml", "environment.yml", "environment.yaml", "setup.py", "setup.cfg"}:
        return 85
    if re.match(r"(train|training|experiment|run|main)[^/]*\.py$", name):
        return 80
    if re.match(r"(config|hyperparameters|hparams|arguments|args|model)[^/]*\.(py|ya?ml|json|toml)$", name):
        return 75
    if name.endswith((".yaml", ".yml", ".toml")):
        return 55
    if name.endswith(".py"):
        return 35
    if name.endswith(".json") and any(token in name for token in ("config", "param", "experiment")):
        return 50
    return 0


def select_repository_files(tree_entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Select a bounded set of likely methodology/configuration files from a Git tree."""
    candidates: list[tuple[int, str, dict[str, Any]]] = []
    for entry in tree_entries:
        if entry.get("type") != "blob":
            continue
        path = str(entry.get("path", ""))
        lower = path.lower()
        if any(part in lower.split("/") for part in (".git", "node_modules", "vendor", "data", "datasets", "images", "assets", "dist", "build")):
            continue
        size = entry.get("size")
        if not isinstance(size, int) or size < 1 or size > MAX_FILE_BYTES:
            continue
        priority = _file_priority(path)
        if priority:
            candidates.append((priority, path, entry))

    candidates.sort(key=lambda item: (-item[0], item[1].lower()))
    selected: list[dict[str, Any]] = []
    total = 0
    for _, _, entry in candidates:
        size = int(entry["size"])
        if len(selected) >= MAX_FILES or total + size > MAX_TOTAL_BYTES:
            continue
        selected.append(entry)
        total += size
    return selected


async def _github_json(client: httpx.AsyncClient, path: str) -> dict[str, Any]:
    response = await client.get(f"{GITHUB_API}{path}")
    if response.status_code == 404:
        raise RepositoryAuditError("GitHub could not find this public repository or its default branch.")
    if response.status_code in (403, 429):
        raise RepositoryAuditError(
            "GitHub rate-limited this audit. Try again later or configure a GitHub token on the backend."
        )
    if response.status_code >= 400:
        raise RepositoryAuditError(f"GitHub returned HTTP {response.status_code} while reading the repository.")
    try:
        payload = response.json()
    except ValueError as exc:
        raise RepositoryAuditError("GitHub returned an unreadable response.") from exc
    if not isinstance(payload, dict):
        raise RepositoryAuditError("GitHub returned an unexpected repository response.")
    return payload


async def fetch_repository_snapshot(
    repository_url: str,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Any]:
    """Fetch repository metadata and a bounded set of text blobs without executing them."""
    owner, repo, canonical_url = parse_github_repository_url(repository_url)
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "AutonomousResearchAgent-ReproducibilityTwin",
    }
    token = settings.github_token.strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    timeout = httpx.Timeout(18.0, connect=7.0)
    async with httpx.AsyncClient(
        headers=headers, timeout=timeout, follow_redirects=False, transport=transport
    ) as client:
        metadata = await _github_json(client, f"/repos/{quote(owner)}/{quote(repo)}")
        if metadata.get("private") is True:
            raise RepositoryAuditError("This audit currently supports public GitHub repositories only.")
        branch = str(metadata.get("default_branch") or "main")
        tree = await _github_json(
            client,
            f"/repos/{quote(owner)}/{quote(repo)}/git/trees/{quote(branch, safe='')}?recursive=1",
        )
        entries = tree.get("tree", [])
        if not isinstance(entries, list):
            raise RepositoryAuditError("GitHub did not return a repository file tree.")

        selected = select_repository_files(entries)
        semaphore = asyncio.Semaphore(4)

        async def read_blob(entry: dict[str, Any]) -> dict[str, Any] | None:
            sha = entry.get("sha")
            if not isinstance(sha, str):
                return None
            async with semaphore:
                try:
                    blob = await _github_json(
                        client, f"/repos/{quote(owner)}/{quote(repo)}/git/blobs/{quote(sha)}"
                    )
                    encoded = blob.get("content", "")
                    if not isinstance(encoded, str):
                        return None
                    decoded = base64.b64decode(encoded)
                    if len(decoded) > MAX_FILE_BYTES:
                        return None
                    content = decoded.decode("utf-8")
                    if "\x00" in content:
                        return None
                    return {"path": str(entry["path"]), "content": content}
                except (RepositoryAuditError, ValueError, UnicodeDecodeError, httpx.HTTPError):
                    return None

        files = await asyncio.gather(*(read_blob(entry) for entry in selected))

    readable_files = [item for item in files if item is not None]
    if not readable_files:
        raise RepositoryAuditError(
            "No readable README, training, configuration, or dependency files were found in this repository."
        )

    return {
        "name": str(metadata.get("full_name") or f"{owner}/{repo}"),
        "description": str(metadata.get("description") or ""),
        "default_branch": branch,
        "url": canonical_url,
        "html_url": str(metadata.get("html_url") or canonical_url),
        "files": readable_files,
        "tree_truncated": bool(tree.get("truncated", False)),
    }


def _collect_matches(
    text: str,
    field: str,
    pattern: re.Pattern[str],
    *,
    repo_path: str | None = None,
) -> list[Signal]:
    results: list[Signal] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        for match in pattern.finditer(line):
            groups = [group for group in match.groups() if group is not None]
            if not groups:
                continue
            if field == "epochs":
                value = groups[0] if groups[0].isdigit() else groups[-1]
            elif field == "metric":
                value = f"{groups[0]}: {groups[1]}"
            else:
                value = groups[0]
            excerpt = re.sub(r"\s+", " ", line).strip()
            if repo_path:
                excerpt = f"{repo_path}:{line_number} — {excerpt}"
            results.append(Signal(value=value[:100], excerpt=excerpt[:360], line=line_number))
    return results


def extract_experimental_signals(text: str, *, repo_path: str | None = None) -> dict[str, list[Signal]]:
    """Extract common experimental settings using transparent deterministic patterns."""
    clipped = text[:MAX_PAPER_CHARS]
    signals: dict[str, list[Signal]] = {}
    model_signals = _collect_matches(clipped, "model", MODEL_RE, repo_path=repo_path)
    dataset_signals = _collect_matches(clipped, "dataset", DATASET_RE, repo_path=repo_path)
    if model_signals:
        signals["model"] = model_signals
    if dataset_signals:
        signals["dataset"] = dataset_signals
    for field, (_, pattern) in SIGNAL_PATTERNS.items():
        values = _collect_matches(clipped, field, pattern, repo_path=repo_path)
        if values:
            signals[field] = values
    return signals


def _normalise(field: str, value: str) -> str:
    raw = value.strip().lower()
    if field == "learning_rate":
        try:
            return f"{float(raw):.12g}"
        except ValueError:
            pass
    if field == "metric":
        name, _, numeric = raw.partition(":")
        number = re.sub(r"\s+", "", numeric).replace("%", "")
        try:
            return f"{re.sub(r'[^a-z0-9]', '', name)}:{float(number):.8g}"
        except ValueError:
            return re.sub(r"[^a-z0-9]", "", raw)
    return re.sub(r"[^a-z0-9]", "", raw)


def _dedupe(signals: list[Signal], field: str) -> list[Signal]:
    seen: set[str] = set()
    result: list[Signal] = []
    for signal in signals:
        key = _normalise(field, signal.value)
        if key and key not in seen:
            seen.add(key)
            result.append(signal)
    return result


def build_comparison(paper_text: str, repository_files: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Build per-field comparisons with paper and repository line-level provenance."""
    paper_signals = extract_experimental_signals(paper_text)
    repo_signals: dict[str, list[Signal]] = {}
    for file in repository_files:
        path = file.get("path", "unknown")
        for field, found in extract_experimental_signals(file.get("content", ""), repo_path=path).items():
            repo_signals.setdefault(field, []).extend(found)

    labels = {
        "model": "Model / architecture",
        "dataset": "Dataset / benchmark",
        **{key: label for key, (label, _) in SIGNAL_PATTERNS.items()},
    }
    findings: list[dict[str, Any]] = []
    order = ("model", "dataset", "epochs", "batch_size", "learning_rate", "optimizer", "seed", "metric")
    for field in order:
        paper_values = _dedupe(paper_signals.get(field, []), field)
        if not paper_values:
            continue
        repo_values = _dedupe(repo_signals.get(field, []), field)
        paper_keys = {_normalise(field, item.value) for item in paper_values}
        repo_keys = {_normalise(field, item.value) for item in repo_values}

        if not repo_values:
            status = "missing_in_repo"
            explanation = "The paper reports this setting, but it was not found in the inspected repository files."
        elif paper_keys.isdisjoint(repo_keys):
            status = "conflict"
            explanation = "The inspected repository values differ from the values extracted from the paper. Confirm that the same experiment/configuration is being compared."
        elif len(paper_keys) > 1 or len(repo_keys) > 1:
            status = "needs_review"
            explanation = "At least one value matches, but multiple values occur. The correct experiment configuration needs human review."
        else:
            status = "matched"
            explanation = "The same value appears in the paper and in at least one inspected repository file."

        findings.append({
            "field": field,
            "label": labels[field],
            "status": status,
            "explanation": explanation,
            "paper_values": [{"value": item.value, "excerpt": item.excerpt} for item in paper_values[:4]],
            "repository_values": [{"value": item.value, "excerpt": item.excerpt} for item in repo_values[:6]],
        })
    return findings


async def run_reproducibility_audit(
    paper_text: str,
    repository_url: str,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Any]:
    """Create a static paper-to-code comparison report."""
    if len(paper_text.strip()) < 80:
        raise RepositoryAuditError(
            "The uploaded PDF does not contain enough extractable text. OCR/scanned-PDF support is not available in this audit yet."
        )
    repository = await fetch_repository_snapshot(repository_url, transport=transport)
    findings = build_comparison(paper_text, repository["files"])
    counts = {
        status: sum(1 for finding in findings if finding["status"] == status)
        for status in ("matched", "conflict", "missing_in_repo", "needs_review")
    }
    return {
        "audit_id": str(uuid.uuid4()),
        "audit_type": "static_paper_to_repository_comparison",
        "execution_performed": False,
        "paper_signal_count": len(findings),
        "repository": {key: value for key, value in repository.items() if key != "files"},
        "inspected_files": [item["path"] for item in repository["files"]],
        "tree_truncated": repository["tree_truncated"],
        "summary": counts,
        "findings": findings,
        "limitations": [
            "This is a static, heuristic comparison. It does not execute the repository or reproduce reported results.",
            "A matching value is not proof that the code produced the reported result.",
            "A conflict may reflect a different experiment, branch, configuration, or undocumented setting.",
            "Only a bounded selection of public text files was inspected; data files, notebooks, private repositories, and scanned-PDF OCR are not covered.",
        ],
    }
