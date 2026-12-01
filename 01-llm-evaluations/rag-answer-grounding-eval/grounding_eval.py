"""Citation-aware grounding evaluation for retrieval-augmented answers."""

from __future__ import annotations

import re

_CITATION = re.compile(r"\[([^\]]+)\]")
_WORD = re.compile(r"[a-z0-9]+")
_STOP = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "was",
    "were",
    "with",
}


def _words(text: str) -> set[str]:
    return {word for word in _WORD.findall(text.lower()) if word not in _STOP}


def score_answer(answer: str, chunks: list[dict], threshold: float = 0.6) -> dict:
    """Check citation existence and lexical support from the cited chunks."""
    chunk_map = {str(chunk["id"]): chunk["text"] for chunk in chunks}
    citations = _CITATION.findall(answer)
    answer_text = _CITATION.sub("", answer)
    valid = [citation for citation in citations if citation in chunk_map]
    invalid = [citation for citation in citations if citation not in chunk_map]
    evidence_words = set().union(*(_words(chunk_map[citation]) for citation in valid)) if valid else set()
    answer_words = _words(answer_text)
    coverage = len(answer_words & evidence_words) / len(answer_words) if answer_words else 1.0
    grounded = bool(valid) and not invalid and coverage >= threshold
    return {
        "grounded": grounded,
        "citations": citations,
        "invalid_citations": invalid,
        "support_coverage": round(coverage, 4),
        "reason": "grounded" if grounded else ("invalid_citation" if invalid else "insufficient_support"),
    }


def evaluate(items: list[dict], threshold: float = 0.6) -> dict:
    per_item = [{"id": item.get("id"), **score_answer(item["answer"], item["chunks"], threshold)} for item in items]
    correct = sum(result["grounded"] == item["expected_grounded"] for result, item in zip(per_item, items, strict=True))
    return {
        "items": len(items),
        "grounded_rate": round(sum(item["grounded"] for item in per_item) / len(items), 4) if items else 0.0,
        "accuracy": round(correct / len(items), 4) if items else 0.0,
        "per_item": per_item,
    }
