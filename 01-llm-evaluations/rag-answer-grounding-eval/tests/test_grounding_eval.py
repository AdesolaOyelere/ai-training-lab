import json
from pathlib import Path

from grounding_eval import evaluate, score_answer

HERE = Path(__file__).resolve().parent.parent


def test_valid_citation_and_support():
    result = score_answer("Mars is red. [x]", [{"id": "x", "text": "Mars is red."}])
    assert result["grounded"] is True


def test_unknown_citation_fails():
    result = score_answer("Mars is red. [y]", [{"id": "x", "text": "Mars is red."}])
    assert result["reason"] == "invalid_citation"


def test_committed_results():
    items = [json.loads(line) for line in (HERE / "dataset.jsonl").read_text().splitlines()]
    result = evaluate(items)
    assert result["accuracy"] == 1.0
    assert json.loads((HERE / "results/results.json").read_text()) == result
