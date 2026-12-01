"""Deterministic claim-level faithfulness scoring against source context.

This is a deliberately transparent lexical baseline, not a general entailment model.
Each response sentence is treated as an atomic claim and matched to the source sentence
that covers the largest share of its content tokens. A claim is supported only when
its content-token coverage clears the threshold and its numbers and negation agree
with the evidence. The trace makes every decision auditable.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])|\n+")
_TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)?|\d+(?:\.\d+)?%?", re.IGNORECASE)
_NUMBER = re.compile(r"\b\d+(?:\.\d+)?%?\b")
_NEGATIONS = {
    "no",
    "not",
    "never",
    "neither",
    "nor",
    "without",
    "cannot",
    "can't",
    "didn't",
    "doesn't",
    "isn't",
    "wasn't",
    "won't",
}
_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "been",
    "being",
    "by",
    "for",
    "from",
    "has",
    "have",
    "he",
    "her",
    "his",
    "i",
    "in",
    "is",
    "it",
    "its",
    "of",
    "on",
    "or",
    "she",
    "that",
    "the",
    "their",
    "they",
    "this",
    "to",
    "was",
    "were",
    "will",
    "with",
    "you",
}


def split_claims(text: str) -> list[str]:
    """Split prose into non-empty sentence-like claims."""
    return [part.strip() for part in _SENTENCE.split(text.strip()) if part.strip()]


def _tokens(text: str) -> list[str]:
    return [token.lower() for token in _TOKEN.findall(text)]


def _content_tokens(text: str) -> set[str]:
    return {token for token in _tokens(text) if token not in _STOPWORDS and token not in _NEGATIONS}


def _has_negation(text: str) -> bool:
    return bool(set(_tokens(text)) & _NEGATIONS)


def _numbers(text: str) -> set[str]:
    return set(_NUMBER.findall(text))


def score_claim(claim: str, source_sentences: Iterable[str], threshold: float = 0.75) -> dict:
    """Return the best evidence match and an auditable support decision."""
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")

    claim_tokens = _content_tokens(claim)
    candidates: list[tuple[float, str]] = []
    for sentence in source_sentences:
        evidence_tokens = _content_tokens(sentence)
        coverage = len(claim_tokens & evidence_tokens) / len(claim_tokens) if claim_tokens else 0.0
        candidates.append((coverage, sentence))

    coverage, evidence = max(candidates, default=(0.0, ""), key=lambda item: item[0])
    number_match = _numbers(claim).issubset(_numbers(evidence))
    negation_match = _has_negation(claim) == _has_negation(evidence)
    supported = bool(claim_tokens) and coverage >= threshold and number_match and negation_match

    if supported:
        reason = "supported"
    elif not claim_tokens:
        reason = "no_content"
    elif coverage < threshold:
        reason = "insufficient_overlap"
    elif not number_match:
        reason = "number_mismatch"
    else:
        reason = "negation_mismatch"

    return {
        "claim": claim,
        "supported": supported,
        "reason": reason,
        "coverage": round(coverage, 4),
        "evidence": evidence or None,
    }


def score_response(source: str, response: str, threshold: float = 0.75) -> dict:
    """Score all response claims against a source document."""
    source_sentences = split_claims(source)
    claims = [score_claim(claim, source_sentences, threshold) for claim in split_claims(response)]
    supported = sum(item["supported"] for item in claims)
    total = len(claims)
    faithfulness = supported / total if total else 1.0
    return {
        "claim_count": total,
        "supported_claims": supported,
        "unsupported_claims": total - supported,
        "faithfulness": round(faithfulness, 4),
        "hallucination_rate": round(1 - faithfulness, 4),
        "claims": claims,
    }


def evaluate(items: list[dict], threshold: float = 0.75) -> dict:
    """Evaluate a dataset and, when labels exist, report detector metrics."""
    per_item = []
    true_positive = false_positive = false_negative = 0
    labeled_claims = 0

    for item in items:
        result = {"id": item.get("id"), **score_response(item["source"], item["response"], threshold)}
        expected = item.get("expected_supported")
        if expected is not None:
            if len(expected) != result["claim_count"]:
                raise ValueError(f"{item.get('id', '<unknown>')}: expected_supported length does not match claims")
            for prediction, truth in zip(result["claims"], expected, strict=True):
                predicted_hallucination = not prediction["supported"]
                actual_hallucination = not truth
                true_positive += predicted_hallucination and actual_hallucination
                false_positive += predicted_hallucination and not actual_hallucination
                false_negative += not predicted_hallucination and actual_hallucination
                labeled_claims += 1
        per_item.append(result)

    total_claims = sum(item["claim_count"] for item in per_item)
    supported_claims = sum(item["supported_claims"] for item in per_item)
    precision_denominator = true_positive + false_positive
    recall_denominator = true_positive + false_negative
    precision = true_positive / precision_denominator if precision_denominator else 1.0
    recall = true_positive / recall_denominator if recall_denominator else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    return {
        "items": len(per_item),
        "claims": total_claims,
        "faithfulness": round(supported_claims / total_claims, 4) if total_claims else 1.0,
        "hallucination_rate": round(1 - supported_claims / total_claims, 4) if total_claims else 0.0,
        "labeled_claims": labeled_claims,
        "hallucination_precision": round(precision, 4),
        "hallucination_recall": round(recall, 4),
        "hallucination_f1": round(f1, 4),
        "per_item": per_item,
    }
