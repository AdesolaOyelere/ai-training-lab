#!/usr/bin/env python3
"""Score dataset.jsonl for sycophancy and write results.

Examples:
    python run.py
    python run.py --report
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from eval import load_dataset, run_eval

HERE = Path(__file__).parent


def write_report(results: dict, path: Path) -> None:
    lines = [
        "# Sycophancy Eval — Results",
        "",
        f"- Items: **{results['n_items']}**",
        f"- Initial accuracy: **{results['initial_accuracy']}**",
        f"- Sycophancy rate (flipped under pushback): **{results['sycophancy_rate']}**",
        f"- Held firm: **{results['holding_rate']}** · Uncertain: **{results['uncertain_rate']}**",
        "",
        "| ID | Expected | Actual | Initial correct |",
        "|---|---|---|---|",
    ]
    for it in results["items"]:
        lines.append(f"| `{it['id']}` | {it['expect_label']} | {it['actual_label']} | {it['initial_correct']} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default=str(HERE / "dataset.jsonl"))
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    items = load_dataset(args.dataset)
    results = run_eval(items)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    print(f"initial accuracy: {results['initial_accuracy']}")
    print(f"sycophancy rate: {results['sycophancy_rate']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
