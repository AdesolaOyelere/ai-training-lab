import json
from pathlib import Path

import pytest
from retrieval_eval import depth_bucket, evaluate, grade_response

HERE = Path(__file__).resolve().parent.parent


def test_depth_boundaries():
    assert depth_bucket(0) == "early"
    assert depth_bucket(1 / 3) == "middle"
    assert depth_bucket(2 / 3) == "late"
    assert depth_bucket(1) == "late"


def test_invalid_depth_rejected():
    with pytest.raises(ValueError):
        depth_bucket(1.01)


def test_answer_normalization():
    assert grade_response("Answer:  Blue Key. ", "blue key") is True
    assert grade_response("Answer: blue keys", "blue key") is False


def test_committed_results():
    items = [json.loads(line) for line in (HERE / "dataset.jsonl").read_text().splitlines()]
    result = evaluate(items)
    assert result["accuracy"] == round(4 / 6, 4)
    assert result["by_depth"]["early"]["accuracy"] == 1.0
    assert result["by_depth"]["middle"]["accuracy"] == 0.5
    assert json.loads((HERE / "results/results.json").read_text()) == result
