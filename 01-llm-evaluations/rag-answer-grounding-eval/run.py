#!/usr/bin/env python3
import json
from pathlib import Path

from grounding_eval import evaluate

HERE = Path(__file__).parent
items = [json.loads(line) for line in (HERE / "dataset.jsonl").read_text().splitlines() if line]
result = evaluate(items)
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results/results.json").write_text(json.dumps(result, indent=2) + "\n")
print(f"grounded {result['grounded_rate']:.1%} | accuracy {result['accuracy']:.1%}")
