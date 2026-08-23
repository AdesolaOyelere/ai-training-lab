#!/usr/bin/env python3
"""Compute Elo ratings from judgments.jsonl and write a leaderboard.

Examples:
    python run.py
    python run.py --report
    python run.py --k 16
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from elo import DEFAULT_K, INITIAL_RATING, compute_elo, leaderboard

HERE = Path(__file__).parent


def load_judgments(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_report(board: list[tuple[str, float]], path: Path) -> None:
    lines = [
        "# Pairwise Model Comparison Arena — Results",
        "",
        "| Rank | Model | Rating |",
        "|---|---|---|",
    ]
    for i, (name, rating) in enumerate(board, start=1):
        lines.append(f"| {i} | `{name}` | {round(rating, 1)} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--judgments", default=str(HERE / "judgments.jsonl"))
    ap.add_argument("--k", type=float, default=DEFAULT_K)
    ap.add_argument("--initial-rating", type=float, default=INITIAL_RATING)
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    judgments = load_judgments(args.judgments)
    ratings = compute_elo(judgments, initial_rating=args.initial_rating, k=args.k)
    board = leaderboard(ratings)

    payload = {
        "n_judgments": len(judgments),
        "k": args.k,
        "leaderboard": [{"model": name, "rating": round(rating, 2)} for name, rating in board],
    }

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if args.report:
        write_report(board, out_dir / "results.md")

    for i, (name, rating) in enumerate(board, start=1):
        print(f"{i}. {name}  {round(rating, 1)}")
    return 0


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
