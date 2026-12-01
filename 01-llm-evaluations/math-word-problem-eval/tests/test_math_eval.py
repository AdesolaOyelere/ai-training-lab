import json
from pathlib import Path

from math_eval import evaluate, grade_response

HERE = Path(__file__).resolve().parent.parent


def test_equivalent_fraction_final_answer():
    assert grade_response("Answer: 0.5", "1/2")["final_correct"] is True


def test_wrong_step_blocks_fully_correct():
    result = grade_response("2 + 2 = 5\nAnswer: 4", "4")
    assert result["final_correct"] is True
    assert result["fully_correct"] is False


def test_no_steps_can_still_have_correct_final():
    result = grade_response("Answer: 7", "7")
    assert result["step_accuracy"] is None
    assert result["fully_correct"] is True


def test_committed_results():
    items = [json.loads(line) for line in (HERE / "dataset.jsonl").read_text().splitlines()]
    result = evaluate(items)
    assert result["final_answer_accuracy"] == 0.75
    assert result["fully_correct_rate"] == 0.5
    assert json.loads((HERE / "results/results.json").read_text()) == result
