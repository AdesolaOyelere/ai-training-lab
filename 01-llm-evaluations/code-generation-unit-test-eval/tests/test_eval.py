"""End-to-end test: load the dataset, run every committed candidate through the
sandbox via the mock provider, and pin the aggregate pass@k. This doubles as a
regression test for the committed sample results.
"""
import json
from pathlib import Path

from eval import load_dataset, run_eval
from providers import mock_provider

HERE = Path(__file__).resolve().parent.parent


def test_dataset_loads_with_five_samples_per_problem():
    problems = load_dataset(HERE / "dataset.jsonl")
    assert len(problems) == 5
    for p in problems:
        assert len(p.samples) == 5
        assert p.entry_point in p.canonical_solution


def test_canonical_solution_always_passes_its_own_test():
    from sandbox import run_candidate

    for p in load_dataset(HERE / "dataset.jsonl"):
        result = run_candidate(p.canonical_solution, p.test)
        assert result.passed, f"{p.id}: canonical solution failed its own test ({result.error})"


def test_full_eval_pins_aggregate_scores():
    problems = load_dataset(HERE / "dataset.jsonl")
    results = run_eval(problems, mock_provider(), ks=[1, 5])

    assert results["n_problems"] == 5
    assert results["pass@1"] == 0.68
    assert results["pass@5"] == 1.0


def test_committed_results_match_a_fresh_run():
    problems = load_dataset(HERE / "dataset.jsonl")
    fresh = run_eval(problems, mock_provider(), ks=[1, 5])
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["pass@1"] == committed["pass@1"]
    assert fresh["pass@5"] == committed["pass@5"]
