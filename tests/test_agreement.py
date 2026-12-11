import json

import pytest

from ai_training_lab.agreement import evaluate_annotations
from ai_training_lab.cli import main

BALANCED = [
    {"item": "i1", "annotator": "a", "label": "yes"},
    {"item": "i1", "annotator": "b", "label": "yes"},
    {"item": "i1", "annotator": "c", "label": "yes"},
    {"item": "i2", "annotator": "a", "label": "yes"},
    {"item": "i2", "annotator": "b", "label": "no"},
    {"item": "i2", "annotator": "c", "label": "no"},
    {"item": "i3", "annotator": "a", "label": "no"},
    {"item": "i3", "annotator": "b", "label": "no"},
    {"item": "i3", "annotator": "c", "label": "no"},
]


def test_agreement_reports_pairwise_and_fleiss_metrics():
    report = evaluate_annotations(BALANCED)
    assert report["records"] == 9
    assert report["items"] == 3
    assert report["ratings_per_item"] == {"3": 3}
    assert report["mean_percent_agreement"] == 0.7778
    assert report["mean_pairwise_cohens_kappa"] == 0.6
    assert report["fleiss_kappa"] == 0.55
    assert len(report["pairwise"]) == 3


def test_agreement_rejects_bad_and_duplicate_annotations():
    with pytest.raises(ValueError, match="label must be"):
        evaluate_annotations([{"item": "i", "annotator": "a", "label": ""}])
    duplicate = {"item": "i", "annotator": "a", "label": "yes"}
    with pytest.raises(ValueError, match="duplicate annotation"):
        evaluate_annotations([duplicate, duplicate])


def test_unbalanced_annotations_do_not_claim_fleiss_kappa():
    report = evaluate_annotations(BALANCED[:-1])
    assert report["ratings_per_item"] == {"2": 1, "3": 2}
    assert report["fleiss_kappa"] is None


def test_agreement_command_writes_atomic_report(tmp_path, capsys):
    input_path = tmp_path / "annotations.jsonl"
    output = tmp_path / "nested" / "report.json"
    input_path.write_text("".join(json.dumps(row) + "\n" for row in BALANCED), encoding="utf-8")
    assert main(["agreement", str(input_path), "--output", str(output)]) == 0
    assert json.loads(output.read_text(encoding="utf-8"))["fleiss_kappa"] == 0.55
    assert json.loads(capsys.readouterr().out)["items"] == 3
