"""Convert between JSONL (rows with possibly varying schemas) and CSV.

JSONL rows don't all have to share the same keys, and a value can be a
nested object, a list, a bool, null, or a plain scalar — CSV has none of
that, so converting is a best-effort, not lossless, operation. This is
explicit about where fidelity is lost rather than pretending otherwise:

- The CSV column set is the **union** of every row's keys, in first-seen
  order, so a field with different presence across rows doesn't need to be
  guessed at.
- A missing field, an empty string, and an explicit JSON `null` all become
  the same empty CSV cell — CSV can't distinguish "absent" from "empty" from
  "null," and converting back collapses all three to "key omitted." Round
  tripping is only exact for values that survive that collapse, which is
  what this module's tests check for.
- A `bool` becomes the literal text `true`/`false` (not Python's `True`);
  a `dict`/`list` is serialized as a JSON string in the cell and parsed back
  the same way.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def format_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (dict, list)):
        return json.dumps(value)
    return str(value)


def infer_value(cell: str) -> Any:
    """Best-effort reverse of format_value. Returns None for an empty cell —
    callers omit the key entirely rather than keep an explicit null."""
    if cell == "":
        return None
    if cell == "true":
        return True
    if cell == "false":
        return False
    if cell.startswith("{") or cell.startswith("["):
        try:
            return json.loads(cell)
        except json.JSONDecodeError:
            return cell
    try:
        return int(cell)
    except ValueError:
        pass
    try:
        return float(cell)
    except ValueError:
        pass
    return cell


def union_fieldnames(rows: list[dict]) -> list[str]:
    """Every key seen across all rows, in first-appearance order."""
    fieldnames: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for key in row:
            if key not in seen:
                seen.add(key)
                fieldnames.append(key)
    return fieldnames


def rows_to_csv_dicts(rows: list[dict]) -> tuple[list[str], list[dict[str, str]]]:
    fieldnames = union_fieldnames(rows)
    csv_rows = [{name: format_value(row.get(name)) for name in fieldnames} for row in rows]
    return fieldnames, csv_rows


def csv_dicts_to_rows(fieldnames: list[str], csv_rows: list[dict[str, str]]) -> list[dict]:
    rows = []
    for csv_row in csv_rows:
        row = {}
        for name in fieldnames:
            value = infer_value(csv_row.get(name, ""))
            if value is not None:
                row[name] = value
        rows.append(row)
    return rows


def write_csv(rows: list[dict], path: str | Path) -> list[str]:
    fieldnames, csv_rows = rows_to_csv_dicts(rows)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_rows)
    return fieldnames


def read_csv(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        csv_rows = list(reader)
    return csv_dicts_to_rows(fieldnames, csv_rows)


def jsonl_to_csv_file(jsonl_path: str | Path, csv_path: str | Path) -> int:
    with open(jsonl_path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    write_csv(rows, csv_path)
    return len(rows)


def csv_to_jsonl_file(csv_path: str | Path, jsonl_path: str | Path) -> int:
    rows = read_csv(csv_path)
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    return len(rows)
