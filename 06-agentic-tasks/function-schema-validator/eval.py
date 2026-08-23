"""Score the validator's valid/invalid verdict against a labeled set of calls."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from validator import validate_call


@dataclass
class LabeledCall:
    id: str
    tool: str
    arguments: dict
    expect_valid: bool


def load_catalog(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_calls(path: str | Path) -> list[LabeledCall]:
    calls = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                calls.append(LabeledCall(**json.loads(line)))
    return calls


def run_eval(calls: list[LabeledCall], catalog: dict) -> dict:
    items = []
    n_correct = 0
    for call in calls:
        result = validate_call(call.tool, call.arguments, catalog)
        matched = result.valid == call.expect_valid
        n_correct += matched
        items.append({
            "id": call.id,
            "tool": call.tool,
            "expect_valid": call.expect_valid,
            "actual_valid": result.valid,
            "matched": matched,
            "errors": result.errors,
        })
    n = len(calls)
    return {
        "n_calls": n,
        "accuracy": round(n_correct / n, 4) if n else 0.0,
        "items": items,
    }
