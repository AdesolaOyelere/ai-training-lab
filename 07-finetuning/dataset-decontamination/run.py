#!/usr/bin/env python3
"""Run decontamination over the committed train/eval sets and write results.

Examples:
    python run.py                  # indexed implementation (default)
    python run.py --report         # also write results/results.md
    python run.py --n 4            # shorter shingles -> looser matching
"""
from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict
from pathlib import Path

from decontam import Item, decontaminate, summarize

HERE = Path(__file__).parent


def load(path: str) -> list[Item]:
    with open(path, encoding="utf-8") as f:
        return [Item(**json.loads(line)) for line in f if line.strip()]


def write_report(results: list, summary: dict, path: Path) -> None:
    lines = [
        "# Dataset Decontamination — Results",
        "",
        f"- Train examples: **{summary['n_train']}**",
        f"- Contaminated: **{summary['n_contaminated']}** ({summary['contamination_rate']:.0%})",
        "",
        "| Train ID | Overlap | Contaminated | Matched eval IDs |",
        "|---|---|---|---|",
    ]
    for r in results:
        matched = ", ".join(r.matched_eval_ids) if r.matched_eval_ids else "—"
        lines.append(f"| `{r.id}` | {r.overlap_score:.3f} | {r.contaminated} | {matched} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--train", default=str(HERE / "train.jsonl"))
    ap.add_argument("--eval-set", default=str(HERE / "eval_benchmark.jsonl"))
    ap.add_argument("--n", type=int, default=6, help="shingle size (words)")
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--report", action="store_true", help="write results/results.md")
    args = ap.parse_args()

    train_items = load(args.train)
    eval_items = load(args.eval_set)

    results = decontaminate(train_items, eval_items, n=args.n, threshold=args.threshold)
    summary = summarize(results)

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    payload = {**summary, "n_shingle": args.n, "threshold": args.threshold,
               "items": [asdict(r) for r in results]}
    (out_dir / "results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if args.report:
        write_report(results, summary, out_dir / "results.md")

    print(f"train examples: {summary['n_train']}")
    print(f"contaminated:   {summary['n_contaminated']} ({summary['contamination_rate']:.0%})")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)  # so relative default paths resolve when invoked from anywhere
    raise SystemExit(main())
