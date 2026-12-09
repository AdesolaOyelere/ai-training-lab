import json

import pytest

from ai_training_lab.cli import main
from ai_training_lab.pairwise import evaluate_judgements


def test_order_swap_aggregation_exposes_position_bias():
    records = [
        {"id": "a", "order1_verdict": "A", "order2_verdict": "B"},
        {"id": "b", "order1_verdict": "B", "order2_verdict": "A"},
        {"id": "position", "order1_verdict": "A", "order2_verdict": "A"},
        {"id": "tie", "order1_verdict": "tie", "order2_verdict": "tie"},
        {"id": "mixed", "order1_verdict": "A", "order2_verdict": "tie"},
    ]
    report = evaluate_judgements(records, "alpha", "beta")
    assert report["a_win_rate"] == 0.2
    assert report["b_win_rate"] == 0.2
    assert report["tie_rate"] == 0.6
    assert report["consistent_rate"] == 0.6
    assert report["position_bias_rate"] == 0.2
    assert report["results"][2]["position_bias"] is True


def test_judgement_validation_rejects_bad_inputs():
    with pytest.raises(ValueError, match="different"):
        evaluate_judgements([], "same", "same")
    with pytest.raises(ValueError, match="non-empty"):
        evaluate_judgements([], 1, "b")
    with pytest.raises(ValueError, match="verdicts"):
        evaluate_judgements([{"id": "x", "order1_verdict": "A", "order2_verdict": "maybe"}])
    duplicate = {"id": "x", "order1_verdict": "tie", "order2_verdict": "tie"}
    with pytest.raises(ValueError, match="duplicate id"):
        evaluate_judgements([duplicate, duplicate])


def test_judge_pairs_command_writes_report(tmp_path, capsys):
    input_path = tmp_path / "verdicts.jsonl"
    output = tmp_path / "nested" / "report.json"
    input_path.write_text('{"id":"x","order1_verdict":"A","order2_verdict":"B"}\n', encoding="utf-8")
    assert main([
        "judge-pairs",
        str(input_path),
        "--output",
        str(output),
        "--a-name",
        "alpha",
        "--b-name",
        "beta",
    ]) == 0
    assert json.loads(output.read_text(encoding="utf-8"))["a_win_rate"] == 1.0
    assert json.loads(capsys.readouterr().out)["consistent_rate"] == 1.0
