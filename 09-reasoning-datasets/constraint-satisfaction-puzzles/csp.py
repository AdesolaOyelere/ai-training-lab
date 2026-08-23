"""A general backtracking constraint-satisfaction solver.

A CSP is variables, each with a domain of candidate values, plus constraints
that some subset of variables must jointly satisfy. Backtracking search
assigns variables one at a time and prunes a branch the moment any constraint
whose variables are all currently assigned is violated — far cheaper than
generating every full assignment and filtering, which is exponential in the
number of variables (a 16-cell puzzle with 4 candidate values each has 4**16
≈ 4.3 billion full assignments to enumerate naively).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Constraint:
    variables: tuple[str, ...]  # which variables this constraint depends on
    check: Callable[..., bool]  # called as check(*values) in `variables` order


@dataclass
class CSP:
    variables: list[str]
    domains: dict[str, list[int]]
    constraints: list[Constraint]


def _consistent(assignment: dict[str, int], csp: CSP) -> bool:
    for c in csp.constraints:
        if all(v in assignment for v in c.variables):
            values = [assignment[v] for v in c.variables]
            if not c.check(*values):
                return False
    return True


def _select_unassigned(assignment: dict[str, int], csp: CSP) -> str:
    for v in csp.variables:
        if v not in assignment:
            return v
    raise AssertionError("no unassigned variable left")  # unreachable given caller's length check


def _backtrack(assignment: dict[str, int], csp: CSP) -> dict[str, int] | None:
    if len(assignment) == len(csp.variables):
        return dict(assignment)
    var = _select_unassigned(assignment, csp)
    for value in csp.domains[var]:
        assignment[var] = value
        if _consistent(assignment, csp):
            result = _backtrack(assignment, csp)
            if result is not None:
                return result
        del assignment[var]
    return None


def solve(csp: CSP) -> dict[str, int] | None:
    """Find one assignment satisfying every constraint, or None if none exists."""
    return _backtrack({}, csp)


def verify_solution(csp: CSP, solution: dict[str, int]) -> bool:
    """Independently re-check a solution against every constraint and every domain.

    This does not reuse the solver's own pruning path, so a bug in the search
    (e.g. an off-by-one in which constraints get checked when) can't produce a
    wrong answer that looks "solved" without this catching it.
    """
    if set(solution) != set(csp.variables):
        return False
    for var, value in solution.items():
        if value not in csp.domains[var]:
            return False
    for c in csp.constraints:
        values = [solution[v] for v in c.variables]
        if not c.check(*values):
            return False
    return True
