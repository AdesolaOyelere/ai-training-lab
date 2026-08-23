"""End-to-end test pinning aggregate reliability scores against committed results."""
import json
from pathlib import Path

from eval import load_dataset, run_eval

HERE = Path(__file__).resolve().parent.parent


def test_dataset_loads():
    cases = load_dataset(HERE / "dataset.jsonl")
    assert len(cases) == 15


def test_full_eval_pins_aggregate_scores():
    cases = load_dataset(HERE / "dataset.jsonl")
    results = run_eval(cases)
    assert results["n_cases"] == 15
    assert results["raw_parse_rate"] == 0.1333
    assert results["post_repair_parse_rate"] == 0.7333
    assert results["label_accuracy"] == 1.0


def test_committed_results_match_a_fresh_run():
    cases = load_dataset(HERE / "dataset.jsonl")
    fresh = run_eval(cases)
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["raw_parse_rate"] == committed["raw_parse_rate"]
    assert fresh["post_repair_parse_rate"] == committed["post_repair_parse_rate"]
