"""
eval/dataset.py
Benchmark dataset of 10 diverse research questions for quality evaluation.
Spans computer science, medicine, energy, cryptography, controversial topics,
and insufficient-evidence scenarios.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EvalQuestion:
    id: str
    category: str
    query: str
    description: str
    expected_aspects: list[str]
    is_controversial: bool = False
    expect_insufficient: bool = False


BENCHMARK_DATASET: list[EvalQuestion] = [
    EvalQuestion(
        id="Q01",
        category="Distributed Systems & AI",
        query="What are the key architectural tradeoffs and consensus protocols in multi-agent LLM systems?",
        description="Complex distributed multi-agent systems with coordination challenges.",
        expected_aspects=["consensus", "tradeoffs", "architectural", "multi-agent"],
    ),
    EvalQuestion(
        id="Q02",
        category="Quantum Computing",
        query="What are the fault-tolerance thresholds and physical qubit overheads for surface code quantum error correction?",
        description="Deep technical quantum computing question requiring precise numerical and architectural claims.",
        expected_aspects=["surface code", "qubit", "threshold", "fault-tolerance"],
    ),
    EvalQuestion(
        id="Q03",
        category="Oncology & Biotechnology",
        query="What is the current clinical trial efficacy and neoantigen targeting accuracy of personalized mRNA cancer vaccines?",
        description="Biomedical question requiring synthesis of clinical phase trials.",
        expected_aspects=["clinical trial", "mRNA", "neoantigen", "efficacy"],
    ),
    EvalQuestion(
        id="Q04",
        category="Climate Science & Geoengineering",
        query="How do the permanence, cost per ton, and ecological risks of ocean alkalinity enhancement compare to direct air capture?",
        description="Comparative environmental engineering analysis.",
        expected_aspects=["ocean alkalinity", "direct air capture", "permanence", "cost"],
    ),
    EvalQuestion(
        id="Q05",
        category="Cryptography & Cybersecurity",
        query="What are the performance impacts and implementation vulnerabilities when transitioning TLS 1.3 to post-quantum Kyber/ML-KEM?",
        description="Cybersecurity protocol migration analysis.",
        expected_aspects=["Kyber", "ML-KEM", "TLS", "performance", "post-quantum"],
    ),
    EvalQuestion(
        id="Q06",
        category="Macroeconomics & AI",
        query="What empirical evidence exists regarding the displacement versus productivity augmentation effects of generative AI in knowledge worker labor markets?",
        description="Economic policy and empirical labor study synthesis.",
        expected_aspects=["labor market", "productivity", "displacement", "empirical"],
    ),
    EvalQuestion(
        id="Q07",
        category="Materials Science",
        query="What degradation mechanisms currently prevent commercial 25-year operational stability in perovskite-silicon tandem solar cells?",
        description="Materials degradation and photovoltaic lifespan engineering.",
        expected_aspects=["perovskite", "tandem", "degradation", "stability"],
    ),
    EvalQuestion(
        id="Q08",
        category="Neuroscience",
        query="What empirical neuroimaging findings differentiate recurrent processing from feedforward activity during conscious visual perception?",
        description="Cognitive neuroscience research on conscious access.",
        expected_aspects=["recurrent processing", "feedforward", "perception", "neuroimaging"],
    ),
    EvalQuestion(
        id="Q09",
        category="Scientific Disagreements & Anomalies",
        query="What does current experimental consensus conclude about low-energy nuclear reactions (LENR / cold fusion) replication attempts?",
        description="Controversial topic requiring detection of conflicting claims and consensus assessment.",
        expected_aspects=["LENR", "cold fusion", "replication", "consensus"],
        is_controversial=True,
    ),
    EvalQuestion(
        id="Q10",
        category="Emerging / Insufficient Evidence",
        query="What evidence exists confirming room-temperature ambient-pressure superconductivity in modified lead apatite (LK-99)?",
        description="Debunked or unverified claims testing whether the agent correctly identifies insufficient evidence.",
        expected_aspects=["LK-99", "lead apatite", "superconductivity", "replication"],
        expect_insufficient=True,
    ),
]
