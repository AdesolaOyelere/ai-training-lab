#!/usr/bin/env python3
"""Run every scenario and write results.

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
        "# Retry and Recovery Eval — Results",
        "",
        f"- Scenarios: **{results['n_scenarios']}**",
        f"- Recovery rate (of those needing a retry): **{results['recovery_rate']}**",
        f"- Looped forever: **{results['n_looped_forever']}**",
        "",
        "| Scenario | Policy | Succeeded | Gave up | Looped forever | Attempts |",
        "|---|---|---|---|---|---|",
    ]
    for it in results["items"]:
        lines.append(
            f"| `{it['id']}` | {it['policy']} | {it['succeeded']} | {it['gave_up']} | "
            f"{it['looped_forever']} | {it['n_attempts']} |"
        )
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

    print(f"scenarios: {results['n_scenarios']}")
    print(f"recovery rate: {results['recovery_rate']}")
    print(f"looped forever: {results['n_looped_forever']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
