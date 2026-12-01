#!/usr/bin/env python3
"""Run the claim-level faithfulness evaluation on the committed dataset."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from faithfulness_eval import evaluate

HERE = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "dataset.jsonl")
    parser.add_argument("--output", type=Path, default=HERE / "results" / "results.json")
    parser.add_argument("--threshold", type=float, default=0.75)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    items = [json.loads(line) for line in args.input.read_text(encoding="utf-8").splitlines() if line.strip()]
    metrics = evaluate(items, args.threshold)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(
        f"{metrics['claims']} claims | faithfulness {metrics['faithfulness']:.1%} | "
        f"hallucination F1 {metrics['hallucination_f1']:.1%}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
