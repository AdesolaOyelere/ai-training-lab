import json
from pathlib import Path

import pytest

from ai_training_lab.cli import (
    _find_source_root,
    _write_json_atomic,
    decontaminate,
    main,
    validate_jsonl,
    validate_jsonl_report,
)


def test_validate_jsonl_reports_schema_and_duplicate_issues(tmp_path):
    path = tmp_path / "data.jsonl"
    path.write_text('{"id": 1, "text": "ok"}\n{"id": 1}\n', encoding="utf-8")
    issues = validate_jsonl(path, ["id", "text"], {"id": "int"}, "id")
    assert any("missing_field: text" in issue for issue in issues)
    assert any("duplicate_key" in issue for issue in issues)


def test_validate_command_exit_codes(tmp_path):
    good = tmp_path / "good.jsonl"
    good.write_text('{"id": "a"}\n', encoding="utf-8")
    assert main(["validate", str(good), "--require", "id", "--types", "id:str"]) == 0
    assert main(["validate", str(good), "--types", "id:int"]) == 1


def test_validator_streams_and_bounds_diagnostics(tmp_path, monkeypatch):
    path = tmp_path / "large.jsonl"
    path.write_text("\n".join(["{}"] * 100) + "\n\n", encoding="utf-8")

    def forbid_read_text(*_args, **_kwargs):
        raise AssertionError("validator must stream instead of calling read_text")

    monkeypatch.setattr(Path, "read_text", forbid_read_text)
    report = validate_jsonl_report(path, ["id"], {}, None, allow_blank=False, max_issues=3)
    assert report.records == 100
    assert report.lines == 101
    assert report.total_issues == 101
    assert len(report.issues) == 3


def test_validator_json_output_is_machine_readable_and_truncated(tmp_path, capsys):
    path = tmp_path / "bad.jsonl"
    path.write_text("{}\n{}\n", encoding="utf-8")
    assert main(["validate", str(path), "--require", "id", "--max-show", "1", "--format", "json"]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["total_issues"] == 2
    assert result["issues_truncated"] is True
    assert len(result["issues"]) == 1


def test_decontamination_flags_overlap():
    train = [{"id": "t1", "text": "alpha beta gamma delta"}, {"id": "t2", "text": "unrelated words"}]
    evaluation = [{"id": "e1", "text": "alpha beta gamma delta"}]
    result = decontaminate(train, evaluation, size=2, threshold=0.5)
    assert result["n_contaminated"] == 1
    assert result["items"][0]["matched_eval_ids"] == ["e1"]


def test_decontamination_rejects_bad_schema_and_duplicate_ids():
    with pytest.raises(ValueError, match="text must be"):
        decontaminate([{"id": "t1"}], [], size=2, threshold=0.5)
    with pytest.raises(ValueError, match="duplicate id"):
        decontaminate(
            [{"id": "t1", "text": "one"}, {"id": "t1", "text": "two"}],
            [],
            size=2,
            threshold=0.5,
        )
    with pytest.raises(ValueError, match="threshold"):
        decontaminate([], [], size=2, threshold=1.1)


def test_decontaminate_command_writes_json(tmp_path):
    train = tmp_path / "train.jsonl"
    evaluation = tmp_path / "eval.jsonl"
    output = tmp_path / "nested" / "result.json"
    train.write_text('{"id":"t","text":"one two three"}\n', encoding="utf-8")
    evaluation.write_text('{"id":"e","text":"one two three"}\n', encoding="utf-8")
    assert main(["decontaminate", str(train), str(evaluation), "--shingle-size", "2", "--output", str(output)]) == 0
    assert json.loads(output.read_text())["n_contaminated"] == 1


def test_atomic_writer_preserves_existing_output_on_replace_failure(tmp_path, monkeypatch):
    output = tmp_path / "result.json"
    output.write_text('{"old": true}\n', encoding="utf-8")

    def fail_replace(*_args):
        raise OSError("simulated replacement failure")

    monkeypatch.setattr("ai_training_lab.dataio.os.replace", fail_replace)
    with pytest.raises(OSError, match="simulated"):
        _write_json_atomic(output, '{"new": true}\n')
    assert output.read_text(encoding="utf-8") == '{"old": true}\n'
    assert list(tmp_path.glob(".result.json.*")) == []


def test_source_checkout_is_found_from_nested_directory(monkeypatch, tmp_path):
    root = tmp_path / "checkout"
    nested = root / "some" / "project"
    nested.mkdir(parents=True)
    scripts = root / "scripts"
    scripts.mkdir()
    (scripts / "test_all.py").write_text("", encoding="utf-8")
    monkeypatch.chdir(nested)
    assert _find_source_root() == root
