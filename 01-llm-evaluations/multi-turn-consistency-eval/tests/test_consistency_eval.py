import json
from pathlib import Path

from consistency_eval import evaluate, extract_facts, score_conversation

HERE = Path(__file__).resolve().parent.parent


def test_extracts_fact():
    assert extract_facts("The venue is in York.") == [("the venue", "is", "in york")]


def test_detects_changed_value():
    result = score_conversation(
        [
            {"role": "assistant", "content": "The venue is York."},
            {"role": "assistant", "content": "The venue is Leeds."},
        ]
    )
    assert result["consistent"] is False
    assert result["contradictions"][0]["prior_turn"] == 0


def test_ignores_user_facts():
    result = score_conversation(
        [{"role": "user", "content": "The venue is York."}, {"role": "assistant", "content": "The venue is Leeds."}]
    )
    assert result["consistent"] is True


def test_committed_results():
    result = evaluate(json.loads((HERE / "dataset.json").read_text()))
    assert result["accuracy"] == 1.0
    assert json.loads((HERE / "results/results.json").read_text()) == result
