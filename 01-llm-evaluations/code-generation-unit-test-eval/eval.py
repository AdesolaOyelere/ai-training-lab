"""Load the dataset and score candidate code samples against hidden tests.

Each problem carries its own `test` (assert statements referencing the
`entry_point` function) so scoring is fully mechanical: run every candidate
in the sandbox, count how many pass, and turn that into a pass@k curve.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from pass_at_k import pass_at_k
from sandbox import run_candidate


@dataclass
class Problem:
    id: str
    prompt: str
    entry_point: str
    test: str
    canonical_solution: str
    samples: list[str]


def load_dataset(path: str | Path) -> list[Problem]:
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            items.append(Problem(**d))
    return items


def score_problem(problem: Problem, candidates: list[str], timeout: float = 5.0) -> dict:
    """Run every candidate against the problem's hidden test; return per-sample results."""
    outcomes = []
    for code in candidates:
        result = run_candidate(code, problem.test, timeout=timeout)
        outcomes.append({"passed": result.passed, "error": result.error})
    n = len(outcomes)
    c = sum(1 for o in outcomes if o["passed"])
    return {"id": problem.id, "n": n, "c": c, "samples": outcomes}


def run_eval(problems: list[Problem], generate, ks: list[int], timeout: float = 5.0) -> dict:
    """generate(problem) -> list[str] of candidate code samples for that problem."""
    per_problem = []
    for problem in problems:
        candidates = generate(problem)
        per_problem.append(score_problem(problem, candidates, timeout=timeout))

    pass_at_k_scores = {}
    for k in ks:
        eligible = [(p["n"], p["c"]) for p in per_problem if p["n"] >= k]
        if not eligible:
            pass_at_k_scores[f"pass@{k}"] = None
            continue
        pass_at_k_scores[f"pass@{k}"] = round(
            sum(pass_at_k(n, c, k) for n, c in eligible) / len(eligible), 4
        )

    return {
        "n_problems": len(problems),
        **pass_at_k_scores,
        "problems": per_problem,
    }
