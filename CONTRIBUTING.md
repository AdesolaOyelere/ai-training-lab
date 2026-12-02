# Contributing

Thank you for helping improve AI Training Lab. Contributions should strengthen public
utility, correctness, documentation, or test coverage rather than increase project count.

## Development setup

```bash
git clone https://github.com/AdesolaOyelere/ai-training-lab.git
cd ai-training-lab
python -m venv .venv
.venv/bin/python -m pip install -e ".[test]" ruff
```

On Windows, use `.venv\Scripts\python` in place of `.venv/bin/python`.

## Before opening a pull request

```bash
.venv/bin/ruff check .
.venv/bin/python -m pytest -q tests
.venv/bin/python scripts/test_all.py
```

Keep changes focused, add tests for behaviour changes, and update committed sample
results when an evaluation changes intentionally. Do not add API keys, private data,
model-generated content with unclear licensing, or large datasets without discussing the
tradeoff first.

## Maturity labels

- **Educational:** a clear, focused demonstration with small data.
- **Baseline:** reusable evaluation logic requiring task-specific adaptation.
- **Production-oriented:** automation-friendly behaviour, defensive input handling,
  documented limits, and stronger operational tests.

Promotion requires evidence in tests and documentation. See
[`docs/FLAGSHIPS.md`](docs/FLAGSHIPS.md) for the current audit standard.

## Pull requests

Describe the problem, the chosen approach, verification performed, and any limitations.
CI must pass before merge. By contributing, you agree that your work is licensed under
the repository's MIT License.
