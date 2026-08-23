"""Unit tests for the general backtracking CSP solver."""
from csp import CSP, Constraint, solve, verify_solution


def test_trivial_csp_with_no_constraints():
    csp = CSP(variables=["x"], domains={"x": [1, 2, 3]}, constraints=[])
    solution = solve(csp)
    assert solution == {"x": 1}  # first domain value, no constraint to rule it out


def test_two_variable_not_equal_constraint():
    csp = CSP(
        variables=["x", "y"],
        domains={"x": [1, 2], "y": [1, 2]},
        constraints=[Constraint(("x", "y"), lambda a, b: a != b)],
    )
    solution = solve(csp)
    assert solution is not None
    assert solution["x"] != solution["y"]
    assert verify_solution(csp, solution)


def test_unsatisfiable_csp_returns_none_not_a_crash():
    csp = CSP(
        variables=["x"],
        domains={"x": [1]},
        constraints=[Constraint(("x",), lambda a: a == 2)],
    )
    assert solve(csp) is None


def test_verify_solution_rejects_a_constraint_violation():
    csp = CSP(
        variables=["x", "y"],
        domains={"x": [1, 2], "y": [1, 2]},
        constraints=[Constraint(("x", "y"), lambda a, b: a != b)],
    )
    assert not verify_solution(csp, {"x": 1, "y": 1})  # violates x != y


def test_verify_solution_rejects_a_value_outside_the_domain():
    csp = CSP(variables=["x"], domains={"x": [1, 2]}, constraints=[])
    assert not verify_solution(csp, {"x": 99})


def test_verify_solution_rejects_missing_variables():
    csp = CSP(variables=["x", "y"], domains={"x": [1], "y": [1]}, constraints=[])
    assert not verify_solution(csp, {"x": 1})
