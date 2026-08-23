"""Score raw-parse vs post-repair reliability over a labeled dataset."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from repair import extract_and_repair_json


@dataclass
class Case:
    id: str
    raw_text: str
    should_parse: bool


def load_dataset(path: str | Path) -> list[Case]:
    with open(path, encoding="utf-8") as f:
        return [Case(**json.loads(line)) for line in f if line.strip()]


def run_eval(cases: list[Case]) -> dict:
    items = []
    raw_ok = post_repair_ok = correct = 0
    for c in cases:
        raw_parses = False
        try:
            json.loads(c.raw_text)
            raw_parses = True
        except json.JSONDecodeError:
            pass

        parsed, repairs = extract_and_repair_json(c.raw_text)
        parses = parsed is not None
        matched = parses == c.should_parse

        raw_ok += raw_parses
        post_repair_ok += parses
        correct += matched
        items.append({
            "id": c.id,
            "should_parse": c.should_parse,
            "raw_parses": raw_parses,
            "parses_after_repair": parses,
            "matched": matched,
            "repairs": repairs,
        })

    n = len(cases)
    return {
        "n_cases": n,
        "raw_parse_rate": round(raw_ok / n, 4) if n else 0.0,
        "post_repair_parse_rate": round(post_repair_ok / n, 4) if n else 0.0,
        "label_accuracy": round(correct / n, 4) if n else 0.0,
        "items": items,
    }
