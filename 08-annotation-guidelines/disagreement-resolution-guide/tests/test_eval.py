"""End-to-end test: adjudicate() reproduces every gold-routed example, pinned
against the committed sample results.
"""
import json
from pathlib import Path

from eval import load_gold, run_eval

HERE = Path(__file__).resolve().parent.parent


def test_gold_examples_load():
    gold = load_gold(HERE / "gold_examples.json")
    assert len(gold) == 12


def test_full_eval_reproduces_every_gold_routed_label():
    gold = load_gold(HERE / "gold_examples.json")
    results = run_eval(gold)
    assert results["n_examples"] == 12
    assert results["gold_match_rate"] == 1.0
    assert results["n_needs_review"] == 4


def test_committed_results_match_a_fresh_run():
    gold = load_gold(HERE / "gold_examples.json")
    fresh = run_eval(gold)
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["gold_match_rate"] == committed["gold_match_rate"]
    assert fresh["n_needs_review"] == committed["n_needs_review"]
