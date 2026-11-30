"""Deterministic evaluation metrics for document-grounded answers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
STOP_WORDS = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "is", "it", "of", "on", "or", "that", "the", "to", "was", "with"}

# Single source of truth for the scored metric names, so evaluator.py's
# failure dict and report.py's averages dict can't drift if a metric is
# ever added, renamed, or removed.
METRIC_NAMES = (
    "citation_validity",
    "evidence_coverage",
    "retrieval_recall_at_k",
    "retrieval_mrr",
    "groundedness",
    "required_fact_recall",
    "latency_ms",
    "cost_usd",
)


def _round(value: float | None) -> float | None:
    return None if value is None else round(value, 4)


def tokens(text: str) -> set[str]:
    return {token for token in TOKEN_PATTERN.findall(text.lower()) if token not in STOP_WORDS and len(token) > 1}


@dataclass(frozen=True)
class Thresholds:
    citation_validity: float = 1.0
    evidence_coverage: float = 0.8
    retrieval_recall_at_k: float = 0.8
    retrieval_mrr: float = 0.5
    groundedness: float = 0.7
    required_fact_recall: float = 0.8
    latency_ms: int = 1500
    cost_usd: float = 0.01


def score_case(case: dict[str, Any], thresholds: Thresholds | None = None, k: int | None = None) -> dict[str, Any]:
    """Score one case.

    ``k`` (or ``case["k"]``) is the retrieval cut-off: ``retrieval_recall_at_k``
    only considers the first ``k`` entries of the ranking. Without it the whole
    ranking is used. Duplicate document ids raise ``ValueError``.

    Metrics that are undefined for the case (no expected documents for
    evidence_coverage / retrieval_recall_at_k / retrieval_mrr, no required facts for
    required_fact_recall) are reported as ``None`` ("N/A") instead of a
    vacuous 1.0, and are not counted as threshold failures.
    """
    limits = thresholds or Thresholds()
    document_ids = [document["id"] for document in case["documents"]]
    duplicates = sorted({document_id for document_id in document_ids if document_ids.count(document_id) > 1})
    if duplicates:
        raise ValueError(f"Duplicate document ids: {', '.join(duplicates)}")
    documents = {document["id"]: document["text"] for document in case["documents"]}
    cutoff = k if k is not None else case.get("k")
    if cutoff is not None and (isinstance(cutoff, bool) or not isinstance(cutoff, int) or cutoff < 1):
        raise ValueError("k must be a positive integer")
    cited = set(case["candidate"]["citations"])
    valid_citations = cited & documents.keys()
    expected = set(case["expected_document_ids"])
    # Preserve ranking for retrieval metrics. Older fixtures remain supported:
    # citations are treated as the retrieved ranking when no explicit list exists.
    explicit_ranking = case["candidate"].get("retrieved_document_ids")
    retrieved = list(explicit_ranking if explicit_ranking is not None else case["candidate"]["citations"])

    citation_validity = len(valid_citations) / len(cited) if cited else 0.0
    evidence_coverage = len(valid_citations & expected) / len(expected) if expected else None
    ranked_at_k = retrieved[:cutoff] if cutoff is not None else retrieved
    retrieval_recall_at_k = (
        len(set(ranked_at_k) & expected) / len(expected) if expected else None
    )
    first_relevant_rank = next(
        (rank for rank, document_id in enumerate(retrieved, start=1) if document_id in expected),
        None,
    )
    retrieval_mrr: float | None = 1.0 / first_relevant_rank if first_relevant_rank else 0.0
    if not expected:
        retrieval_mrr = None

    answer_tokens = tokens(case["candidate"]["answer"])
    context_tokens = tokens(" ".join(documents[document_id] for document_id in valid_citations))
    groundedness = len(answer_tokens & context_tokens) / len(answer_tokens) if answer_tokens else 0.0

    answer_lower = case["candidate"]["answer"].lower()
    required_facts = case["required_facts"]
    required_fact_recall = sum(fact.lower() in answer_lower for fact in required_facts) / len(required_facts) if required_facts else None

    latency_ms = int(case["candidate"]["latency_ms"])
    cost_usd = float(case["candidate"]["cost_usd"])
    metrics = {
        "citation_validity": round(citation_validity, 4),
        "evidence_coverage": _round(evidence_coverage),
        "retrieval_recall_at_k": _round(retrieval_recall_at_k),
        "retrieval_mrr": _round(retrieval_mrr),
        "groundedness": round(groundedness, 4),
        "required_fact_recall": _round(required_fact_recall),
        "latency_ms": latency_ms,
        "cost_usd": cost_usd,
    }
    failures = [
        name
        for name, passed in {
            "citation_validity": citation_validity >= limits.citation_validity,
            "evidence_coverage": evidence_coverage is None or evidence_coverage >= limits.evidence_coverage,
            "retrieval_recall_at_k": retrieval_recall_at_k is None or retrieval_recall_at_k >= limits.retrieval_recall_at_k,
            "retrieval_mrr": retrieval_mrr is None or retrieval_mrr >= limits.retrieval_mrr,
            "groundedness": groundedness >= limits.groundedness,
            "required_fact_recall": required_fact_recall is None or required_fact_recall >= limits.required_fact_recall,
            "latency_ms": latency_ms <= limits.latency_ms,
            "cost_usd": cost_usd <= limits.cost_usd,
        }.items()
        if not passed
    ]
    review_required = bool(failures)
    return {
        "case_id": case["case_id"],
        "passed": not review_required,
        "decision": "human_review" if review_required else "pass",
        "review_required": review_required,
        "failures": failures,
        "metrics": metrics,
    }
