import json

from ai_training_lab.cli import _find_source_root, decontaminate, main, validate_jsonl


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


def test_decontamination_flags_overlap():
    train = [{"id": "t1", "text": "alpha beta gamma delta"}, {"id": "t2", "text": "unrelated words"}]
    evaluation = [{"id": "e1", "text": "alpha beta gamma delta"}]
    result = decontaminate(train, evaluation, size=2, threshold=0.5)
    assert result["n_contaminated"] == 1
    assert result["items"][0]["matched_eval_ids"] == ["e1"]


def test_decontaminate_command_writes_json(tmp_path):
    train = tmp_path / "train.jsonl"
    evaluation = tmp_path / "eval.jsonl"
    output = tmp_path / "result.json"
    train.write_text('{"id":"t","text":"one two three"}\n', encoding="utf-8")
    evaluation.write_text('{"id":"e","text":"one two three"}\n', encoding="utf-8")
    assert main(["decontaminate", str(train), str(evaluation), "--shingle-size", "2", "--output", str(output)]) == 0
    assert json.loads(output.read_text())["n_contaminated"] == 1


def test_source_checkout_is_found_from_nested_directory(monkeypatch, tmp_path):
    root = tmp_path / "checkout"
    nested = root / "some" / "project"
    nested.mkdir(parents=True)
    scripts = root / "scripts"
    scripts.mkdir()
    (scripts / "test_all.py").write_text("", encoding="utf-8")
    monkeypatch.chdir(nested)
    assert _find_source_root() == root
