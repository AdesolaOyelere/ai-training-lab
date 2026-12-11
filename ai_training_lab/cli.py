"""Unified command-line interface for the repository's flagship utilities."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from ai_training_lab import __version__
from ai_training_lab.agreement import evaluate_annotation_file
from ai_training_lab.dataio import write_json_atomic as _write_json_atomic
from ai_training_lab.injection import scan_injection_file
from ai_training_lab.pairwise import evaluate_judgement_file
from ai_training_lab.runner import run_evaluation
from ai_training_lab.sft import SFTPreparer, prepare_sft_file
from ai_training_lab.splitting import parse_ratios, split_jsonl_file
from ai_training_lab.tool_eval import evaluate_tool_file

_WORD = re.compile(r"[a-z0-9]+")
_TYPE_ALIASES = {
    "str": str,
    "string": str,
    "int": int,
    "number": (int, float),
    "bool": bool,
    "list": list,
    "array": list,
    "object": dict,
    "dict": dict,
}


@dataclass(frozen=True)
class ValidationReport:
    records: int
    lines: int
    total_issues: int
    issues: list[str]


def _csv(value: str | None) -> list[str]:
    return [part.strip() for part in (value or "").split(",") if part.strip()]


def _type_spec(value: str | None) -> dict[str, str]:
    result = {}
    for part in _csv(value):
        if ":" not in part:
            raise ValueError(f"invalid type constraint {part!r}; expected field:type")
        field, name = part.split(":", 1)
        field, name = field.strip(), name.strip()
        if not field or name not in _TYPE_ALIASES:
            raise ValueError(f"invalid type constraint {part!r}")
        result[field] = name
    return result


def validate_jsonl_report(
    path: Path,
    required: list[str],
    types: dict[str, str],
    unique: str | None,
    *,
    allow_blank: bool = True,
    max_issues: int | None = None,
) -> ValidationReport:
    """Stream a JSONL file and return bounded diagnostics plus complete counts."""
    unknown = sorted(set(types.values()) - set(_TYPE_ALIASES))
    if unknown:
        raise ValueError(f"unknown type(s): {', '.join(unknown)}")
    if max_issues is not None and max_issues < 0:
        raise ValueError("max_issues must be non-negative")

    issues: list[str] = []
    total_issues = records = lines = 0
    seen: dict[str, int] = {}

    def add_issue(message: str) -> None:
        nonlocal total_issues
        total_issues += 1
        if max_issues is None or len(issues) < max_issues:
            issues.append(message)

    with path.open(encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, 1):
            lines = line_number
            if not line.strip():
                if not allow_blank:
                    add_issue(f"line {line_number}: blank_line: empty line not allowed")
                continue
            records += 1
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                add_issue(f"line {line_number}: invalid_json: {exc.msg}")
                continue
            if not isinstance(record, dict):
                add_issue(f"line {line_number}: not_an_object: got {type(record).__name__}")
                continue
            for field in required:
                if field not in record:
                    add_issue(f"line {line_number}: missing_field: {field}")
                elif record[field] is None or record[field] in ("", [], {}):
                    add_issue(f"line {line_number}: empty_field: {field}")
            for field, type_name in types.items():
                expected = _TYPE_ALIASES[type_name]
                if field in record and (
                    not isinstance(record[field], expected)
                    or (isinstance(record[field], bool) and type_name in {"int", "number"})
                ):
                    add_issue(f"line {line_number}: wrong_type: {field} wants {type_name}")
            if unique and unique in record:
                key = json.dumps(record[unique], sort_keys=True)
                if key in seen:
                    add_issue(f"line {line_number}: duplicate_key: {unique} first seen on line {seen[key]}")
                else:
                    seen[key] = line_number

    return ValidationReport(records, lines, total_issues, issues)


def validate_jsonl(path: Path, required: list[str], types: dict[str, str], unique: str | None) -> list[str]:
    """Compatibility wrapper returning all validation issue strings."""
    return validate_jsonl_report(path, required, types, unique).issues


def _shingles(text: str, size: int) -> set[str]:
    words = _WORD.findall(text.lower())
    if len(words) < size:
        return {" ".join(words)} if words else set()
    return {" ".join(words[index : index + size]) for index in range(len(words) - size + 1)}


def decontaminate(train: list[dict], evaluation: list[dict], size: int, threshold: float) -> dict:
    if size < 1:
        raise ValueError("shingle size must be positive")
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")
    _validate_dataset_items(train, "train")
    _validate_dataset_items(evaluation, "evaluation")

    index: dict[str, set[str]] = defaultdict(set)
    for item in evaluation:
        for shingle in _shingles(item["text"], size):
            index[shingle].add(str(item["id"]))
    results = []
    for item in train:
        shingles = _shingles(item["text"], size)
        hits = [shingle for shingle in shingles if shingle in index]
        matches = sorted({match for shingle in hits for match in index[shingle]})
        score = len(hits) / len(shingles) if shingles else 0.0
        results.append(
            {
                "id": item["id"],
                "contaminated": score >= threshold,
                "overlap_score": round(score, 4),
                "matched_eval_ids": matches,
            }
        )
    contaminated = sum(item["contaminated"] for item in results)
    return {
        "n_train": len(train),
        "n_contaminated": contaminated,
        "contamination_rate": round(contaminated / len(train), 4) if train else 0.0,
        "items": results,
    }


def _validate_dataset_items(items: list[dict], label: str) -> None:
    seen: dict[str, int] = {}
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise ValueError(f"{label} record {index}: expected object")
        item_id = item.get("id")
        text = item.get("text")
        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError(f"{label} record {index}: id must be a non-empty string")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{label} record {index}: text must be a non-empty string")
        if item_id in seen:
            raise ValueError(f"{label} record {index}: duplicate id {item_id!r} first seen at record {seen[item_id]}")
        seen[item_id] = index


def _load_dataset(path: Path, label: str) -> list[dict]:
    items = []
    with path.open(encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{label} line {line_number}: invalid JSON: {exc.msg}") from exc
            items.append(item)
    _validate_dataset_items(items, label)
    return items


def _find_source_root() -> Path | None:
    """Find a source checkout for repository-only commands.

    Editable installs resolve through ``__file__``; wheel installs can still operate
    on a checkout when invoked from that checkout or one of its subdirectories.
    """
    candidates = [Path.cwd(), *Path.cwd().parents, Path(__file__).resolve().parent.parent]
    return next((path for path in candidates if (path / "scripts" / "test_all.py").is_file()), None)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-training-lab")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    validate = commands.add_parser("validate", help="validate a JSONL dataset")
    validate.add_argument("path", type=Path)
    validate.add_argument("--require", help="comma-separated required fields")
    validate.add_argument("--types", help="comma-separated field:type constraints")
    validate.add_argument("--unique", help="field that must be unique")
    validate.add_argument("--no-blank", action="store_true", help="reject blank lines")
    validate.add_argument("--max-show", type=int, default=50, help="maximum diagnostics to retain and print")
    validate.add_argument("--format", choices=("text", "json"), default="text", help="output format")

    decontam = commands.add_parser("decontaminate", help="detect train/eval text overlap")
    decontam.add_argument("train", type=Path)
    decontam.add_argument("evaluation", type=Path)
    decontam.add_argument("--shingle-size", type=int, default=6)
    decontam.add_argument("--threshold", type=float, default=0.5)
    decontam.add_argument("--output", type=Path)

    sft = commands.add_parser("prepare-sft", help="clean prompt/response JSONL into messages JSONL")
    sft.add_argument("input", type=Path)
    sft.add_argument("output", type=Path)
    sft.add_argument("--report", type=Path, help="optional JSON report path")
    sft.add_argument("--prompt-field", default="prompt")
    sft.add_argument("--response-field", default="response")
    sft.add_argument("--system-field", default="system")
    sft.add_argument("--min-prompt-chars", type=int, default=3)
    sft.add_argument("--min-response-chars", type=int, default=1)
    sft.add_argument("--max-prompt-chars", type=int, default=2000)
    sft.add_argument("--max-response-chars", type=int, default=4000)

    split = commands.add_parser("split", help="create stratified leakage-safe JSONL splits")
    split.add_argument("input", type=Path)
    split.add_argument("output_dir", type=Path)
    split.add_argument("--ratios", default="0.6,0.2,0.2", help="train,val,test ratios")
    split.add_argument("--seed", type=int, default=0)
    split.add_argument("--text-field", default="text")
    split.add_argument("--label-field", default="label")

    tool_eval = commands.add_parser("evaluate-tools", help="score recorded tool calls against a catalog")
    tool_eval.add_argument("catalog", type=Path, help="JSON tool catalog")
    tool_eval.add_argument("records", type=Path, help="JSONL expected and actual calls")
    tool_eval.add_argument("--output", type=Path, help="optional JSON report path")

    judge = commands.add_parser("judge-pairs", help="aggregate order-swapped pairwise verdicts")
    judge.add_argument("input", type=Path, help="JSONL recorded verdicts")
    judge.add_argument("--output", type=Path, help="optional JSON report path")
    judge.add_argument("--a-name", default="a", help="name for the first model")
    judge.add_argument("--b-name", default="b", help="name for the second model")

    agreement = commands.add_parser("agreement", help="measure inter-annotator agreement")
    agreement.add_argument("input", type=Path, help="JSONL item, annotator, and label records")
    agreement.add_argument("--output", type=Path, help="optional JSON report path")

    injection = commands.add_parser("detect-injections", help="scan JSONL text for prompt-injection signals")
    injection.add_argument("input", type=Path, help="JSONL id/text records, optionally labeled")
    injection.add_argument("--output", type=Path, help="optional JSON report path")
    injection.add_argument("--threshold", type=int, default=1, help="signal categories required to flag")
    injection.add_argument("--max-text-chars", type=int, default=100_000)

    run_eval = commands.add_parser("run-eval", help="run a reproducible manifest-driven evaluation suite")
    run_eval.add_argument("manifest", type=Path, help="JSON evaluation manifest")
    run_eval.add_argument("output_dir", type=Path, help="new directory for the report bundle")

    commands.add_parser("test-all", help="run every project test suite in isolation")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            if args.max_show < 0:
                parser.error("--max-show must be non-negative")
            report = validate_jsonl_report(
                args.path,
                _csv(args.require),
                _type_spec(args.types),
                args.unique,
                allow_blank=not args.no_blank,
                max_issues=args.max_show,
            )
            if args.format == "json":
                print(json.dumps({
                    "valid": report.total_issues == 0,
                    "records": report.records,
                    "lines": report.lines,
                    "total_issues": report.total_issues,
                    "issues": report.issues,
                    "issues_truncated": report.total_issues > len(report.issues),
                }, indent=2))
            else:
                for issue in report.issues:
                    print(issue)
                hidden = report.total_issues - len(report.issues)
                if hidden:
                    print(f"... and {hidden} more issue(s)")
                print(
                    f"{'FAIL' if report.total_issues else 'OK'}: {report.records} record(s), "
                    f"{report.total_issues} issue(s)"
                )
            return 1 if report.total_issues else 0
        if args.command == "decontaminate":
            if args.shingle_size < 1 or not 0 <= args.threshold <= 1:
                parser.error("--shingle-size must be positive and --threshold must be between 0 and 1")
            result = decontaminate(
                _load_dataset(args.train, "train"),
                _load_dataset(args.evaluation, "evaluation"),
                args.shingle_size,
                args.threshold,
            )
            payload = json.dumps(result, indent=2) + "\n"
            if args.output:
                _write_json_atomic(args.output, result)
            else:
                print(payload, end="")
            return 0
        if args.command == "prepare-sft":
            preparer = SFTPreparer(
                prompt_field=args.prompt_field,
                response_field=args.response_field,
                system_field=args.system_field,
                min_prompt_chars=args.min_prompt_chars,
                min_response_chars=args.min_response_chars,
                max_prompt_chars=args.max_prompt_chars,
                max_response_chars=args.max_response_chars,
            )
            report = prepare_sft_file(args.input, args.output, preparer)
            if args.report:
                _write_json_atomic(args.report, report)
            print(json.dumps(report, indent=2))
            return 0
        if args.command == "split":
            report = split_jsonl_file(
                args.input,
                args.output_dir,
                parse_ratios(args.ratios),
                args.seed,
                args.text_field,
                args.label_field,
            )
            print(json.dumps(report, indent=2))
            return 0
        if args.command == "evaluate-tools":
            report = evaluate_tool_file(args.catalog, args.records, args.output)
            print(json.dumps(report, indent=2))
            return 0
        if args.command == "judge-pairs":
            report = evaluate_judgement_file(args.input, args.output, args.a_name, args.b_name)
            print(json.dumps(report, indent=2))
            return 0
        if args.command == "agreement":
            report = evaluate_annotation_file(args.input, args.output)
            print(json.dumps(report, indent=2))
            return 0
        if args.command == "detect-injections":
            report = scan_injection_file(args.input, args.output, args.threshold, args.max_text_chars)
            print(json.dumps(report, indent=2))
            return 0
        if args.command == "run-eval":
            report = run_evaluation(args.manifest, args.output_dir)
            print(json.dumps(report, indent=2))
            return 0 if report["passed"] else 1
        root = _find_source_root()
        if root is None:
            print("error: test-all requires an AI Training Lab source checkout", file=sys.stderr)
            return 2
        test_script = root / "scripts" / "test_all.py"
        return subprocess.run([sys.executable, str(test_script)], check=False).returncode
    except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
