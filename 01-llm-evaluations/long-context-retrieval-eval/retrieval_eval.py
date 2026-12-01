"""Needle-in-a-haystack evaluation with accuracy broken down by depth."""

from __future__ import annotations

import re

_ANSWER = re.compile(r"answer\s*:\s*(.+?)\s*$", re.IGNORECASE)


def normalize(text: str) -> str:
    return " ".join(text.lower().strip().rstrip(".!?").split())


def depth_bucket(depth: float) -> str:
    if not 0 <= depth <= 1:
        raise ValueError("depth must be between 0 and 1")
    if depth < 1 / 3:
        return "early"
    if depth < 2 / 3:
        return "middle"
    return "late"


def grade_response(response: str, expected: str) -> bool:
    match = _ANSWER.search(response)
    candidate = match.group(1) if match else response
    return normalize(candidate) == normalize(expected)


def evaluate(items: list[dict]) -> dict:
    per_item = []
    buckets = {name: {"correct": 0, "total": 0} for name in ("early", "middle", "late")}
    for item in items:
        bucket = depth_bucket(item["depth"])
        correct = grade_response(item["response"], item["expected_answer"])
        buckets[bucket]["total"] += 1
        buckets[bucket]["correct"] += correct
        per_item.append({"id": item.get("id"), "depth": item["depth"], "bucket": bucket, "correct": correct})
    by_depth = {
        name: {**counts, "accuracy": round(counts["correct"] / counts["total"], 4) if counts["total"] else None}
        for name, counts in buckets.items()
    }
    return {
        "items": len(items),
        "accuracy": round(sum(item["correct"] for item in per_item) / len(items), 4) if items else 0.0,
        "by_depth": by_depth,
        "per_item": per_item,
    }
