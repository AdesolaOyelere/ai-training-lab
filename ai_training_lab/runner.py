"""Manifest-driven orchestration for reproducible evaluation bundles."""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import tempfile
from pathlib import Path

from ai_training_lab.agreement import evaluate_annotation_file
from ai_training_lab.dataio import write_json_atomic
from ai_training_lab.injection import scan_injection_file
from ai_training_lab.pairwise import evaluate_judgement_file
from ai_training_lab.tool_eval import evaluate_tool_file

_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}\Z")
_COMMON_KEYS = {"id", "type", "input", "minimums", "maximums"}
_TYPE_KEYS = {
    "tool_calls": {"catalog"},
    "pairwise": {"a_name", "b_name"},
    "agreement": set(),
    "injection": {"threshold", "max_text_chars"},
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _resolve_path(base: Path, value: object, field: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty path string")
    path = Path(value)
    return path if path.is_absolute() else base / path


def _load_manifest(path: Path) -> dict:
    try:
        manifest = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc.msg}") from exc
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    unknown = set(manifest) - {"schema_version", "name", "checks"}
    if unknown:
        raise ValueError(f"manifest has unknown field(s): {', '.join(sorted(unknown))}")
    if manifest.get("schema_version") != 1 or isinstance(manifest.get("schema_version"), bool):
        raise ValueError("manifest schema_version must be 1")
    if not isinstance(manifest.get("name"), str) or not manifest["name"].strip():
        raise ValueError("manifest name must be a non-empty string")
    if not isinstance(manifest.get("checks"), list) or not manifest["checks"]:
        raise ValueError("manifest checks must be a non-empty list")
    return manifest


def _validate_check(check: object, index: int, seen_ids: set[str]) -> dict:
    if not isinstance(check, dict):
        raise ValueError(f"check {index}: expected object")
    check_id, check_type = check.get("id"), check.get("type")
    if not isinstance(check_id, str) or not _ID.fullmatch(check_id) or check_id == "summary":
        raise ValueError(f"check {index}: id must be a safe 1-64 character filename stem")
    if check_id in seen_ids:
        raise ValueError(f"check {index}: duplicate id {check_id!r}")
    seen_ids.add(check_id)
    if check_type not in _TYPE_KEYS:
        raise ValueError(f"check {index}: unsupported type {check_type!r}")
    unknown = set(check) - _COMMON_KEYS - _TYPE_KEYS[check_type]
    if unknown:
        raise ValueError(f"check {index}: unknown field(s): {', '.join(sorted(unknown))}")
    if check_type == "injection":
        for field, default in (("threshold", 1), ("max_text_chars", 100_000)):
            value = check.get(field, default)
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                raise ValueError(f"check {index}: {field} must be a positive integer")
    for bound in ("minimums", "maximums"):
        values = check.get(bound, {})
        if not isinstance(values, dict):
            raise ValueError(f"check {index}: {bound} must be an object")
        for metric, value in values.items():
            valid_metric = isinstance(metric, str) and bool(metric)
            valid_value = (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
            )
            if not valid_metric or not valid_value:
                raise ValueError(f"check {index}: {bound} must map metric paths to numbers")
    return check


def _metric(report: dict, path: str, check_id: str) -> object:
    value: object = report
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise ValueError(f"check {check_id}: metric path {path!r} does not exist")
        value = value[part]
    return value


def _assertions(report: dict, check: dict) -> list[dict]:
    assertions = []
    for bound, operator in (("minimums", ">="), ("maximums", "<=")):
        for metric, expected in sorted(check.get(bound, {}).items()):
            actual = _metric(report, metric, check["id"])
            numeric = isinstance(actual, (int, float)) and not isinstance(actual, bool)
            passed = numeric and (actual >= expected if operator == ">=" else actual <= expected)
            assertions.append({
                "metric": metric,
                "operator": operator,
                "expected": expected,
                "actual": actual,
                "passed": passed,
            })
    return assertions


def _execute(check: dict, base: Path) -> tuple[dict, dict[str, str]]:
    input_path = _resolve_path(base, check.get("input"), f"check {check['id']}: input")
    provenance = {str(input_path): _sha256(input_path)}
    if check["type"] == "tool_calls":
        catalog_path = _resolve_path(base, check.get("catalog"), f"check {check['id']}: catalog")
        provenance[str(catalog_path)] = _sha256(catalog_path)
        return evaluate_tool_file(catalog_path, input_path), provenance
    if check["type"] == "pairwise":
        return evaluate_judgement_file(
            input_path,
            a_name=check.get("a_name", "a"),
            b_name=check.get("b_name", "b"),
        ), provenance
    if check["type"] == "agreement":
        return evaluate_annotation_file(input_path), provenance
    return scan_injection_file(
        input_path,
        threshold=check.get("threshold", 1),
        max_text_chars=check.get("max_text_chars", 100_000),
    ), provenance


def run_evaluation(manifest_path: Path, output_dir: Path) -> dict:
    """Run every manifest check and atomically publish a report directory."""
    manifest = _load_manifest(manifest_path)
    if output_dir.exists():
        raise ValueError(f"output directory already exists: {output_dir}")
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=f".{output_dir.name}.", dir=output_dir.parent))
    try:
        checks = []
        seen_ids: set[str] = set()
        for index, raw_check in enumerate(manifest["checks"], 1):
            check = _validate_check(raw_check, index, seen_ids)
            report, inputs = _execute(check, manifest_path.parent)
            assertions = _assertions(report, check)
            passed = all(assertion["passed"] for assertion in assertions)
            write_json_atomic(temporary / f"{check['id']}.json", report)
            checks.append({
                "id": check["id"],
                "type": check["type"],
                "passed": passed,
                "assertions": assertions,
                "report": f"{check['id']}.json",
                "inputs_sha256": dict(sorted(inputs.items())),
            })
        summary = {
            "schema_version": 1,
            "name": manifest["name"],
            "passed": all(check["passed"] for check in checks),
            "check_count": len(checks),
            "failed_checks": [check["id"] for check in checks if not check["passed"]],
            "manifest_sha256": _sha256(manifest_path),
            "checks": checks,
        }
        write_json_atomic(temporary / "summary.json", summary)
        os.replace(temporary, output_dir)
        return summary
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
