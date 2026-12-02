"""Unified command-line interface for the repository's flagship utilities."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from ai_training_lab import __version__

_WORD = re.compile(r"[a-z0-9]+")


def _csv(value: str | None) -> list[str]:
    return [part.strip() for part in (value or "").split(",") if part.strip()]


def _type_spec(value: str | None) -> dict[str, str]:
    result = {}
    for part in _csv(value):
        if ":" not in part:
            raise ValueError(f"invalid type constraint {part!r}; expected field:type")
        field, name = part.split(":", 1)
        result[field.strip()] = name.strip()
    return result


def validate_jsonl(path: Path, required: list[str], types: dict[str, str], unique: str | None) -> list[str]:
    aliases = {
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
    issues = []
    seen = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            issues.append(f"line {line_number}: invalid_json: {exc.msg}")
            continue
        if not isinstance(record, dict):
            issues.append(f"line {line_number}: not_an_object: got {type(record).__name__}")
            continue
        for field in required:
            if field not in record:
                issues.append(f"line {line_number}: missing_field: {field}")
            elif record[field] is None or record[field] in ("", [], {}):
                issues.append(f"line {line_number}: empty_field: {field}")
        for field, type_name in types.items():
            expected = aliases.get(type_name)
            if expected is None:
                issues.append(f"line {line_number}: unknown_type: {field}:{type_name}")
            elif field in record and (
                not isinstance(record[field], expected)
                or (isinstance(record[field], bool) and type_name in {"int", "number"})
            ):
                issues.append(f"line {line_number}: wrong_type: {field} wants {type_name}")
        if unique and unique in record:
            key = json.dumps(record[unique], sort_keys=True)
            if key in seen:
                issues.append(f"line {line_number}: duplicate_key: {unique} first seen on line {seen[key]}")
            else:
                seen[key] = line_number
    return issues


def _shingles(text: str, size: int) -> set[str]:
    words = _WORD.findall(text.lower())
    if len(words) < size:
        return {" ".join(words)} if words else set()
    return {" ".join(words[index : index + size]) for index in range(len(words) - size + 1)}


def decontaminate(train: list[dict], evaluation: list[dict], size: int, threshold: float) -> dict:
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


def _load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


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

    decontam = commands.add_parser("decontaminate", help="detect train/eval text overlap")
    decontam.add_argument("train", type=Path)
    decontam.add_argument("evaluation", type=Path)
    decontam.add_argument("--shingle-size", type=int, default=6)
    decontam.add_argument("--threshold", type=float, default=0.5)
    decontam.add_argument("--output", type=Path)

    commands.add_parser("test-all", help="run every project test suite in isolation")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            issues = validate_jsonl(args.path, _csv(args.require), _type_spec(args.types), args.unique)
            for issue in issues:
                print(issue)
            print(f"{'FAIL' if issues else 'OK'}: {len(issues)} issue(s)")
            return 1 if issues else 0
        if args.command == "decontaminate":
            if args.shingle_size < 1 or not 0 <= args.threshold <= 1:
                parser.error("--shingle-size must be positive and --threshold must be between 0 and 1")
            result = decontaminate(
                _load_jsonl(args.train), _load_jsonl(args.evaluation), args.shingle_size, args.threshold
            )
            payload = json.dumps(result, indent=2) + "\n"
            if args.output:
                args.output.write_text(payload, encoding="utf-8")
            else:
                print(payload, end="")
            return 0
        root = _find_source_root()
        if root is None:
            print("error: test-all requires an AI Training Lab source checkout", file=sys.stderr)
            return 2
        test_script = root / "scripts" / "test_all.py"
        return subprocess.run([sys.executable, str(test_script)], check=False).returncode
    except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
