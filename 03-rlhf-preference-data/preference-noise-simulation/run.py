#!/usr/bin/env python3
"""Run the noise-vs-correlation simulation and write results.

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


def write_report(results: dict, path: Path) -> None:
    lines = [
        "# Preference Noise Simulation — Results",
        "",
        f"- Candidates: **{results['n_candidates']}**",
        f"- Monotonically non-increasing: **{results['monotonic_non_increasing']}**",
        "",
        "| Noise level | Mean Spearman correlation | Repeats |",
        "|---|---|---|",
    ]
    for r in results["rows"]:
        lines.append(f"| {r['noise_level']} | {r['mean_spearman_correlation']} | {r['n_repeats']} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    results = run_eval()

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    for r in results["rows"]:
        print(f"noise={r['noise_level']:.1f}  mean_spearman={r['mean_spearman_correlation']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
