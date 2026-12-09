"""Provider-agnostic evaluation of recorded tool calls."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from ai_training_lab.dataio import iter_jsonl, write_json_atomic

_TYPES: dict[str, tuple[type, ...]] = {
    "str": (str,),
    "int": (int,),
    "number": (int, float),
    "bool": (bool,),
    "list": (list,),
    "object": (dict,),
}


def validate_catalog(catalog: object) -> dict[str, dict]:
    if not isinstance(catalog, dict) or not catalog:
        raise ValueError("catalog must be a non-empty object keyed by tool name")
    for tool, spec in catalog.items():
        if not isinstance(tool, str) or not tool or not isinstance(spec, dict):
            raise ValueError("catalog tool names must be non-empty strings with object specifications")
        required, optional, types = spec.get("required", []), spec.get("optional", []), spec.get("types", {})
        if not isinstance(required, list) or not all(isinstance(name, str) and name for name in required):
            raise ValueError(f"catalog {tool}: required must be a list of field names")
        if not isinstance(optional, list) or not all(isinstance(name, str) and name for name in optional):
            raise ValueError(f"catalog {tool}: optional must be a list of field names")
        if len(set(required)) != len(required) or len(set(optional)) != len(optional) or set(required) & set(optional):
            raise ValueError(f"catalog {tool}: required and optional fields must be unique and disjoint")
        allowed = set(required) | set(optional)
        if not isinstance(types, dict) or set(types) != allowed:
            raise ValueError(f"catalog {tool}: types must define every allowed argument exactly once")
        unknown = {name for name in types.values() if name not in _TYPES}
        if unknown:
            raise ValueError(f"catalog {tool}: unknown type(s): {', '.join(sorted(unknown))}")
    return catalog


def validate_call(call: object, catalog: dict[str, dict]) -> list[str]:
    if not isinstance(call, dict):
        return ["call must be an object"]
    tool = call.get("tool")
    if not isinstance(tool, str) or tool not in catalog:
        return [f"unknown tool: {tool!r}"]
    args = call.get("args")
    if not isinstance(args, dict):
        return ["args must be an object"]
    spec = catalog[tool]
    required_fields = spec.get("required", [])
    optional_fields = spec.get("optional", [])
    allowed = set(required_fields) | set(optional_fields)
    errors = []
    for required in required_fields:
        if required not in args:
            errors.append(f"missing required arg: {required}")
    for name, value in args.items():
        if name not in allowed:
            errors.append(f"unexpected arg: {name}")
            continue
        type_name = spec["types"][name]
        if not isinstance(value, _TYPES[type_name]) or (isinstance(value, bool) and type_name in {"int", "number"}):
            errors.append(f"wrong type for {name}: got {type(value).__name__}, want {type_name}")
    return errors


def evaluate_tool_records(records: list[object], catalog: dict[str, dict]) -> dict:
    validate_catalog(catalog)
    results = []
    seen_ids = set()
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict):
            raise ValueError(f"record {index}: expected object")
        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id:
            raise ValueError(f"record {index}: id must be a non-empty string")
        if record_id in seen_ids:
            raise ValueError(f"record {index}: duplicate id {record_id!r}")
        seen_ids.add(record_id)
        expected, actual = record.get("expected_call"), record.get("actual_call")
        gold_errors = validate_call(expected, catalog)
        if gold_errors:
            raise ValueError(f"record {index}: expected_call is invalid: {'; '.join(gold_errors)}")
        actual_errors = validate_call(actual, catalog)
        actual_tool = actual.get("tool") if isinstance(actual, dict) else None
        actual_args = actual.get("args") if isinstance(actual, dict) else None
        tool_correct = actual_tool == expected["tool"]
        args_correct = tool_correct and actual_args == expected["args"]
        valid = not actual_errors
        results.append({
            "id": record_id,
            "valid": valid,
            "tool_correct": tool_correct,
            "args_correct": args_correct,
            "fully_correct": valid and tool_correct and args_correct,
            "errors": actual_errors,
        })
    total = len(results)
    selected = sum(result["tool_correct"] for result in results)
    error_counts = Counter(error.split(":", 1)[0] for result in results for error in result["errors"])
    return {
        "records": total,
        "valid_rate": round(sum(result["valid"] for result in results) / total, 4) if total else 0.0,
        "tool_selection_accuracy": round(selected / total, 4) if total else 0.0,
        "full_pass_rate": round(sum(result["fully_correct"] for result in results) / total, 4) if total else 0.0,
        "arg_match_given_correct_tool": (
            round(sum(result["args_correct"] for result in results) / selected, 4) if selected else None
        ),
        "error_counts": dict(sorted(error_counts.items())),
        "results": results,
    }


def evaluate_tool_file(catalog_path: Path, records_path: Path, output_path: Path | None = None) -> dict:
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{catalog_path}: invalid JSON: {exc.msg}") from exc
    records = [record for _, record in iter_jsonl(records_path)]
    report = evaluate_tool_records(records, validate_catalog(catalog))
    if output_path:
        write_json_atomic(output_path, report)
    return report
