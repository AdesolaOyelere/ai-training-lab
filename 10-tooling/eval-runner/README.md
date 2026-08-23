# Eval Runner

> Discover every project's tests (and `run.py`) in a repo shaped like this
> one, run them, and summarize pass/fail per project — one command instead
> of `cd`-ing into 30+ folders one at a time.

**Category:** `10-tooling` · **Skills:** CLI design, test orchestration, subprocess, Python

## Problem

Each project here is intentionally self-contained (its own `tests/`, its own
`run.py`, its own dependencies) so it stays runnable in isolation — but that
means checking "does everything still pass" means running pytest once per
project. A meta CLI that walks the repo, runs each project's tests, and rolls
the results up into one summary makes that a single command.

## Approach

- **`runner.py`**'s `discover_projects(root)` walks `<NN>-*/*/` folders and
  keeps the ones with `tests/test_*.py` and/or a `run.py`.
- **`run_project_tests`** shells out to `python -m pytest -q` inside each
  project's own directory (so it runs with that project's own working
  directory and imports, exactly like a human would) and parses the pass/fail
  counts from pytest's summary line.
- A real bug this caught: this repo's own `pyproject.toml` sets `addopts =
  "-q"`, and pytest finds it via its upward rootdir search even when invoked
  from inside a nested project folder with no config of its own. Passing
  `-q` again on top of that pushes pytest into a quieter mode that drops the
  summary line entirely — the runner explicitly resets it with `-o
  addopts=""` before adding its own `-q`, verified against a real subprocess
  run, not assumed.
- **`run_project_entrypoint`** runs a project's `run.py` and reports its exit
  code, for the "does the sample pipeline still execute" check beyond "do
  the tests pass."
- Tests run against synthetic fixture projects under `tests/fixtures/` (a
  passing one, a failing one, a tests-only one, a run-only one, and an empty
  one that should be skipped) rather than the live repo, so discovery and
  aggregation are verified in isolation and don't drift as the portfolio
  grows.

## How to run

```bash
python -m pytest
python run.py                                    # list projects (defaults to the bundled fixtures)
python run.py --test --report                     # run their tests, write results/results.md
python run.py --root ../.. --test                  # point it at the real repo root
python run.py --root ../.. --test --project sft-data-prep
```

## Sample output

Demo run against the bundled fixture projects (`results/results.json`):

```
FAIL failing-project   1 passed, 1 failed
OK   passing-project   2 passed, 0 failed
OK   run-only-project  0 passed, 0 failed
OK   tests-only-project 1 passed, 0 failed

3/4 projects passing
```

The default target is the fixtures, not the live repo: the live project
count changes every time a project is added, which would make a committed
"sample output" stale the moment this repo grows — pass `--root ../..` to
point it at the real thing.

## What this demonstrates

- A test-orchestration CLI that shells out correctly to a subprocess whose
  environment (working directory, inherited config) isn't fully controlled
  by the caller — and a genuine debugging story where a naive `-q` silently
  broke output parsing.
- Hermetic tests: verified against synthetic fixtures, not by asserting
  against the ever-changing live repo.
- A clean discover / run / summarize separation that composes: list, test
  one project, or test everything.
