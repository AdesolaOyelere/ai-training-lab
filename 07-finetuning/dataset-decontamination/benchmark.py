#!/usr/bin/env python3
"""Measure the speedup of the indexed implementation over the naive one.

The naive version re-shingles the whole eval set inside the train loop —
O(n_train * n_eval) eval-side work. The indexed version shingles the eval set
once — O(n_train + n_eval). This generates a synthetic corpus, runs both, and
times them, so the speedup claim in the README is a measured number, not an
assumed one.
"""
from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

from decontam import Item, decontaminate, naive_decontaminate

HERE = Path(__file__).parent
WORDS = (
    "the quick brown fox jumps over lazy dog while researchers study climate "
    "ocean forest mountain river system energy signal network protocol design "
    "model data value function process result measure change effect cause "
    "history culture language economy market policy structure theory method"
).split()


def random_sentence(rng: random.Random, length: int = 12) -> str:
    return " ".join(rng.choice(WORDS) for _ in range(length)) + "."


def make_corpus(n_train: int, n_eval: int, contamination_rate: float, seed: int = 0):
    rng = random.Random(seed)
    eval_items = [Item(id=f"eval-{i}", text=random_sentence(rng)) for i in range(n_eval)]
    train_items = []
    for i in range(n_train):
        if rng.random() < contamination_rate:
            src = rng.choice(eval_items)
            train_items.append(Item(id=f"train-{i}", text=src.text))
        else:
            train_items.append(Item(id=f"train-{i}", text=random_sentence(rng)))
    return train_items, eval_items


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n-train", type=int, default=1500)
    ap.add_argument("--n-eval", type=int, default=200)
    ap.add_argument("--contamination-rate", type=float, default=0.05)
    ap.add_argument("--n", type=int, default=6, help="shingle size")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    train_items, eval_items = make_corpus(
        args.n_train, args.n_eval, args.contamination_rate, args.seed
    )

    t0 = time.perf_counter()
    naive_results = naive_decontaminate(train_items, eval_items, n=args.n)
    t1 = time.perf_counter()
    indexed_results = decontaminate(train_items, eval_items, n=args.n)
    t2 = time.perf_counter()

    naive_s, indexed_s = t1 - t0, t2 - t1
    match = naive_results == indexed_results

    report = {
        "n_train": args.n_train,
        "n_eval": args.n_eval,
        "naive_seconds": round(naive_s, 4),
        "indexed_seconds": round(indexed_s, 4),
        "speedup_x": round(naive_s / indexed_s, 1) if indexed_s > 0 else None,
        "results_match": match,
    }
    print(json.dumps(report, indent=2))

    out = HERE / "results" / "benchmark.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
