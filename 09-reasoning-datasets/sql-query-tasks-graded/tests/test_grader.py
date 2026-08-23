"""Unit tests for result-set grading."""
from grader import grade
from schema import build_db


def test_equivalent_queries_written_differently_are_correct():
    conn = build_db()
    r = grade(
        conn,
        candidate_sql=(
            "SELECT e.name FROM employees e "
            "JOIN departments d ON e.department_id = d.id WHERE d.name = 'Engineering';"
        ),
        reference_sql="SELECT name FROM employees WHERE department_id = 1;",
    )
    assert r.correct
    assert r.error is None


def test_wrong_result_is_incorrect():
    conn = build_db()
    r = grade(
        conn,
        candidate_sql="SELECT SUM(salary) FROM employees WHERE department_id = 3;",
        reference_sql="SELECT SUM(salary) FROM employees WHERE department_id = 2;",
    )
    assert not r.correct
    assert r.candidate_rows != r.reference_rows


def test_malformed_sql_is_graded_incorrect_not_raised():
    conn = build_db()
    r = grade(conn, candidate_sql="SELEKT 1;", reference_sql="SELECT 1;")
    assert not r.correct
    assert r.error is not None
    assert r.candidate_rows is None


def test_order_insensitive_by_default():
    conn = build_db()
    r = grade(
        conn,
        candidate_sql="SELECT name FROM departments ORDER BY name DESC;",
        reference_sql="SELECT name FROM departments ORDER BY name ASC;",
        order_sensitive=False,
    )
    assert r.correct  # same rows, different order, order doesn't matter here


def test_order_sensitive_catches_wrong_order():
    conn = build_db()
    r = grade(
        conn,
        candidate_sql="SELECT name FROM departments ORDER BY name DESC;",
        reference_sql="SELECT name FROM departments ORDER BY name ASC;",
        order_sensitive=True,
    )
    assert not r.correct


def test_order_sensitive_passes_matching_order():
    conn = build_db()
    r = grade(
        conn,
        candidate_sql="SELECT name FROM departments ORDER BY name ASC;",
        reference_sql="SELECT name FROM departments ORDER BY name ASC;",
        order_sensitive=True,
    )
    assert r.correct
