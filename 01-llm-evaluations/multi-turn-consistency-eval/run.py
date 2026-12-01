#!/usr/bin/env python3
import json
from pathlib import Path

from consistency_eval import evaluate

HERE = Path(__file__).parent
items = json.loads((HERE / "dataset.json").read_text())
result = evaluate(items)
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results/results.json").write_text(json.dumps(result, indent=2) + "\n")
print(f"{result['items']} conversations | accuracy {result['accuracy']:.1%}")
