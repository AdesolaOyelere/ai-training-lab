"""End-to-end tests: the committed train/eval sets score as expected, and the
benchmark's naive and indexed paths agree on a synthetic corpus (speed is not
asserted here beyond "not slower," to avoid flaky timing thresholds — the
real, measured speedup is committed in results/benchmark.json).
"""
import json
from pathlib import Path

from benchmark import make_corpus
from decontam import decontaminate, naive_decontaminate, summarize
from run import load

HERE = Path(__file__).resolve().parent.parent


def test_committed_dataset_pins_contamination_summary():
    train_items = load(str(HERE / "train.jsonl"))
    eval_items = load(str(HERE / "eval_benchmark.jsonl"))
    results = decontaminate(train_items, eval_items, n=6, threshold=0.5)
    summary = summarize(results)

    assert summary["n_train"] == 10
    assert summary["n_contaminated"] == 4
    assert summary["contaminated_ids"] == ["train-1", "train-3", "train-6", "train-7"]


def test_committed_results_match_a_fresh_run():
    train_items = load(str(HERE / "train.jsonl"))
    eval_items = load(str(HERE / "eval_benchmark.jsonl"))
    fresh = summarize(decontaminate(train_items, eval_items, n=6, threshold=0.5))
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh["n_contaminated"] == committed["n_contaminated"]
    assert fresh["contaminated_ids"] == committed["contaminated_ids"]


def test_naive_and_indexed_agree_on_synthetic_corpus():
    train_items, eval_items = make_corpus(
        n_train=80, n_eval=20, contamination_rate=0.2, seed=1
    )
    naive = naive_decontaminate(train_items, eval_items, n=5)
    indexed = decontaminate(train_items, eval_items, n=5)
    assert naive == indexed
    # a corpus built with a nonzero contamination rate should produce some flags
    assert summarize(indexed)["n_contaminated"] > 0


def test_indexed_is_not_slower_than_naive():
    import time

    train_items, eval_items = make_corpus(n_train=200, n_eval=60, contamination_rate=0.1, seed=2)

    t0 = time.perf_counter()
    naive_decontaminate(train_items, eval_items, n=5)
    t1 = time.perf_counter()
    decontaminate(train_items, eval_items, n=5)
    t2 = time.perf_counter()

    assert (t2 - t1) <= (t1 - t0)
