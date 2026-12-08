import json

import pytest

from ai_training_lab.cli import main
from ai_training_lab.splitting import parse_ratios, split_records


def _rows():
    return [
        {"text": f"positive {index}", "label": "pos"} for index in range(5)
    ] + [
        {"text": f"negative {index}", "label": "neg"} for index in range(5)
    ] + [{"text": " POSITIVE   0 ", "label": "pos"}]


def test_split_is_deterministic_stratified_and_leakage_safe():
    first, report = split_records(_rows(), seed=7)
    second, _ = split_records(_rows(), seed=7)
    assert first == second
    assert report["total_records"] == 11
    assert report["groups"] == 10
    assert report["duplicate_records"] == 1
    assert report["no_leakage"] is True
    homes = [
        name
        for name, rows in first.items()
        if any(" ".join(row["text"].casefold().split()) == "positive 0" for row in rows)
    ]
    assert len(homes) == 1
    assert set(report["labels"]["train"]) == {"neg", "pos"}


def test_split_rejects_invalid_ratios_schema_and_label_conflicts():
    with pytest.raises(ValueError, match="summing to 1"):
        parse_ratios("0.8,0.3,0")
    with pytest.raises(ValueError, match="text must be"):
        split_records([{"label": "x"}])
    with pytest.raises(ValueError, match="conflicting labels"):
        split_records([{"text": "same", "label": "a"}, {"text": " SAME ", "label": "b"}])


def test_split_cli_writes_three_files_and_report(tmp_path):
    source = tmp_path / "rows.jsonl"
    destination = tmp_path / "splits"
    source.write_text("".join(json.dumps(row) + "\n" for row in _rows()), encoding="utf-8")
    assert main(["split", str(source), str(destination), "--ratios", "0.6,0.2,0.2", "--seed", "9"]) == 0
    report = json.loads((destination / "split-report.json").read_text(encoding="utf-8"))
    assert sum(report["sizes"].values()) == 11
    assert all((destination / f"{name}.jsonl").is_file() for name in ("train", "val", "test"))
    locations = 0
    for name in ("train", "val", "test"):
        records = [json.loads(line) for line in (destination / f"{name}.jsonl").read_text().splitlines()]
        if any("positive" in record["text"].casefold() and "0" in record["text"] for record in records):
            locations += 1
    assert locations == 1
