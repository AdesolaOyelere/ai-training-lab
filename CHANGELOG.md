# Changelog

All notable changes to AI Training Lab are documented here. This project follows
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- JSONL validation now streams input, reports record and line counts, supports strict
  blank-line policy, bounds retained diagnostics, and offers structured JSON output.
- Dataset decontamination now validates record schemas and unique IDs, rejects invalid
  parameters at the library boundary, creates nested output directories, and writes
  results atomically to protect existing files from partial output.
- Added streaming `prepare-sft` with configurable field names and length limits,
  case-insensitive deduplication, messages-format output, atomic writes, and a complete
  per-stage provenance report.
- Added deterministic `split` with schema validation, conflicting-label detection,
  SHA-256 duplicate grouping, largest-remainder ratio allocation, leakage-safe outputs,
  and a committed split report.
- Added provider-agnostic `evaluate-tools` for strict catalog validation and separate
  tool-selection, argument-match, schema-validity, and full-pass metrics.
- Added `judge-pairs` for conservative order-swapped verdict aggregation with explicit
  consistency and position-bias reporting.
- Added `agreement` with duplicate-rating rejection, pair-level coverage and Cohen's
  kappa, plus Fleiss' kappa only for valid balanced annotation panels.
- Added `detect-injections` for bounded labeled or unlabeled JSONL scans, transparent
  signal categories, strict dataset validation, and classification metrics.
- Added a manifest-driven `run-eval` orchestrator with nested metric gates, SHA-256
  provenance, deterministic summaries, transactional report bundles, and CI-friendly
  pass/fail exit codes.

## [1.0.0] — 2026-12-02

### Added

- Fifty self-contained projects across evaluation, prompt engineering, preference data,
  safety, synthetic data, agents, fine-tuning, annotation, reasoning, and tooling.
- An installable `ai-training-lab` command with `validate`, `decontaminate`, and
  `test-all` workflows.
- A maturity model distinguishing educational projects, reusable baselines, and
  production-oriented tools.
- Eight audited flagship projects with explicit intended-use boundaries.
- Repository-wide isolated test orchestration for projects that intentionally reuse
  module names.
- GitHub Actions checks for lint, 50 isolated project suites, unified CLI tests,
  distribution builds, and clean-wheel installation.

### Verified

- 50 of 50 project suites pass.
- 361 project tests and 5 unified CLI tests pass.
- Wheel and source distributions build successfully on Python 3.11.
- All 50 metadata records and 74 local documentation links were audited successfully.

[1.0.0]: https://github.com/AdesolaOyelere/ai-training-lab/releases/tag/v1.0.0
[Unreleased]: https://github.com/AdesolaOyelere/ai-training-lab/compare/v1.0.0...HEAD
