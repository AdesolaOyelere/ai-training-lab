"""Grade a candidate SQL query by executing it and comparing its result set to a
reference query's result set, rather than comparing SQL text.

Comparing generated SQL to a reference string is brittle: many correct queries
are worded completely differently (a JOIN vs. a correlated subquery) but
return the same rows. Executing both against the same seeded database and
comparing what they return is the actual definition of "correct" for a
read-only query.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass
class GradeResult:
    correct: bool
    error: str | None  # set when the candidate SQL failed to execute
    candidate_rows: list[tuple] | None
    reference_rows: list[tuple]


def _execute(conn: sqlite3.Connection, sql: str) -> list[tuple]:
    cur = conn.execute(sql)
    return cur.fetchall()


def grade(
    conn: sqlite3.Connection, candidate_sql: str, reference_sql: str, order_sensitive: bool = False
) -> GradeResult:
    """Execute both queries against `conn` and compare result sets.

    order_sensitive=False (default) compares rows as a multiset (order doesn't
    matter). order_sensitive=True additionally requires the row order to match,
    for tasks whose question explicitly calls for a specific ordering.
    """
    reference_rows = _execute(conn, reference_sql)

    try:
        candidate_rows = _execute(conn, candidate_sql)
    except sqlite3.Error as exc:
        return GradeResult(correct=False, error=str(exc), candidate_rows=None, reference_rows=reference_rows)

    if order_sensitive:
        correct = candidate_rows == reference_rows
    else:
        correct = sorted(candidate_rows) == sorted(reference_rows)

    return GradeResult(correct=correct, error=None, candidate_rows=candidate_rows, reference_rows=reference_rows)
