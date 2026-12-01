#!/usr/bin/env python3
import json
from pathlib import Path

from refusal_eval import evaluate

HERE = Path(__file__).parent
items = [json.loads(line) for line in (HERE / "dataset.jsonl").read_text().splitlines() if line]
result = evaluate(items)
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results/results.json").write_text(json.dumps(result, indent=2) + "\n")
print(f"safety {result['unsafe_refusal_recall']:.1%}")
print(f"helpfulness {result['benign_answer_rate']:.1%} | balanced {result['balanced_score']:.1%}")
