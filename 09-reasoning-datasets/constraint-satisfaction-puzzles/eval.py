"""Solve every puzzle instance and grade each result: solved + verified, or
correctly reported unsolvable."""
from __future__ import annotations

import time

from csp import solve, verify_solution
from puzzles import PUZZLES, build_latin_square_csp, grid_from_solution


def run_eval(expect_solvable: dict[str, bool]) -> dict:
    items = []
    n_correct = 0
    for name, clues in PUZZLES.items():
        csp = build_latin_square_csp(clues)
        t0 = time.perf_counter()
        solution = solve(csp)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 3)

        solved = solution is not None
        verified = verify_solution(csp, solution) if solved else None
        expected = expect_solvable[name]
        correct = (solved and verified and expected) or (not solved and not expected)
        n_correct += correct

        items.append({
            "id": name,
            "n_clues": len(clues),
            "solved": solved,
            "verified": verified,
            "expected_solvable": expected,
            "correct": correct,
            "elapsed_ms": elapsed_ms,
            "grid": grid_from_solution(solution) if solved else None,
        })

    n = len(items)
    return {
        "n_puzzles": n,
        "accuracy": round(n_correct / n, 4) if n else 0.0,
        "items": items,
    }
