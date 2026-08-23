#!/usr/bin/env python3
"""Score the committed call set against the tool catalog and write results.

Examples:
    python run.py
    python run.py --report   # also write results/results.md
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from eval import load_calls, load_catalog, run_eval

HERE = Path(__file__).parent


def write_report(results: dict, path: Path) -> None:
    lines = [
        "# Function Schema Validator — Results",
        "",
        f"- Calls: **{results['n_calls']}**",
        f"- Accuracy: **{results['accuracy']}**",
        "",
        "| ID | Tool | Expected | Actual | Errors |",
        "|---|---|---|---|---|",
    ]
    for it in results["items"]:
        errors = "; ".join(it["errors"]) if it["errors"] else "—"
        lines.append(
            f"| `{it['id']}` | {it['tool']} | {it['expect_valid']} | {it['actual_valid']} | {errors} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--catalog", default=str(HERE / "catalog.json"))
    ap.add_argument("--calls", default=str(HERE / "calls.jsonl"))
    ap.add_argument("--report", action="store_true", help="write results/results.md")
    args = ap.parse_args()

    catalog = load_catalog(args.catalog)
    calls = load_calls(args.calls)
    results = run_eval(calls, catalog)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    print(f"calls: {results['n_calls']}")
    print(f"accuracy: {results['accuracy']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)  # so relative default paths resolve when invoked from anywhere
    raise SystemExit(main())
