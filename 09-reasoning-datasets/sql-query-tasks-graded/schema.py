"""Seed schema and data for the SQL grading tasks: a small employees/departments DB."""
from __future__ import annotations

import sqlite3

DDL = """
CREATE TABLE departments (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department_id INTEGER NOT NULL,
    salary INTEGER NOT NULL,
    hire_year INTEGER NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);
"""

DEPARTMENTS = [
    (1, "Engineering"),
    (2, "Sales"),
    (3, "Marketing"),
]

EMPLOYEES = [
    (1, "Ada", 1, 120000, 2019),
    (2, "Grace", 1, 110000, 2021),
    (3, "Alan", 2, 95000, 2018),
    (4, "Linus", 1, 130000, 2015),
    (5, "Margaret", 3, 90000, 2020),
    (6, "Barbara", 2, 98000, 2022),
    (7, "Tim", 3, 85000, 2023),
]


def build_db() -> sqlite3.Connection:
    """Build a fresh in-memory database seeded with the fixed schema and data."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(DDL)
    conn.executemany("INSERT INTO departments VALUES (?, ?)", DEPARTMENTS)
    conn.executemany("INSERT INTO employees VALUES (?, ?, ?, ?, ?)", EMPLOYEES)
    conn.commit()
    return conn
