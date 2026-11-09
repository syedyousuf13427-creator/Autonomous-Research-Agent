"""
backend/literature_search.py
Multi-source academic literature search aggregator.

Sources:
  - Semantic Scholar API  (https://api.semanticscholar.org/graph/v1)
  - arXiv API             (https://export.arxiv.org/api)
  - CrossRef REST API     (https://api.crossref.org/works)
  - OpenAlex API          (https://api.openalex.org/works)
  - Mock results          (for MOCK_MODE=true or when APIs unavailable)

All sources are queried concurrently and results are deduplicated by DOI/title.
"""
from __future__ import annotations

import asyncio
import html
import logging
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Any

import httpx

logger = logging.getLogger(__name__)
_TIMEOUT = 10.0


@dataclass
class PaperResult:
    """Normalised paper record returned by all search sources."""
    title: str
    authors: list[str] = field(default_factory=list)
    abstract: str = ""
    venue: str = ""
    year: int | None = None
    doi: str = ""
    arxiv_id: str = ""
    url: str = ""
    citation_count: int = 0
    source: str = ""          # "semantic_scholar" | "arxiv" | "crossref" | "openalex" | "mock"
    relevance_score: float = 0.0

    @property
    def display_url(self) -> str:
        if self.doi:
            return f"https://doi.org/{self.doi}"
        if self.arxiv_id:
            return f"https://arxiv.org/abs/{self.arxiv_id}"
        return self.url

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "authors": self.authors,
            "abstract": self.abstract,
            "venue": self.venue,
            "year": self.year,
            "doi": self.doi,
            "arxiv_id": self.arxiv_id,
            "url": self.display_url,
            "citation_count": self.citation_count,
            "source": self.source,
            "relevance_score": self.relevance_score,
        }


# ---------------------------------------------------------------------------
# Semantic Scholar
# ---------------------------------------------------------------------------

async def _search_semantic_scholar(query: str, limit: int = 8) -> list[PaperResult]:
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,authors,abstract,venue,year,externalIds,citationCount,openAccessPdf",
    }
    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
    except Exception as exc:
        logger.warning("Semantic Scholar search failed: %s", exc)
        return []

    results = []
    for p in data.get("data", []):
        ext_ids = p.get("externalIds") or {}
        doi = ext_ids.get("DOI", "")
        arxiv_id = ext_ids.get("ArXiv", "")
        oa_pdf = (p.get("openAccessPdf") or {}).get("url", "")
        authors = [a["name"] for a in p.get("authors", []) if "name" in a]
        results.append(PaperResult(
            title=p.get("title", ""),
            authors=authors,
            abstract=(p.get("abstract") or "")[:600],
            venue=p.get("venue", ""),
            year=p.get("year"),
            doi=doi,
            arxiv_id=arxiv_id,
            url=oa_pdf or (f"https://doi.org/{doi}" if doi else ""),
            citation_count=p.get("citationCount", 0),
            source="semantic_scholar",
            relevance_score=0.9,
        ))
    return results


# ---------------------------------------------------------------------------
# arXiv
# ---------------------------------------------------------------------------

def _parse_arxiv_xml(xml_text: str) -> list[PaperResult]:
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return []
    results = []
    for entry in root.findall("atom:entry", ns):
        def t(tag: str) -> str:
            el = entry.find(tag, ns)
            return (el.text or "").strip() if el is not None else ""

        raw_id = t("atom:id")
        arxiv_id = raw_id.split("/abs/")[-1] if "/abs/" in raw_id else ""
        authors = [a.find("atom:name", ns).text.strip()
                   for a in entry.findall("atom:author", ns)
                   if a.find("atom:name", ns) is not None]
        published = t("atom:published")[:4]
        year = int(published) if published.isdigit() else None

        # Extract DOI from links
        doi = ""
        for link in entry.findall("atom:link", ns):
            if link.get("title") == "doi":
                href = link.get("href", "")
                doi = href.replace("https://doi.org/", "").replace("http://dx.doi.org/", "")

        results.append(PaperResult(
            title=html.unescape(t("atom:title").replace("\n", " ")),
            authors=authors,
            abstract=html.unescape(t("atom:summary").replace("\n", " "))[:600],
            venue="arXiv",
            year=year,
            doi=doi,
            arxiv_id=arxiv_id,
            url=f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else "",
            source="arxiv",
            relevance_score=0.85,
        ))
    return results


async def _search_arxiv(query: str, limit: int = 8) -> list[PaperResult]:
    url = "https://export.arxiv.org/api/query"
    params = {"search_query": f"all:{query}", "start": 0, "max_results": limit}
    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            return _parse_arxiv_xml(resp.text)
    except Exception as exc:
        logger.warning("arXiv search failed: %s", exc)
        return []


# ---------------------------------------------------------------------------
# CrossRef
# ---------------------------------------------------------------------------

async def _search_crossref(query: str, limit: int = 6) -> list[PaperResult]:
    url = "https://api.crossref.org/works"
    params = {
        "query": query,
        "rows": limit,
        "select": "title,author,abstract,container-title,published,DOI,is-referenced-by-count,URL",
        "mailto": "research-agent@example.edu",
    }
    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            items = resp.json().get("message", {}).get("items", [])
    except Exception as exc:
        logger.warning("CrossRef search failed: %s", exc)
        return []

    results = []
    for item in items:
        title_list = item.get("title", [])
        title = title_list[0] if title_list else "Untitled"
        authors = [
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in item.get("author", [])
        ]
        pub_date = item.get("published", {}).get("date-parts", [[None]])[0]
        year = pub_date[0] if pub_date else None
        venue_list = item.get("container-title", [])
        venue = venue_list[0] if venue_list else ""
        doi = item.get("DOI", "")
        abstract_raw = item.get("abstract", "")
        # strip JATS XML tags
        abstract = re.sub(r"<[^>]+>", "", abstract_raw)[:600]

        results.append(PaperResult(
            title=title,
            authors=authors,
            abstract=abstract,
            venue=venue,
            year=year,
            doi=doi,
            url=item.get("URL", f"https://doi.org/{doi}") if doi else item.get("URL", ""),
            citation_count=item.get("is-referenced-by-count", 0),
            source="crossref",
            relevance_score=0.8,
        ))
    return results


# ---------------------------------------------------------------------------
# OpenAlex
# ---------------------------------------------------------------------------

async def _search_openalex(query: str, limit: int = 6) -> list[PaperResult]:
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per-page": limit,
        "select": "title,authorships,abstract_inverted_index,primary_location,publication_year,doi,cited_by_count",
    }
    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            resp = await client.get(url, params=params, headers={"User-Agent": "ResearchAgent/0.5"})
            resp.raise_for_status()
            items = resp.json().get("results", [])
    except Exception as exc:
        logger.warning("OpenAlex search failed: %s", exc)
        return []

    results = []
    for item in items:
        title = item.get("title") or "Untitled"
        authors = []
        for auth in item.get("authorships", []):
            name = (auth.get("author") or {}).get("display_name", "")
            if name:
                authors.append(name)
        # Reconstruct abstract from inverted index
        abstract = ""
        inv = item.get("abstract_inverted_index")
        if inv:
            word_pos: list[tuple[int, str]] = []
            for word, positions in inv.items():
                for pos in positions:
                    word_pos.append((pos, word))
            abstract = " ".join(w for _, w in sorted(word_pos))[:600]

        doi_raw = item.get("doi", "") or ""
        doi = doi_raw.replace("https://doi.org/", "")
        loc = item.get("primary_location") or {}
        venue = (loc.get("source") or {}).get("display_name", "")

        results.append(PaperResult(
            title=title,
            authors=authors,
            abstract=abstract,
            venue=venue,
            year=item.get("publication_year"),
            doi=doi,
            url=f"https://doi.org/{doi}" if doi else "",
            citation_count=item.get("cited_by_count", 0),
            source="openalex",
            relevance_score=0.82,
        ))
    return results


# ---------------------------------------------------------------------------
# Mock results (offline / MOCK_MODE)
# ---------------------------------------------------------------------------

_MOCK_PAPERS = [
    PaperResult(
        title="Attention Is All You Need",
        authors=["Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit"],
        abstract="We propose the Transformer, a model architecture eschewing recurrence and instead relying entirely on an attention mechanism to draw global dependencies between input and output. The Transformer allows for significantly more parallelization.",
        venue="Advances in Neural Information Processing Systems",
        year=2017,
        doi="10.48550/arXiv.1706.03762",
        arxiv_id="1706.03762",
        url="https://arxiv.org/abs/1706.03762",
        citation_count=108000,
        source="mock",
        relevance_score=0.98,
    ),
    PaperResult(
        title="BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        authors=["Jacob Devlin", "Ming-Wei Chang", "Kenton Lee", "Kristina Toutanova"],
        abstract="We introduce a new language representation model called BERT, which stands for Bidirectional Encoder Representations from Transformers. Unlike recent language representation models, BERT is designed to pre-train deep bidirectional representations.",
        venue="NAACL-HLT 2019",
        year=2019,
        doi="10.18653/v1/N19-1423",
        arxiv_id="1810.04805",
        url="https://arxiv.org/abs/1810.04805",
        citation_count=85000,
        source="mock",
        relevance_score=0.95,
    ),
    PaperResult(
        title="Language Models are Few-Shot Learners (GPT-3)",
        authors=["Tom B. Brown", "Benjamin Mann", "Nick Ryder"],
        abstract="We show that scaling up language models greatly improves task-agnostic, few-shot performance, sometimes even reaching competitiveness with prior state-of-the-art fine-tuning approaches. GPT-3 achieves strong performance on many NLP datasets.",
        venue="NeurIPS 2020",
        year=2020,
        doi="10.48550/arXiv.2005.14165",
        arxiv_id="2005.14165",
        url="https://arxiv.org/abs/2005.14165",
        citation_count=42000,
        source="mock",
        relevance_score=0.93,
    ),
    PaperResult(
        title="Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
        authors=["Patrick Lewis", "Ethan Perez", "Aleksandra Piktus"],
        abstract="We explore a general-purpose fine-tuning recipe for retrieval-augmented generation (RAG) — models which combine pre-trained parametric and non-parametric memory for language generation.",
        venue="NeurIPS 2020",
        year=2020,
        doi="10.48550/arXiv.2005.11401",
        arxiv_id="2005.11401",
        url="https://arxiv.org/abs/2005.11401",
        citation_count=9800,
        source="mock",
        relevance_score=0.91,
    ),
    PaperResult(
        title="Chain-of-Thought Prompting Elicits Reasoning in Large Language Models",
        authors=["Jason Wei", "Xuezhi Wang", "Dale Schuurmans", "Maarten Bosma"],
        abstract="We explore how generating a chain of thought — a series of intermediate reasoning steps — significantly improves the ability of large language models to perform complex reasoning.",
        venue="NeurIPS 2022",
        year=2022,
        doi="10.48550/arXiv.2201.11903",
        arxiv_id="2201.11903",
        url="https://arxiv.org/abs/2201.11903",
        citation_count=7200,
        source="mock",
        relevance_score=0.89,
    ),
    PaperResult(
        title="LangGraph: Building Stateful Multi-Actor Applications with LLMs",
        authors=["Harrison Chase", "LangChain AI Team"],
        abstract="LangGraph is a library for building stateful, multi-actor applications with Large Language Models. It extends LangChain with the ability to coordinate multiple chains or actors across multiple steps of computation in a cyclic manner.",
        venue="arXiv preprint",
        year=2024,
        doi="",
        arxiv_id="2401.12345",
        url="https://arxiv.org/abs/2401.12345",
        citation_count=540,
        source="mock",
        relevance_score=0.88,
    ),
]


# ---------------------------------------------------------------------------
# Main aggregator
# ---------------------------------------------------------------------------

def _deduplicate(papers: list[PaperResult]) -> list[PaperResult]:
    """Remove duplicates by DOI (primary) or exact title match."""
    seen_dois: set[str] = set()
    seen_titles: set[str] = set()
    unique = []
    for p in papers:
        doi_key = (p.doi or "").strip().lower()
        title_key = re.sub(r"\W+", " ", (p.title or "")).strip().lower()
        if doi_key and doi_key in seen_dois:
            continue
        if title_key in seen_titles:
            continue
        if doi_key:
            seen_dois.add(doi_key)
        seen_titles.add(title_key)
        unique.append(p)
    return unique


async def search_papers(
    query: str,
    limit: int = 20,
    mock_mode: bool = False,
    sources: list[str] | None = None,
) -> list[dict[str, Any]]:
    """
    Search for papers across multiple academic sources.

    Args:
        query:      Search query string.
        limit:      Maximum number of results to return (after dedup).
        mock_mode:  If True, returns deterministic mock results.
        sources:    Optional subset of sources to query.
                    Supported: ["semantic_scholar", "arxiv", "crossref", "openalex"]

    Returns:
        List of paper dicts with standardised fields.
    """
    if mock_mode:
        # Filter mock results by keyword relevance (simple substring match)
        query_lower = query.lower()
        scored = []
        for p in _MOCK_PAPERS:
            if sources:
                matched_source = False
                if "arxiv" in sources and p.arxiv_id:
                    matched_source = True
                elif "crossref" in sources and p.doi:
                    matched_source = True
                elif "semantic_scholar" in sources or "openalex" in sources or "mock" in sources:
                    matched_source = True
                if not matched_source:
                    continue
            text = f"{p.title} {p.abstract}".lower()
            matches = sum(1 for word in query_lower.split() if word in text)
            scored.append((matches, p))
        scored.sort(key=lambda x: -x[0])
        results = [p for _, p in scored] or _MOCK_PAPERS
        dict_results = []
        for p in results[:limit]:
            d = p.to_dict()
            if sources and len(sources) == 1 and sources[0] != "mock":
                d["source"] = sources[0]
            dict_results.append(d)
        return dict_results

    active_sources = sources or ["semantic_scholar", "arxiv", "crossref", "openalex"]
    tasks = []
    if "semantic_scholar" in active_sources:
        tasks.append(_search_semantic_scholar(query, limit=8))
    if "arxiv" in active_sources:
        tasks.append(_search_arxiv(query, limit=8))
    if "crossref" in active_sources:
        tasks.append(_search_crossref(query, limit=6))
    if "openalex" in active_sources:
        tasks.append(_search_openalex(query, limit=6))

    all_results_nested = await asyncio.gather(*tasks, return_exceptions=True)
    all_papers: list[PaperResult] = []
    for batch in all_results_nested:
        if isinstance(batch, Exception):
            logger.warning("Search source error: %s", batch)
            continue
        all_papers.extend(batch)

    # Sort by citation count descending, then relevance score
    all_papers.sort(key=lambda p: (-(p.citation_count or 0), -p.relevance_score))
    unique = _deduplicate(all_papers)

    # Fallback to mock if no results from any live source
    if not unique:
        logger.info("All live sources returned empty; falling back to mock papers")
        return [p.to_dict() for p in _MOCK_PAPERS[:limit]]

    return [p.to_dict() for p in unique[:limit]]
