# Flagship projects and maturity

The repository uses three maturity levels. They describe intended use, not code quality:

- **Educational** — a focused demonstration with small committed data.
- **Baseline** — a reusable evaluation starting point that needs domain-specific data or model integration.
- **Production-oriented** — defensive input handling, deterministic behaviour, CLI usability, and tests make it suitable for adaptation in real pipelines. This is not a warranty or a claim of universal fitness.

## Start here

| Project | Maturity | Why it is a flagship | Important boundary |
|---|---|---|---|
| [Dataset Decontamination](../07-finetuning/dataset-decontamination/) | Production-oriented | Indexed n-gram overlap with a measured naive comparison | Lexical overlap is not semantic leakage detection |
| [SFT Data Prep](../07-finetuning/sft-data-prep/) | Production-oriented | Streaming `prepare-sft` command, atomic messages output, and auditable cleaning stages | Thresholds must be tuned to the target dataset |
| [Leakage-Safe Split](../07-finetuning/train-val-split-stratified/) | Production-oriented | `split` command with duplicate grouping, conflicting-label rejection, and deterministic stratification | Normalized exact duplicates, not semantic duplicates |
| [JSONL Validator](../10-tooling/jsonl-validator/) | Production-oriented | CI-friendly schema, type, uniqueness, and syntax checks | Uses a deliberately small schema language |
| [Tool-Calling Eval](../06-agentic-tasks/tool-calling-eval-harness/) | Production-oriented | Installed `evaluate-tools` command separates selection, schema validity, and exact arguments | Requires a task-specific catalog and gold calls |
| [LLM-as-Judge Harness](../01-llm-evaluations/llm-as-judge-harness/) | Production-oriented | Installed `judge-pairs` command aggregates order swaps and quantifies position bias | Judge validity still depends on model and rubric |
| [Inter-Annotator Agreement](../03-rlhf-preference-data/inter-annotator-agreement/) | Production-oriented | Installed `agreement` command validates panels and reports pair coverage, Cohen, and Fleiss metrics | Agreement does not prove label correctness |
| [Prompt-Injection Detector](../04-red-teaming-safety/prompt-injection-detector/) | Production-oriented | Installed `detect-injections` command supports bounded scans and labeled evaluation | Pattern matching cannot cover novel attacks |

## Audit standard

Flagships were selected for clear public value, deterministic offline execution, committed examples, documented limitations, and unit-tested cores. Promotion to production-oriented additionally requires a practical command-line surface and failure behaviour suitable for automation. Future maturity changes should be justified by tests and documentation rather than project count.

## Integrated workflow

The installed `run-eval` command composes the four evaluation flagships into one
manifest-driven suite. It records content hashes, evaluates explicit minimum and
maximum metric gates, preserves reports for failed quality gates, and publishes output
directories transactionally. This is the recommended surface for CI and repeatable
model-release evaluation; the individual commands remain useful for exploration.
