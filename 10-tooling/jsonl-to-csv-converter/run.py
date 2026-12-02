#!/usr/bin/env python3
"""Convert dataset.jsonl to CSV (or the reverse) and report round-trip fidelity.

Examples:
    python run.py                          # round-trip check + results
    python run.py --to-csv out.csv         # just write a CSV file
    python run.py --from-csv out.csv --to-jsonl back.jsonl
    python run.py --report
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from eval import load_dataset, run_eval
from jsonl_csv import csv_to_jsonl_file, jsonl_to_csv_file

HERE = Path(__file__).parent


def write_report(results: dict, path: Path) -> None:
    lines = [
        "# JSONL to CSV Converter — Results",
        "",
        f"- Rows: **{results['n_rows']}**",
        f"- Columns (schema union): **{results['n_fields']}** — {', '.join(results['fieldnames'])}",
        f"- Round-trip match rate: **{results['roundtrip_match_rate']}**",
        "",
        "| Row | Round-trips exactly |",
        "|---|---|",
    ]
    for i, it in enumerate(results["items"]):
        lines.append(f"| {it['original'].get('name', i)} | {it['matched']} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default=str(HERE / "dataset.jsonl"))
    ap.add_argument("--to-csv", help="write dataset as CSV to this path and exit")
    ap.add_argument("--from-csv", help="read a CSV file (use with --to-jsonl)")
    ap.add_argument("--to-jsonl", help="write --from-csv's rows as JSONL to this path")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    if args.to_csv:
        n = jsonl_to_csv_file(args.dataset, args.to_csv)
        print(f"wrote {n} rows to {args.to_csv}")
        return 0

    if args.from_csv and args.to_jsonl:
        n = csv_to_jsonl_file(args.from_csv, args.to_jsonl)
        print(f"wrote {n} rows to {args.to_jsonl}")
        return 0

    rows = load_dataset(args.dataset)
    results = run_eval(rows)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    print(f"rows: {results['n_rows']}, columns: {results['n_fields']}")
    print(f"round-trip match rate: {results['roundtrip_match_rate']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
