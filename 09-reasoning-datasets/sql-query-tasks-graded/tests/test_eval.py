"""End-to-end test pinning aggregate results against the committed sample output."""
import json
from pathlib import Path

from eval import load_tasks, run_eval

HERE = Path(__file__).resolve().parent.parent


def test_tasks_load():
    tasks = load_tasks(HERE / "tasks.jsonl")
    assert len(tasks) == 9


def test_full_eval_pins_aggregate_and_label_match():
    tasks = load_tasks(HERE / "tasks.jsonl")
    results = run_eval(tasks)
    assert results["n_tasks"] == 9
    assert results["accuracy"] == 0.4444
    # every task's graded verdict matches its curated expect_correct label
    assert all(it["matched"] for it in results["items"])


def test_committed_results_match_a_fresh_run():
    tasks = load_tasks(HERE / "tasks.jsonl")
    fresh = run_eval(tasks)
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["accuracy"] == committed["accuracy"]
