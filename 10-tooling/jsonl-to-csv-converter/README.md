# JSONL to CSV Converter

> Convert JSONL where rows don't share a fixed schema to CSV — and back —
> handling schema union, nested values, and real CSV escaping, while being
> explicit about the one thing CSV genuinely can't represent.

**Category:** `10-tooling` · **Skills:** CLI design, format conversion, CSV, Python

## Problem

JSONL rows can vary: one row has a field another doesn't, a value can be a
nested object or list, and CSV has none of that — every row needs the same
columns, and every cell is just text. A naive converter breaks on the first
row with an extra field, a nested value, or a comma inside a string. A
robust one needs schema union, value serialization, and to be honest that
CSV can't distinguish a field that's `null` from one that's simply missing —
this documents that limitation rather than pretending it doesn't exist.

## Approach

- **`union_fieldnames(rows)`** collects every key across every row, in
  first-appearance order, so the CSV header is complete regardless of which
  row a field first showed up in.
- **`format_value`** / **`infer_value`** are the cell encode/decode pair: a
  `bool` becomes the literal text `true`/`false`; a `dict`/`list` is
  JSON-serialized into the cell and parsed back the same way; `None` and a
  missing field both become an empty cell, and both come back as an omitted
  key — CSV can't tell those apart, so this doesn't try to.
- **`write_csv`/`read_csv`** use Python's `csv` module (not manual string
  splitting), so embedded commas, quotes, and newlines inside a string value
  are escaped and parsed correctly automatically.
- `dataset.jsonl` deliberately exercises every one of these: rows with
  different field sets, a nested object, a nested list, an empty list (kept
  distinct from a missing field), a string with an embedded comma, and a
  string with an embedded quote *and* a newline.

## How to run

```bash
python -m pytest
python run.py --report                              # round-trip the committed dataset
python run.py --to-csv out.csv                        # just convert
python run.py --from-csv out.csv --to-jsonl back.jsonl
```

## Sample output

6 rows, 8 union columns (`results/results.json`):

```
rows: 6, columns: 8
round-trip match rate: 1.0
```

```csv
id,name,tags,active,score,notes,meta,extra_field_only_here
1,Ada Lovelace,"[""math"", ""computing""]",true,98.5,,,
3,"Grace Hopper, USN",,,,"Known for ""debugging""
and COBOL.",,
6,Barbara Liskov,,,,,,unique
```

Every row round-trips exactly through a real CSV file on disk — including
the embedded comma in "Grace Hopper, USN", the embedded quote and newline in
her notes, and the field that only exists on one row.

## What this demonstrates

- Correct use of the standard `csv` module for real escaping, verified
  against embedded commas, quotes, and newlines through an actual file, not
  just in-memory strings.
- An explicit, tested limitation instead of a silent one: `None` and
  "missing" collapse to the same CSV representation, and the tests check
  that collapse happens predictably rather than assuming it away.
- Schema union across rows with different fields, so no row's data is
  silently dropped just because another row didn't have that field.
