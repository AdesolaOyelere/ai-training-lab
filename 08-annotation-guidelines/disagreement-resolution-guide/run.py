#!/usr/bin/env python3
"""Adjudicate gold_examples.json and write results.

Examples:
    python run.py
    python run.py --report
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from eval import load_gold, run_eval

HERE = Path(__file__).parent


def write_report(results: dict, path: Path) -> None:
    lines = [
        "# Disagreement Resolution Guide — Results",
        "",
        f"- Examples: **{results['n_examples']}**",
        f"- Gold match rate: **{results['gold_match_rate']}**",
        f"- Flagged for review: **{results['n_needs_review']}**",
        "",
        "| ID | Labels | Final | Agreement | Disagreement | Needs review |",
        "|---|---|---|---|---|---|",
    ]
    for it in results["items"]:
        labels = ", ".join(it["labels"])
        lines.append(
            f"| `{it['id']}` | {labels} | {it['final_label']} | {it['agreement']} | "
            f"{it['disagreement_type']} | {it['needs_review']} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gold", default=str(HERE / "gold_examples.json"))
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    gold = load_gold(args.gold)
    results = run_eval(gold)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    print(f"examples: {results['n_examples']}")
    print(f"gold match rate: {results['gold_match_rate']}")
    print(f"flagged for review: {results['n_needs_review']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
