"""4x4 Latin-square puzzles built as CSPs: fill a 4x4 grid with 1-4 so every row
and every column contains each value exactly once, respecting given clue cells.
"""
from __future__ import annotations

from csp import CSP, Constraint

SIZE = 4
VALUES = list(range(1, SIZE + 1))


def _cell(r: int, c: int) -> str:
    return f"r{r}c{c}"


def build_latin_square_csp(clues: dict[tuple[int, int], int]) -> CSP:
    """clues: {(row, col): value} for pre-filled cells (0-indexed)."""
    variables = [_cell(r, c) for r in range(SIZE) for c in range(SIZE)]
    domains = {}
    for r in range(SIZE):
        for c in range(SIZE):
            given = clues.get((r, c))
            domains[_cell(r, c)] = [given] if given is not None else list(VALUES)

    constraints = []
    for r in range(SIZE):
        row_vars = [_cell(r, c) for c in range(SIZE)]
        for i in range(SIZE):
            for j in range(i + 1, SIZE):
                constraints.append(Constraint((row_vars[i], row_vars[j]), lambda a, b: a != b))
    for c in range(SIZE):
        col_vars = [_cell(r, c) for r in range(SIZE)]
        for i in range(SIZE):
            for j in range(i + 1, SIZE):
                constraints.append(Constraint((col_vars[i], col_vars[j]), lambda a, b: a != b))

    return CSP(variables=variables, domains=domains, constraints=constraints)


def grid_from_solution(solution: dict[str, int]) -> list[list[int]]:
    return [[solution[_cell(r, c)] for c in range(SIZE)] for r in range(SIZE)]


# Five puzzle instances: clues as {(row, col): value}, 0-indexed.
PUZZLES = {
    "easy-one-clue-per-row": {
        (0, 0): 1,
        (1, 1): 1,
        (2, 2): 1,
        (3, 3): 1,
    },
    "diagonal-and-corner": {
        (0, 0): 2,
        (0, 3): 4,
        (3, 0): 4,
        (1, 2): 3,
    },
    "sparse-two-clues": {
        (1, 1): 3,
        (2, 2): 2,
    },
    "dense-eight-clues": {
        (0, 0): 1, (0, 1): 2,
        (1, 2): 3, (1, 3): 4,
        (2, 0): 3, (2, 1): 4,
        (3, 2): 2, (3, 3): 1,
    },
    "unsolvable-row-conflict": {
        # Two clues in the same row forced to the same value: no valid row can hold both.
        (0, 0): 1,
        (0, 1): 1,
    },
}
