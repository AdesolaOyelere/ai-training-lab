"""End-to-end test pinning the noise-vs-correlation trend against committed results."""
import json
from pathlib import Path

from eval import run_eval

HERE = Path(__file__).resolve().parent.parent


def test_full_eval_shows_monotonic_degradation():
    results = run_eval()
    assert results["n_candidates"] == 10
    assert results["monotonic_non_increasing"]
    correlations = [r["mean_spearman_correlation"] for r in results["rows"]]
    assert correlations[0] == 1.0  # zero noise: exact recovery of the true ranking
    assert correlations[-1] < correlations[0]  # highest noise level is clearly worse


def test_committed_results_match_a_fresh_run():
    fresh = run_eval()
    committed = json.loads((HERE / "results" / "results.json").read_text())
    fresh_corrs = [r["mean_spearman_correlation"] for r in fresh["rows"]]
    committed_corrs = [r["mean_spearman_correlation"] for r in committed["rows"]]
    assert fresh_corrs == committed_corrs
