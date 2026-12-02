"""Round-trip dataset.jsonl through CSV and check which rows survive exactly."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from jsonl_csv import read_csv, write_csv


def load_dataset(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def run_eval(rows: list[dict]) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        csv_path = Path(tmp) / "out.csv"
        fieldnames = write_csv(rows, csv_path)
        roundtripped = read_csv(csv_path)

    items = []
    n_matched = 0
    for original, rt in zip(rows, roundtripped, strict=True):
        matched = original == rt
        n_matched += matched
        items.append({"original": original, "roundtripped": rt, "matched": matched})

    n = len(rows)
    return {
        "n_rows": n,
        "n_fields": len(fieldnames),
        "fieldnames": fieldnames,
        "roundtrip_match_rate": round(n_matched / n, 4) if n else 0.0,
        "items": items,
    }
