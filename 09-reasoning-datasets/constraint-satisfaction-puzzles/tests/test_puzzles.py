"""Unit tests for the Latin-square puzzle builder and end-to-end grading."""
import json
from pathlib import Path

from csp import solve
from eval import run_eval
from puzzles import PUZZLES, build_latin_square_csp, grid_from_solution

HERE = Path(__file__).resolve().parent.parent

EXPECT_SOLVABLE = {
    "easy-one-clue-per-row": True,
    "diagonal-and-corner": True,
    "sparse-two-clues": True,
    "dense-eight-clues": True,
    "unsolvable-row-conflict": False,
}


def test_every_row_and_column_of_a_solved_grid_has_no_repeats():
    csp = build_latin_square_csp(PUZZLES["easy-one-clue-per-row"])
    solution = solve(csp)
    assert solution is not None
    grid = grid_from_solution(solution)
    for row in grid:
        assert sorted(row) == [1, 2, 3, 4]
    for c in range(4):
        col = [grid[r][c] for r in range(4)]
        assert sorted(col) == [1, 2, 3, 4]


def test_solution_respects_given_clues():
    clues = PUZZLES["dense-eight-clues"]
    csp = build_latin_square_csp(clues)
    solution = solve(csp)
    grid = grid_from_solution(solution)
    for (r, c), value in clues.items():
        assert grid[r][c] == value


def test_over_constrained_puzzle_is_correctly_unsolvable():
    csp = build_latin_square_csp(PUZZLES["unsolvable-row-conflict"])
    assert solve(csp) is None


def test_full_eval_pins_perfect_accuracy():
    results = run_eval(EXPECT_SOLVABLE)
    assert results["n_puzzles"] == 5
    assert results["accuracy"] == 1.0
    solved_flags = {it["id"]: it["solved"] for it in results["items"]}
    assert solved_flags["unsolvable-row-conflict"] is False
    assert solved_flags["dense-eight-clues"] is True


def test_committed_results_match_a_fresh_run():
    fresh = run_eval(EXPECT_SOLVABLE)
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["accuracy"] == committed["accuracy"]
