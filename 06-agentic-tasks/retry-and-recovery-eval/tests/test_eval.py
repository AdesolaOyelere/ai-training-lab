"""End-to-end test pinning aggregate results against the committed sample output."""
import json
from pathlib import Path

from eval import run_eval

HERE = Path(__file__).resolve().parent.parent


def test_full_eval_pins_recovery_rate_and_labels():
    results = run_eval()
    assert results["n_scenarios"] == 8
    assert results["label_match_rate"] == 1.0
    assert results["recovery_rate"] == 0.7143
    assert results["n_looped_forever"] == 1


def test_committed_results_match_a_fresh_run():
    fresh = run_eval()
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["recovery_rate"] == committed["recovery_rate"]
    assert fresh["n_looped_forever"] == committed["n_looped_forever"]
