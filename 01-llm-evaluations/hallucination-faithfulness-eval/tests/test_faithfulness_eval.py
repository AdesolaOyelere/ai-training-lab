import json
from pathlib import Path

import pytest
from faithfulness_eval import evaluate, score_claim, score_response, split_claims

HERE = Path(__file__).resolve().parent.parent


def test_split_claims_handles_sentences_and_lines():
    assert split_claims("One fact. Another fact!\nA third?") == ["One fact.", "Another fact!", "A third?"]


def test_supported_claim_selects_evidence():
    result = score_claim("The rover landed on Mars.", ["The mission began in 2020.", "The rover landed on Mars."])
    assert result == {
        "claim": "The rover landed on Mars.",
        "supported": True,
        "reason": "supported",
        "coverage": 1.0,
        "evidence": "The rover landed on Mars.",
    }


def test_changed_number_is_not_supported_despite_high_overlap():
    result = score_claim("The trial enrolled 51 patients.", ["The trial enrolled 50 patients."])
    assert result["supported"] is False
    assert result["reason"] == "number_mismatch"


def test_changed_negation_is_not_supported():
    result = score_claim("The drug is not approved.", ["The drug is approved."])
    assert result["supported"] is False
    assert result["reason"] == "negation_mismatch"


def test_empty_response_is_vacuously_faithful():
    result = score_response("A source fact.", "")
    assert result["claim_count"] == 0
    assert result["faithfulness"] == 1.0
    assert result["hallucination_rate"] == 0.0


def test_invalid_threshold_rejected():
    with pytest.raises(ValueError, match="threshold"):
        score_claim("claim", ["source"], 1.1)


def test_dataset_metrics_match_committed_results():
    items = [json.loads(line) for line in (HERE / "dataset.jsonl").read_text(encoding="utf-8").splitlines()]
    metrics = evaluate(items)
    assert metrics["items"] == 4
    assert metrics["claims"] == 11
    assert metrics["labeled_claims"] == 11
    assert metrics["hallucination_f1"] > 0.8
    committed = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    assert committed == metrics


def test_bad_label_count_rejected():
    with pytest.raises(ValueError, match="length"):
        evaluate([{"id": "bad", "source": "Fact.", "response": "One. Two.", "expected_supported": [True]}])
