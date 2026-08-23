#!/usr/bin/env python3
"""Solve every puzzle instance and write results.

Examples:
    python run.py
    python run.py --report
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from eval import run_eval

HERE = Path(__file__).parent

EXPECT_SOLVABLE = {
    "easy-one-clue-per-row": True,
    "diagonal-and-corner": True,
    "sparse-two-clues": True,
    "dense-eight-clues": True,
    "unsolvable-row-conflict": False,
}


def write_report(results: dict, path: Path) -> None:
    lines = [
        "# Constraint Satisfaction Puzzles — Results",
        "",
        f"- Puzzles: **{results['n_puzzles']}**",
        f"- Accuracy: **{results['accuracy']}**",
        "",
        "| Puzzle | Clues | Solved | Verified | Time (ms) |",
        "|---|---|---|---|---|",
    ]
    for it in results["items"]:
        lines.append(
            f"| `{it['id']}` | {it['n_clues']} | {it['solved']} | {it['verified']} | {it['elapsed_ms']} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    results = run_eval(EXPECT_SOLVABLE)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    print(f"puzzles: {results['n_puzzles']}")
    print(f"accuracy: {results['accuracy']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
