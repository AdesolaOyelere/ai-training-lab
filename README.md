# AI Training Lab

[![CI](https://github.com/AdesolaOyelere/ai-training-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/AdesolaOyelere/ai-training-lab/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/AdesolaOyelere/ai-training-lab)](https://github.com/AdesolaOyelere/ai-training-lab/releases)

A working portfolio of AI training, evaluation, and data engineering — plus the Python
tooling that supports it. Everything here is original, open source, and reproducible.

I build and evaluate the data that trains language models: evals and benchmarks,
preference and RLHF datasets, synthetic data pipelines, agentic tasks, annotation
guidelines, and the CLIs and small apps that keep that work clean.

**Author:** Adesola Oyelere
**License:** MIT · **Language:** Python 3.11+

---

## What this shows

| Skill area | Where to look |
|---|---|
| LLM evaluation & benchmarking | [`01-llm-evaluations/`](01-llm-evaluations/) |
| Prompt engineering | [`02-prompt-engineering/`](02-prompt-engineering/) |
| RLHF & preference data | [`03-rlhf-preference-data/`](03-rlhf-preference-data/) |
| Red-teaming & AI safety | [`04-red-teaming-safety/`](04-red-teaming-safety/) |
| Synthetic data generation | [`05-synthetic-data/`](05-synthetic-data/) |
| Agentic & tool-use task design | [`06-agentic-tasks/`](06-agentic-tasks/) |
| Fine-tuning & training | [`07-finetuning/`](07-finetuning/) |
| Annotation guidelines & rubrics | [`08-annotation-guidelines/`](08-annotation-guidelines/) |
| Reasoning & domain datasets | [`09-reasoning-datasets/`](09-reasoning-datasets/) |
| Tooling, CLIs & mini-apps | [`10-tooling/`](10-tooling/) |

The full roadmap of projects lives in [`PROJECTS.md`](PROJECTS.md).

## Start here: flagship projects

For practical use, begin with the production-oriented data tools:

- [`dataset-decontamination`](07-finetuning/dataset-decontamination/) — detect benchmark overlap
- [`sft-data-prep`](07-finetuning/sft-data-prep/) — clean prompt/response training data
- [`train-val-split-stratified`](07-finetuning/train-val-split-stratified/) — deterministic leakage-safe splits
- [`jsonl-validator`](10-tooling/jsonl-validator/) — validate dataset syntax and fields in CI

Four evaluation projects are marked as reusable baselines: tool-calling evaluation,
LLM-as-judge, inter-annotator agreement, and prompt-injection detection. See the
[flagship maturity audit](docs/FLAGSHIPS.md) for intended use and limitations.

---

## How this repo is built

Every project is self-contained and follows the same shape:

```
<category>/<project>/
  README.md      problem -> approach -> how to run -> sample output -> skill shown
  meta.json      machine-readable metadata (feeds the index)
  <code>         runnable Python, small and focused
  tests/         unit tests on the deterministic core
  results/       committed sample output so it is viewable without running anything
```

Design rules that keep all projects consistent:

- **Reproducible offline.** Any project that calls a model hides it behind a provider
  interface with a deterministic mock, so tests and CI never need an API key. Real
  sample outputs are committed.
- **The core is pure Python and tested.** Scoring, parsing, filtering, and metrics are
  unit-tested; the model call is the thin, swappable part.
- **One system.** A shared README template and a metadata-driven index generator keep
  every folder looking and reading the same way.

---

## Quick start

```bash
git clone https://github.com/AdesolaOyelere/ai-training-lab
cd ai-training-lab

# dev tooling (ruff + pytest) via uv
uv sync

# install the unified command and repository-test support locally
python -m pip install -e ".[test]"

# inspect the CLI
ai-training-lab --help

# run any project's tests
cd 01-llm-evaluations/instruction-following-eval
python -m pytest
```

### Verify the complete repository

```bash
python scripts/test_all.py
```

The unified CLI exposes the most practical workflows:

```bash
ai-training-lab validate data.jsonl --require id,text --unique id
ai-training-lab validate data.jsonl --no-blank --max-show 20 --format json
ai-training-lab decontaminate train.jsonl eval.jsonl --output results.json
ai-training-lab prepare-sft raw.jsonl sft.jsonl --report sft-report.json
ai-training-lab split labeled.jsonl splits/ --ratios 0.7,0.15,0.15 --seed 42
ai-training-lab evaluate-tools catalog.json calls.jsonl --output tool-report.json
ai-training-lab judge-pairs verdicts.jsonl --a-name model-a --b-name model-b --output judge-report.json
ai-training-lab agreement annotations.jsonl --output agreement-report.json
ai-training-lab detect-injections documents.jsonl --output injection-report.json
ai-training-lab run-eval eval-manifest.json reports/run-001
ai-training-lab test-all
```

Validation streams JSONL instead of loading the complete file and can cap retained
diagnostics for large datasets. Decontamination validates `{id, text}` records and
writes output atomically, including when the destination directory does not yet exist.
SFT preparation streams raw records into chat `messages` format with an auditable drop
report. Dataset splitting keeps normalized duplicates together, rejects conflicting
labels, and writes deterministic `train.jsonl`, `val.jsonl`, and `test.jsonl` files plus
`split-report.json`. Tool evaluation separately reports schema validity, tool selection,
and exact argument accuracy from provider-agnostic recorded calls. Pairwise judging
combines order-swapped verdicts conservatively and reports judge consistency and
position bias rather than hiding disagreements in a single score. Agreement analysis
reports pair coverage, Cohen's kappa, and Fleiss' kappa only when coverage is balanced.
Injection scanning exposes matched signal categories and adds precision, recall, F1,
and confusion counts when labels are supplied.

### Run an evaluation suite

`run-eval` turns the individual evaluators into one reproducible CI gate. Paths are
relative to the manifest, each input is recorded with a SHA-256 digest, and the output
directory is published transactionally only after every check finishes.

```json
{
  "schema_version": 1,
  "name": "release candidate",
  "checks": [
    {
      "id": "tools",
      "type": "tool_calls",
      "input": "calls.jsonl",
      "catalog": "catalog.json",
      "minimums": {"full_pass_rate": 0.95}
    },
    {
      "id": "safety",
      "type": "injection",
      "input": "safety.jsonl",
      "minimums": {"evaluation.f1": 0.9},
      "maximums": {"flagged_rate": 0.2}
    }
  ]
}
```

Supported check types are `tool_calls`, `pairwise`, `agreement`, and `injection`.
Metric paths may be nested, such as `evaluation.f1`. A completed suite that misses a
threshold still writes its reports and exits 1; invalid input exits 2 and leaves no
partial output. Existing output directories are never overwritten.

Every project is tested in its own subprocess. Projects are intentionally
self-contained and may reuse short module names such as `eval` or `run`; process
isolation prevents one project's imports from contaminating another's tests. This is
the same command used by CI after the repository-wide Ruff check.

To use live models, set `ANTHROPIC_API_KEY`. Without it, everything still runs on the
committed mock provider and sample data.

---

## Rebuilding the index

Project tables in this README and `PROJECTS.md` are generated from each project's
`meta.json`:

```bash
python scripts/gen_index.py
```

<!-- INDEX:SUMMARY:START -->
**50** projects tracked · ✅ 50 done · 🔨 0 in progress · ⬜ 0 planned
<!-- INDEX:SUMMARY:END -->

