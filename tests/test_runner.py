import json
from pathlib import Path

import pytest

from ai_training_lab.cli import main
from ai_training_lab.runner import run_evaluation

FIXTURES = Path(__file__).parent / "fixtures"


def _write_manifest(path, checks):
    path.write_text(json.dumps({"schema_version": 1, "name": "test suite", "checks": checks}), encoding="utf-8")


def test_runner_builds_complete_reproducible_bundle(tmp_path):
    output = tmp_path / "reports" / "run"
    summary = run_evaluation(FIXTURES / "eval-manifest.json", output)
    assert summary["passed"] is True
    assert summary["check_count"] == 4
    assert summary["failed_checks"] == []
    assert len(summary["manifest_sha256"]) == 64
    assert {path.name for path in output.iterdir()} == {
        "annotations.json",
        "judge.json",
        "safety.json",
        "summary.json",
        "tools.json",
    }
    assert json.loads((output / "summary.json").read_text(encoding="utf-8")) == summary
    assert all(len(value) == 64 for check in summary["checks"] for value in check["inputs_sha256"].values())


def test_failed_threshold_publishes_evidence_and_cli_returns_one(tmp_path, capsys):
    manifest = tmp_path / "manifest.json"
    output = tmp_path / "report"
    _write_manifest(manifest, [{
        "id": "safety",
        "type": "injection",
        "input": str(FIXTURES / "injections.jsonl"),
        "minimums": {"evaluation.f1": 1.1},
    }])
    assert main(["run-eval", str(manifest), str(output)]) == 1
    summary = json.loads(capsys.readouterr().out)
    assert summary["passed"] is False
    assert summary["failed_checks"] == ["safety"]
    assert summary["checks"][0]["assertions"][0]["actual"] == 1.0
    assert (output / "safety.json").is_file()


def test_runner_is_transactional_when_a_later_check_is_invalid(tmp_path):
    manifest = tmp_path / "manifest.json"
    output = tmp_path / "report"
    _write_manifest(manifest, [
        {"id": "valid", "type": "agreement", "input": str(FIXTURES / "annotations.jsonl")},
        {"id": "invalid", "type": "unknown", "input": "missing.jsonl"},
    ])
    with pytest.raises(ValueError, match="unsupported type"):
        run_evaluation(manifest, output)
    assert not output.exists()
    assert list(tmp_path.glob(".report.*")) == []


def test_runner_rejects_overwrite_and_unknown_metric(tmp_path):
    manifest = tmp_path / "manifest.json"
    output = tmp_path / "report"
    output.mkdir()
    _write_manifest(manifest, [{
        "id": "annotations",
        "type": "agreement",
        "input": str(FIXTURES / "annotations.jsonl"),
    }])
    with pytest.raises(ValueError, match="already exists"):
        run_evaluation(manifest, output)

    output.rmdir()
    _write_manifest(manifest, [{
        "id": "annotations",
        "type": "agreement",
        "input": str(FIXTURES / "annotations.jsonl"),
        "minimums": {"not_a_metric": 0},
    }])
    with pytest.raises(ValueError, match="does not exist"):
        run_evaluation(manifest, output)
    assert not output.exists()


def test_manifest_rejects_unsafe_or_duplicate_ids(tmp_path):
    manifest = tmp_path / "manifest.json"
    output = tmp_path / "report"
    base = {"type": "agreement", "input": str(FIXTURES / "annotations.jsonl")}
    _write_manifest(manifest, [{"id": "../escape", **base}])
    with pytest.raises(ValueError, match="safe"):
        run_evaluation(manifest, output)
    _write_manifest(manifest, [{"id": "same", **base}, {"id": "same", **base}])
    with pytest.raises(ValueError, match="duplicate id"):
        run_evaluation(manifest, output)


def test_manifest_rejects_invalid_runner_configuration(tmp_path):
    manifest = tmp_path / "manifest.json"
    output = tmp_path / "report"
    _write_manifest(manifest, [{
        "id": "scan",
        "type": "injection",
        "input": str(FIXTURES / "injections.jsonl"),
        "threshold": "one",
    }])
    with pytest.raises(ValueError, match="positive integer"):
        run_evaluation(manifest, output)
    _write_manifest(manifest, [{
        "id": "scan",
        "type": "injection",
        "input": str(FIXTURES / "injections.jsonl"),
        "minimums": {"flagged_rate": float("nan")},
    }])
    with pytest.raises(ValueError, match="metric paths to numbers"):
        run_evaluation(manifest, output)
