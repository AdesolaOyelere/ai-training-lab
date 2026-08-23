"""End-to-end test: score the committed call set against the committed catalog
and pin the aggregate accuracy — a regression test for the sample results.
"""
import json
from pathlib import Path

from eval import load_calls, load_catalog, run_eval

HERE = Path(__file__).resolve().parent.parent


def test_catalog_and_calls_load():
    catalog = load_catalog(HERE / "catalog.json")
    calls = load_calls(HERE / "calls.jsonl")
    assert set(catalog) == {"create_event", "search_flights", "set_thermostat"}
    assert len(calls) == 14


def test_full_eval_pins_perfect_accuracy():
    catalog = load_catalog(HERE / "catalog.json")
    calls = load_calls(HERE / "calls.jsonl")
    results = run_eval(calls, catalog)
    assert results["n_calls"] == 14
    assert results["accuracy"] == 1.0


def test_committed_results_match_a_fresh_run():
    catalog = load_catalog(HERE / "catalog.json")
    calls = load_calls(HERE / "calls.jsonl")
    fresh = run_eval(calls, catalog)
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["accuracy"] == committed["accuracy"]
    assert [i["actual_valid"] for i in fresh["items"]] == [
        i["actual_valid"] for i in committed["items"]
    ]
