"""Load SQL tasks and grade every candidate against the labeled expectation."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from grader import grade
from schema import build_db


@dataclass
class Task:
    id: str
    question: str
    reference_sql: str
    candidate_sql: str
    order_sensitive: bool
    expect_correct: bool


def load_tasks(path: str | Path) -> list[Task]:
    with open(path, encoding="utf-8") as f:
        return [Task(**json.loads(line)) for line in f if line.strip()]


def run_eval(tasks: list[Task]) -> dict:
    items = []
    n_matched = 0
    for t in tasks:
        conn = build_db()  # fresh DB per task so no task can affect another
        result = grade(conn, t.candidate_sql, t.reference_sql, order_sensitive=t.order_sensitive)
        matched = result.correct == t.expect_correct
        n_matched += matched
        items.append({
            "id": t.id,
            "question": t.question,
            "expect_correct": t.expect_correct,
            "actual_correct": result.correct,
            "matched": matched,
            "error": result.error,
        })
    n = len(tasks)
    return {
        "n_tasks": n,
        "accuracy": round(sum(1 for i in items if i["actual_correct"]) / n, 4) if n else 0.0,
        "label_match_rate": round(n_matched / n, 4) if n else 0.0,
        "items": items,
    }
