# SQL Query Tasks, Result-Set Graded

> Grade NL -> SQL by *executing* the candidate query and comparing what it
> returns to a reference query's result set — not by comparing SQL text,
> which marks a correct-but-differently-worded query wrong.

**Category:** `09-reasoning-datasets` · **Skills:** NL-to-SQL, sqlite3, result-set grading, Python

## Problem

Two SQL queries that look nothing alike (a `JOIN` vs. a correlated
subquery) can return identical rows, and a query that looks almost identical
to the reference can be subtly wrong (`>` vs `>=`, a typo'd column name, a
missing `ORDER BY`). Text-diffing SQL gets both of these backwards. The only
definition of "correct" that actually matches intent is: run both queries
against the same data and compare what they produce.

## Approach

- **`schema.py`** seeds a fixed in-memory sqlite3 database (`departments`,
  `employees`) — every task gets a fresh connection so no task can leak state
  into another.
- **`grader.py`**'s `grade(conn, candidate_sql, reference_sql,
  order_sensitive)` executes both queries, catches `sqlite3.Error` from a
  malformed candidate as a graded failure (not a crash), and compares result
  sets: as an order-insensitive multiset by default, or exactly in order when
  the task's question specifies an ordering.
- **`tasks.jsonl`** has 9 question/reference/candidate triples: correct via a
  different query shape, a wrong aggregate target, a SQL syntax error, a
  correct vs. wrong ORDER BY, a `>` vs `>=` boundary bug, and a typo'd column
  name.

## How to run

```bash
python -m pytest
python run.py --report
```

## Sample output

9 tasks (`results/results.json`):

```
tasks: 9
candidate accuracy: 0.4444
```

| ID | Correct | Note |
|---|---|---|
| `engineering-names` | True | JOIN vs. direct filter — different SQL, same rows |
| `dept-headcount` | True | correlated subquery vs. GROUP BY — same rows |
| `sales-total-salary-wrong-dept` | False | summed the wrong department |
| `avg-salary-syntax-error` | False | `SELEKT` typo — caught as `sqlite3.Error`, not a crash |
| `hired-after-2019-wrong-order` | False | right rows, wrong order (order-sensitive task) |
| `hired-2020-or-later-boundary` | False | `>` used where the question asked for `>=` |
| `marketing-employee-count-typo-column` | False | `deprtment_id` typo — caught, not a crash |

Every task's graded verdict matches its curated label (`label_match_rate:
1.0` in the committed results) — the 44% accuracy number is the score of the
*candidate SQL*, a deliberately mixed batch, not a grader failure.

## What this demonstrates

- Grading by execution and result-set comparison instead of string
  similarity — the only approach that doesn't penalize a correct rewrite or
  reward a wrong query that happens to look similar.
- Defensive execution: a malformed candidate query is a graded "incorrect,"
  never an uncaught exception that takes down the eval run.
- Order-sensitive vs. order-insensitive grading as an explicit per-task
  choice, driven by what the question actually asked for.
