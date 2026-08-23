# Dataset Decontamination

> Flag training examples that leak eval-benchmark content via n-gram overlap,
> and replace the naive pairwise scan with a one-pass inverted index — with
> the speedup measured on a synthetic corpus, not assumed.

**Category:** `07-finetuning` · **Skills:** data engineering, n-gram overlap, algorithmic complexity, Python

## Problem

Training on text that overlaps an eval benchmark inflates the eval score
without improving the model — the standard fix (used in GPT-3, Codex, and
most pretraining reports) is n-gram overlap detection: shingle every text
into overlapping windows of n words, and flag a train example when too much
of *its own* content also appears in the eval set. Doing this correctly at
scale is also a performance problem: a first-pass implementation that
re-derives the eval set's shingles inside the train loop is O(n_train ×
n_eval) and falls over on real corpus sizes.

## Approach

`decontam.py`:

- **`shingles(text, n)`** — word n-grams of normalized text.
- **`naive_decontaminate`** — the first-pass shape: for every train item, loop
  over every eval item and re-derive its shingles from scratch.
- **`decontaminate`** — builds one inverted index (`shingle -> eval ids`) over
  the eval set up front (`build_index`, O(n_eval)), then scores every train
  item against it with O(1) lookups (O(n_train) total).
- Both return identical `ContaminationResult`s — the index is purely a speed
  optimization, verified in tests, not a change in what counts as
  contaminated.
- A train item's **overlap score** is the fraction of *its own* shingles that
  appear anywhere in the eval index; it's flagged when that fraction clears
  `threshold` (default 0.5).

`benchmark.py` generates a synthetic corpus and times both implementations
against each other, asserting they still agree.

## How to run

```bash
python -m pytest
python run.py --report                     # committed train/eval sets
python benchmark.py --n-train 1500 --n-eval 200   # measure the speedup
```

## Sample output

10 train examples against a 4-item eval benchmark, n=6, threshold=0.5
(`results/results.json`):

```
train examples: 10
contaminated:   4 (40%)
```

| Train ID | Overlap | Contaminated | Matched eval IDs |
|---|---|---|---|
| `train-1` | 1.000 | True | eval-1 (exact copy) |
| `train-2` | 0.400 | **False** | eval-2 (paraphrased — evades detection) |
| `train-3` | 0.800 | True | eval-3 (near-verbatim, reworded lead-in) |
| `train-7` | 0.500 | True | eval-1 (eval text pasted, then extended) |
| others | 0.000 | False | — |

`train-2` is the honest limitation, left in on purpose: it's a real
paraphrase of `eval-2` that a person would call contaminated, but it shares
only 4 of its 10 six-word windows with the eval text, landing under the 0.5
threshold. N-gram overlap catches copy-paste and light edits; it does not
catch a genuine rewrite — that needs embedding similarity, which is a
different (and heavier) tool.

Benchmark at 1,500 train × 200 eval synthetic items (`results/benchmark.json`):

```json
{
  "naive_seconds": 12.5025,
  "indexed_seconds": 0.0134,
  "speedup_x": 934.9,
  "results_match": true
}
```

## What this demonstrates

- A concrete instance of the O(n·m) → O(n+m) fix — precompute once, reuse via
  lookup — applied to a real data-engineering problem, with the before/after
  timed rather than asserted.
- A correctness invariant (naive and indexed implementations must agree)
  enforced by tests, so the optimization can't silently change results.
- An honest account of the technique's limits: what n-gram overlap catches
  (copy-paste, light edits) and what it doesn't (genuine paraphrase).
