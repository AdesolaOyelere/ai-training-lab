#!/usr/bin/env python3
import json
from pathlib import Path

from retrieval_eval import evaluate

HERE = Path(__file__).parent
items = [json.loads(line) for line in (HERE / "dataset.jsonl").read_text().splitlines() if line]
result = evaluate(items)
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results/results.json").write_text(json.dumps(result, indent=2) + "\n")
depths = " | ".join(f"{name} {value['accuracy']:.1%}" for name, value in result["by_depth"].items())
print(f"overall {result['accuracy']:.1%} | {depths}")
