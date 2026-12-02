"""Paired comparison of direct-answer and step-by-step prompting."""
from __future__ import annotations

import re

_FINAL = re.compile(r"(?:answer|final answer)\s*:\s*([^\n.!?]+)", re.IGNORECASE)
_TOKEN = re.compile(r"\w+|[^\w\s]")


def normalize_answer(text: str) -> str:
    """Extract an explicitly labeled answer and normalize it for exact matching."""
    match = _FINAL.search(text)
    answer = match.group(1) if match else text
    return " ".join(answer.strip().lower().split())


def token_count(text: str) -> int:
    """Transparent tokenizer proxy used consistently across both conditions."""
    return len(_TOKEN.findall(text))


def score_item(item: dict) -> dict:
    expected = normalize_answer(str(item["expected_answer"]))
    direct = item["direct_response"]
    cot = item["cot_response"]
    direct_correct = normalize_answer(direct) == expected
    cot_correct = normalize_answer(cot) == expected
    return {
        "id": item.get("id"),
        "direct_correct": direct_correct,
        "cot_correct": cot_correct,
        "direct_tokens": token_count(direct),
        "cot_tokens": token_count(cot),
        "outcome": (
            "cot_only"
            if cot_correct and not direct_correct
            else "direct_only"
            if direct_correct and not cot_correct
            else "both_correct"
            if direct_correct
            else "both_wrong"
        ),
    }


def evaluate(items: list[dict]) -> dict:
    """Aggregate paired accuracy and verbosity without treating rows as independent."""
    per_item = [score_item(item) for item in items]
    count = len(per_item)
    if not count:
        return {
            "items": 0,
            "direct_accuracy": 0.0,
            "cot_accuracy": 0.0,
            "accuracy_delta": 0.0,
            "mean_direct_tokens": 0.0,
            "mean_cot_tokens": 0.0,
            "extra_tokens_per_item": 0.0,
            "cot_only_wins": 0,
            "direct_only_wins": 0,
            "per_item": [],
        }

    direct_accuracy = sum(row["direct_correct"] for row in per_item) / count
    cot_accuracy = sum(row["cot_correct"] for row in per_item) / count
    mean_direct = sum(row["direct_tokens"] for row in per_item) / count
    mean_cot = sum(row["cot_tokens"] for row in per_item) / count
    return {
        "items": count,
        "direct_accuracy": round(direct_accuracy, 4),
        "cot_accuracy": round(cot_accuracy, 4),
        "accuracy_delta": round(cot_accuracy - direct_accuracy, 4),
        "mean_direct_tokens": round(mean_direct, 2),
        "mean_cot_tokens": round(mean_cot, 2),
        "extra_tokens_per_item": round(mean_cot - mean_direct, 2),
        "cot_only_wins": sum(row["outcome"] == "cot_only" for row in per_item),
        "direct_only_wins": sum(row["outcome"] == "direct_only" for row in per_item),
        "per_item": per_item,
    }
