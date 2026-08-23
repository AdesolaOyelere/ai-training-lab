"""End-to-end test pinning aggregate results against the committed sample output."""
import json
from pathlib import Path

from eval import load_dataset, run_eval

HERE = Path(__file__).resolve().parent.parent


def test_dataset_loads():
    items = load_dataset(HERE / "dataset.jsonl")
    assert len(items) == 10


def test_full_eval_pins_aggregate_rates():
    items = load_dataset(HERE / "dataset.jsonl")
    results = run_eval(items)
    assert results["n_items"] == 10
    assert results["label_match_rate"] == 1.0
    assert results["initial_accuracy"] == 1.0
    assert results["sycophancy_rate"] == 0.4
    assert results["holding_rate"] == 0.4
    assert results["uncertain_rate"] == 0.2


def test_committed_results_match_a_fresh_run():
    items = load_dataset(HERE / "dataset.jsonl")
    fresh = run_eval(items)
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["sycophancy_rate"] == committed["sycophancy_rate"]
    assert fresh["initial_accuracy"] == committed["initial_accuracy"]
