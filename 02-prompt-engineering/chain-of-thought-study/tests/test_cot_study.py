import json
from pathlib import Path

from cot_study import evaluate, normalize_answer, score_item, token_count

HERE = Path(__file__).resolve().parent.parent


def test_normalize_prefers_labeled_final_answer():
    assert normalize_answer("First I guessed 10. Final answer: 12.") == "12"


def test_token_count_is_deterministic():
    assert token_count("Two words!") == 3


def test_paired_outcome_categories():
    base = {"expected_answer": "4", "direct_response": "Answer: 3", "cot_response": "Answer: 4"}
    assert score_item(base)["outcome"] == "cot_only"
    base |= {"direct_response": "Answer: 4", "cot_response": "Answer: 3"}
    assert score_item(base)["outcome"] == "direct_only"


def test_empty_dataset():
    assert evaluate([])["items"] == 0
    assert evaluate([])["per_item"] == []


def test_committed_results_match_evaluation():
    items = [json.loads(line) for line in (HERE / "dataset.jsonl").read_text().splitlines()]
    result = evaluate(items)
    assert result["direct_accuracy"] == round(4 / 6, 4)
    assert result["cot_accuracy"] == round(5 / 6, 4)
    assert result["cot_only_wins"] == 2
    assert result["direct_only_wins"] == 1
    assert result["extra_tokens_per_item"] > 0
    assert json.loads((HERE / "results/results.json").read_text()) == result
