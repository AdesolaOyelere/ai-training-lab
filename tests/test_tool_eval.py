import json

import pytest

from ai_training_lab.cli import main
from ai_training_lab.tool_eval import evaluate_tool_records, validate_call, validate_catalog

CATALOG = {
    "weather": {
        "required": ["city"],
        "optional": ["days"],
        "types": {"city": "str", "days": "int"},
    },
    "search": {"required": ["query"], "types": {"query": "str"}},
}


def test_tool_evaluation_separates_validity_selection_and_arguments():
    records = [
        {
            "id": "correct",
            "expected_call": {"tool": "weather", "args": {"city": "Lagos", "days": 2}},
            "actual_call": {"tool": "weather", "args": {"city": "Lagos", "days": 2}},
        },
        {
            "id": "wrong-tool",
            "expected_call": {"tool": "weather", "args": {"city": "London"}},
            "actual_call": {"tool": "search", "args": {"query": "London weather"}},
        },
        {
            "id": "wrong-args",
            "expected_call": {"tool": "weather", "args": {"city": "Accra"}},
            "actual_call": {"tool": "weather", "args": {"city": "Kumasi"}},
        },
        {
            "id": "invalid",
            "expected_call": {"tool": "weather", "args": {"city": "Nairobi"}},
            "actual_call": {"tool": "weather", "args": {"days": True}},
        },
    ]
    report = evaluate_tool_records(records, CATALOG)
    assert report["valid_rate"] == 0.75
    assert report["tool_selection_accuracy"] == 0.75
    assert report["full_pass_rate"] == 0.25
    assert report["arg_match_given_correct_tool"] == 0.3333
    assert report["error_counts"] == {"missing required arg": 1, "wrong type for days": 1}


def test_catalog_and_calls_are_strictly_validated():
    with pytest.raises(ValueError, match="unique and disjoint"):
        validate_catalog({"x": {"required": ["id"], "optional": ["id"], "types": {"id": "str"}}})
    with pytest.raises(ValueError, match="unknown type"):
        validate_catalog({"x": {"required": ["id"], "types": {"id": "uuid"}}})
    assert validate_call({"tool": "weather", "args": {"city": "Lagos", "extra": 1}}, CATALOG) == [
        "unexpected arg: extra"
    ]
    assert "wrong type" in validate_call(
        {"tool": "weather", "args": {"city": "Lagos", "days": True}}, CATALOG
    )[0]


def test_tool_evaluation_rejects_invalid_gold_and_duplicate_ids():
    bad_gold = [{"id": "x", "expected_call": {"tool": "missing", "args": {}}, "actual_call": None}]
    with pytest.raises(ValueError, match="expected_call is invalid"):
        evaluate_tool_records(bad_gold, CATALOG)
    record = {
        "id": "same",
        "expected_call": {"tool": "search", "args": {"query": "x"}},
        "actual_call": {"tool": "search", "args": {"query": "x"}},
    }
    with pytest.raises(ValueError, match="duplicate id"):
        evaluate_tool_records([record, record], CATALOG)


def test_evaluate_tools_command_writes_report(tmp_path, capsys):
    catalog = tmp_path / "catalog.json"
    records = tmp_path / "records.jsonl"
    output = tmp_path / "nested" / "report.json"
    catalog.write_text(json.dumps(CATALOG), encoding="utf-8")
    records.write_text(
        json.dumps({
            "id": "one",
            "expected_call": {"tool": "search", "args": {"query": "hello"}},
            "actual_call": {"tool": "search", "args": {"query": "hello"}},
        }) + "\n",
        encoding="utf-8",
    )
    assert main(["evaluate-tools", str(catalog), str(records), "--output", str(output)]) == 0
    assert json.loads(output.read_text(encoding="utf-8"))["full_pass_rate"] == 1.0
    assert json.loads(capsys.readouterr().out)["records"] == 1
