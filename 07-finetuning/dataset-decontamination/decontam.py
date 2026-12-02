"""Detect training examples that leak eval-benchmark content.

Fine-tuning (or pretraining) on text that overlaps a benchmark inflates eval
scores without improving the model — the classic decontamination problem.
The standard approach (used by GPT-3, Codex, and most modern pretraining
reports) is n-gram overlap: shingle every text into overlapping windows of n
words, and flag a train example as contaminated when too much of *its own*
content also appears in the eval set.

Two implementations are provided with identical results:

- `naive_decontaminate` re-derives the eval set's shingles from scratch for
  every train example — the shape a first-pass implementation tends to take.
- `decontaminate` builds one inverted index over the eval set up front and
  reuses it, so eval-side work happens once instead of once per train item.

See `benchmark.py` for the measured speedup between the two.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

_WORD_RE = re.compile(r"[a-z0-9]+")


def normalize(text: str) -> str:
    """Lowercase and reduce to a space-joined token stream, punctuation stripped."""
    return " ".join(_WORD_RE.findall(text.lower()))


def shingles(text: str, n: int) -> set[str]:
    """Word n-grams of the normalized text, as space-joined strings."""
    tokens = normalize(text).split()
    if len(tokens) < n:
        return {" ".join(tokens)} if tokens else set()
    return {" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


@dataclass
class Item:
    id: str
    text: str


def load_items(path: str | Path) -> list[Item]:
    """Load decontamination items from a JSONL file."""
    with open(path, encoding="utf-8") as file:
        return [Item(**json.loads(line)) for line in file if line.strip()]


@dataclass
class ContaminationResult:
    id: str
    contaminated: bool
    overlap_score: float  # fraction of this item's own shingles found in the eval set
    matched_eval_ids: list[str] = field(default_factory=list)


def _score(train_shingles: set[str], index: dict[str, set[str]]) -> tuple[float, list[str]]:
    if not train_shingles:
        return 0.0, []
    matched_eval_ids: set[str] = set()
    hit_count = 0
    for sh in train_shingles:
        eval_ids = index.get(sh)
        if eval_ids:
            hit_count += 1
            matched_eval_ids |= eval_ids
    return hit_count / len(train_shingles), sorted(matched_eval_ids)


def build_index(eval_items: list[Item], n: int) -> dict[str, set[str]]:
    """Inverted index: shingle -> set of eval item ids containing it. Built once, O(n_eval)."""
    index: dict[str, set[str]] = {}
    for item in eval_items:
        for sh in shingles(item.text, n):
            index.setdefault(sh, set()).add(item.id)
    return index


def decontaminate(
    train_items: list[Item],
    eval_items: list[Item],
    n: int = 6,
    threshold: float = 0.5,
) -> list[ContaminationResult]:
    """Indexed implementation: build the eval index once, reuse it for every train item."""
    index = build_index(eval_items, n)
    results = []
    for item in train_items:
        score, matched = _score(shingles(item.text, n), index)
        results.append(
            ContaminationResult(
                id=item.id, contaminated=score >= threshold, overlap_score=round(score, 4),
                matched_eval_ids=matched,
            )
        )
    return results


def naive_decontaminate(
    train_items: list[Item],
    eval_items: list[Item],
    n: int = 6,
    threshold: float = 0.5,
) -> list[ContaminationResult]:
    """Naive implementation: re-shingle the whole eval set inside the train loop."""
    results = []
    for item in train_items:
        train_shingles = shingles(item.text, n)
        matched_eval_ids: set[str] = set()
        hit_count = 0
        for sh in train_shingles:
            for eval_item in eval_items:  # re-derives eval shingles every time
                if sh in shingles(eval_item.text, n):
                    hit_count += 1
                    matched_eval_ids.add(eval_item.id)
                    break
        score = hit_count / len(train_shingles) if train_shingles else 0.0
        results.append(
            ContaminationResult(
                id=item.id, contaminated=score >= threshold, overlap_score=round(score, 4),
                matched_eval_ids=sorted(matched_eval_ids),
            )
        )
    return results


def summarize(results: list[ContaminationResult]) -> dict:
    n = len(results)
    contaminated = [r for r in results if r.contaminated]
    return {
        "n_train": n,
        "n_contaminated": len(contaminated),
        "contamination_rate": round(len(contaminated) / n, 4) if n else 0.0,
        "contaminated_ids": [r.id for r in contaminated],
    }
