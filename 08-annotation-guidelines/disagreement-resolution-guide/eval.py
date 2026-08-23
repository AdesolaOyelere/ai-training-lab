"""Run adjudicate() over the gold examples and check it reproduces the routed labels."""
from __future__ import annotations

import json
from pathlib import Path

from adjudicate import adjudicate


def load_gold(path: str | Path) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def run_eval(gold: list[dict]) -> dict:
    items = []
    n_matched = 0
    for g in gold:
        result = adjudicate(g["labels"])
        matched = (
            result.final_label == g["expect_final_label"]
            and result.agreement == g["expect_agreement"]
            and result.disagreement_type == g["expect_disagreement_type"]
            and result.needs_review == g["expect_needs_review"]
        )
        n_matched += matched
        items.append({
            "id": g["id"],
            "labels": g["labels"],
            "final_label": result.final_label,
            "agreement": result.agreement,
            "disagreement_type": result.disagreement_type,
            "needs_review": result.needs_review,
            "matched": matched,
        })

    n = len(gold)
    return {
        "n_examples": n,
        "gold_match_rate": round(n_matched / n, 4) if n else 0.0,
        "n_needs_review": sum(1 for it in items if it["needs_review"]),
        "items": items,
    }
