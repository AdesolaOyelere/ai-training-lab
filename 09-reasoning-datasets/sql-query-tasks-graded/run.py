#!/usr/bin/env python3
"""Grade tasks.jsonl and write results.

Examples:
    python run.py
    python run.py --report
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from eval import load_tasks, run_eval

HERE = Path(__file__).parent


def write_report(results: dict, path: Path) -> None:
    lines = [
        "# SQL Query Tasks, Result-Set Graded — Results",
        "",
        f"- Tasks: **{results['n_tasks']}**",
        f"- Candidate accuracy: **{results['accuracy']}**",
        "",
        "| ID | Question | Correct | Error |",
        "|---|---|---|---|",
    ]
    for it in results["items"]:
        err = it["error"] or "—"
        lines.append(f"| `{it['id']}` | {it['question']} | {it['actual_correct']} | {err} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tasks", default=str(HERE / "tasks.jsonl"))
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    tasks = load_tasks(args.tasks)
    results = run_eval(tasks)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    print(f"tasks: {results['n_tasks']}")
    print(f"candidate accuracy: {results['accuracy']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
