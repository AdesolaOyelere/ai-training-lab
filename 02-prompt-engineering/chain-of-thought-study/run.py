#!/usr/bin/env python3
"""Run the committed paired chain-of-thought study."""
import json
from pathlib import Path

from cot_study import evaluate

HERE = Path(__file__).resolve().parent


def main() -> int:
    items = [
        json.loads(line)
        for line in (HERE / "dataset.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    result = evaluate(items)
    output = HERE / "results" / "results.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"direct {result['direct_accuracy']:.1%} | CoT {result['cot_accuracy']:.1%} | "
        f"delta {result['accuracy_delta']:+.1%} | extra tokens/item {result['extra_tokens_per_item']:.2f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
