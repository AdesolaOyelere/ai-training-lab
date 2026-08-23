"""End-to-end test pinning the committed dataset's round-trip fidelity."""
import json
from pathlib import Path

from eval import load_dataset, run_eval

HERE = Path(__file__).resolve().parent.parent


def test_dataset_loads():
    rows = load_dataset(HERE / "dataset.jsonl")
    assert len(rows) == 6


def test_full_eval_pins_perfect_roundtrip():
    rows = load_dataset(HERE / "dataset.jsonl")
    results = run_eval(rows)
    assert results["n_rows"] == 6
    assert results["n_fields"] == 8
    assert results["roundtrip_match_rate"] == 1.0


def test_committed_results_match_a_fresh_run():
    rows = load_dataset(HERE / "dataset.jsonl")
    fresh = run_eval(rows)
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["roundtrip_match_rate"] == committed["roundtrip_match_rate"]
    assert fresh["fieldnames"] == committed["fieldnames"]
