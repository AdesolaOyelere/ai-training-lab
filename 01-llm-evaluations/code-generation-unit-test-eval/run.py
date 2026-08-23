#!/usr/bin/env python3
"""Run the code-generation eval and write results.

Examples:
    python run.py                      # mock provider (offline, reproducible)
    python run.py --live               # live Anthropic model (needs ANTHROPIC_API_KEY)
    python run.py --report             # also write results/results.md
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from eval import load_dataset, run_eval
from providers import anthropic_provider, mock_provider

HERE = Path(__file__).parent


def write_report(results: dict, path: Path) -> None:
    k_keys = [k for k in results if k.startswith("pass@")]
    lines = [
        "# Code Generation Unit-Test Eval — Results",
        "",
        f"- Problems: **{results['n_problems']}**",
        *[f"- {k}: **{results[k]}**" for k in k_keys],
        "",
        "| Problem | n | passed | " + " | ".join(k_keys) + " |",
        "|---|---|---|" + "---|" * len(k_keys),
    ]
    for p in results["problems"]:
        from pass_at_k import pass_at_k

        row_scores = [f"{pass_at_k(p['n'], p['c'], int(k.split('@')[1])):.3f}" for k in k_keys]
        lines.append(f"| `{p['id']}` | {p['n']} | {p['c']} | " + " | ".join(row_scores) + " |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default=str(HERE / "dataset.jsonl"))
    ap.add_argument("--live", action="store_true", help="use a live Anthropic model")
    ap.add_argument("--model", default="claude-sonnet-5")
    ap.add_argument("--n-samples", type=int, default=5, help="samples per problem (live mode)")
    ap.add_argument("--k", default="1,5", help="comma-separated k values for pass@k")
    ap.add_argument("--timeout", type=float, default=5.0, help="seconds per candidate")
    ap.add_argument("--report", action="store_true", help="write results/results.md")
    args = ap.parse_args()

    problems = load_dataset(args.dataset)
    ks = [int(x) for x in args.k.split(",")]

    if args.live:
        generate = anthropic_provider(model=args.model, n_samples=args.n_samples)
    else:
        generate = mock_provider()

    results = run_eval(problems, generate, ks=ks, timeout=args.timeout)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, out_dir / "results.md")

    print(f"problems: {results['n_problems']}")
    for k in ks:
        print(f"pass@{k}: {results[f'pass@{k}']}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)  # so relative default paths resolve when invoked from anywhere
    raise SystemExit(main())
