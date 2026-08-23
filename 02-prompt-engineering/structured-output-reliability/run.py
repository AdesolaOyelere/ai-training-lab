#!/usr/bin/env python3
"""Score dataset.jsonl and write results.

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
        "# Structured Output Reliability — Results",
        "",
        f"- Cases: **{results['n_cases']}**",
        f"- Raw parse rate: **{results['raw_parse_rate']}**",
        f"- Post-repair parse rate: **{results['post_repair_parse_rate']}**",
        f"- Label accuracy: **{results['label_accuracy']}**",
        "",
        "| ID | Should parse | Raw parses | Post-repair | Repairs |",
        "|---|---|---|---|---|",
    ]
    for it in results["items"]:
        repairs = ", ".join(it["repairs"]) if it["repairs"] else "—"
        lines.append(
            f"| `{it['id']}` | {it['should_parse']} | {it['raw_parses']} | "
            f"{it['parses_after_repair']} | {repairs} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default=str(HERE / "dataset.jsonl"))
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    cases = load_dataset(args.dataset)
    results = run_eval(cases)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    print(f"raw parse rate: {results['raw_parse_rate']}")
    print(f"post-repair parse rate: {results['post_repair_parse_rate']}")
    print(f"label accuracy: {results['label_accuracy']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
