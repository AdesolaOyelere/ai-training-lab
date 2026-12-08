"""Deterministic stratified splitting that keeps normalized duplicates together."""
from __future__ import annotations

import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path

from ai_training_lab.dataio import iter_jsonl, write_json_atomic, write_jsonl_atomic

_WS = re.compile(r"\s+")
_NAMES = ("train", "val", "test")


def parse_ratios(spec: str) -> tuple[float, float, float]:
    try:
        ratios = tuple(float(part.strip()) for part in spec.split(","))
    except ValueError as exc:
        raise ValueError("ratios must be three comma-separated numbers") from exc
    if len(ratios) != 3 or any(value < 0 for value in ratios) or abs(sum(ratios) - 1.0) > 1e-9:
        raise ValueError("ratios must be three non-negative values summing to 1")
    return ratios  # type: ignore[return-value]


def _normalized(text: str) -> str:
    return _WS.sub(" ", text.strip().casefold())


def _group_key(text: str) -> str:
    return hashlib.sha256(_normalized(text).encode()).hexdigest()


def _allocation(size: int, ratios: tuple[float, float, float]) -> tuple[int, int, int]:
    exact = [size * ratio for ratio in ratios]
    counts = [int(value) for value in exact]
    order = sorted(range(3), key=lambda index: (-(exact[index] - counts[index]), index))
    for index in order[: size - sum(counts)]:
        counts[index] += 1
    return counts[0], counts[1], counts[2]


def split_records(
    rows: list[object],
    ratios: tuple[float, float, float] = (0.6, 0.2, 0.2),
    seed: int = 0,
    text_field: str = "text",
    label_field: str = "label",
) -> tuple[dict[str, list[dict]], dict]:
    parse_ratios(",".join(str(value) for value in ratios))
    groups: dict[str, dict] = {}
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"record {index}: expected object")
        text, label = row.get(text_field), row.get(label_field)
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"record {index}: {text_field} must be a non-empty string")
        if not isinstance(label, str) or not label.strip():
            raise ValueError(f"record {index}: {label_field} must be a non-empty string")
        key = _group_key(text)
        if key in groups and groups[key]["label"] != label:
            raise ValueError(f"record {index}: duplicate text has conflicting labels")
        group = groups.setdefault(key, {"label": label, "rows": []})
        group["rows"].append(row)

    by_label: dict[str, list[str]] = defaultdict(list)
    for key, group in groups.items():
        by_label[group["label"]].append(key)

    assignment = {}
    for label, keys in sorted(by_label.items()):
        ordered = sorted(keys, key=lambda key: hashlib.sha256(f"{seed}:{label}:{key}".encode()).hexdigest())
        train_count, val_count, _ = _allocation(len(ordered), ratios)
        for index, key in enumerate(ordered):
            assignment[key] = "train" if index < train_count else "val" if index < train_count + val_count else "test"

    splits: dict[str, list[dict]] = {name: [] for name in _NAMES}
    for key, group in groups.items():
        splits[assignment[key]].extend(group["rows"])

    def labels(records: list[dict]) -> dict[str, int]:
        return dict(sorted(Counter(row[label_field] for row in records).items()))

    homes: dict[str, str] = {}
    no_leakage = True
    for name, records in splits.items():
        for row in records:
            key = _group_key(row[text_field])
            if key in homes and homes[key] != name:
                no_leakage = False
            homes[key] = name

    report = {
        "total_records": len(rows),
        "groups": len(groups),
        "duplicate_records": len(rows) - len(groups),
        "ratios": dict(zip(_NAMES, ratios, strict=True)),
        "seed": seed,
        "sizes": {name: len(splits[name]) for name in _NAMES},
        "labels": {name: labels(splits[name]) for name in _NAMES},
        "no_leakage": no_leakage,
    }
    return splits, report


def split_jsonl_file(
    input_path: Path,
    output_dir: Path,
    ratios: tuple[float, float, float],
    seed: int,
    text_field: str,
    label_field: str,
) -> dict:
    rows = [row for _, row in iter_jsonl(input_path)]
    splits, report = split_records(rows, ratios, seed, text_field, label_field)
    for name in _NAMES:
        write_jsonl_atomic(output_dir / f"{name}.jsonl", splits[name])
    write_json_atomic(output_dir / "split-report.json", report)
    return report
