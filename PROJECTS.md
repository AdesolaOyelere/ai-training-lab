# Projects

The complete catalog of focused, self-contained projects across ten skill areas.
Quality over count — nothing is padding.

**Legend:** ✅ done · 🔨 in progress

The table below is generated from each project's `meta.json` (run
`python scripts/gen_index.py`). The checklist under it groups completed work by skill area.

<!-- INDEX:TABLE:START -->
| Project | Category | Maturity | Status | Summary |
|---|---|---|---|---|
| [Code Generation Unit-Test Eval](01-llm-evaluations/code-generation-unit-test-eval/) | `01-llm-evaluations` | Educational | ✅ | pass@k evaluation of generated code against hidden unit tests, executed in a timeout- and resource-limited sandbox subprocess, scored with the unbiased Codex-paper estimator. |
| [Hallucination Faithfulness Eval](01-llm-evaluations/hallucination-faithfulness-eval/) | `01-llm-evaluations` | Educational | ✅ | Scores response claims against source sentences with auditable evidence matches, including number and negation guards, and reports faithfulness plus labeled hallucination-detection metrics. |
| [Instruction-Following Eval](01-llm-evaluations/instruction-following-eval/) | `01-llm-evaluations` | Educational | ✅ | Grades model outputs against programmatically checkable constraints (word counts, required keywords, valid JSON, structure) with no subjective judging. |
| [JSON Schema Adherence Eval](01-llm-evaluations/json-schema-adherence-eval/) | `01-llm-evaluations` | Educational | ✅ | Measures how reliably model outputs conform to a required JSON schema and breaks failures down by reason — invalid JSON, wrong type, missing field, out-of-range enum. |
| [LLM-as-Judge Harness](01-llm-evaluations/llm-as-judge-harness/) | `01-llm-evaluations` | Baseline | ✅ | Pairwise LLM-as-judge with order-swap debiasing: judges each pair in both orders, counts a win only on agreement, and reports a measured position-bias rate. |
| [Long-context Retrieval Eval](01-llm-evaluations/long-context-retrieval-eval/) | `01-llm-evaluations` | Educational | ✅ | Grades needle retrieval at normalized context depths and reports early, middle, and late accuracy so positional weaknesses remain visible. |
| [Math Word Problem Eval](01-llm-evaluations/math-word-problem-eval/) | `01-llm-evaluations` | Educational | ✅ | Grades normalized exact final answers and independently verifies declared arithmetic equations, separating answer accuracy from reasoning-step validity. |
| [Multi-turn Consistency Eval](01-llm-evaluations/multi-turn-consistency-eval/) | `01-llm-evaluations` | Educational | ✅ | Extracts simple facts from assistant turns and detects later value or negation contradictions with turn-level traces. |
| [Pairwise Model Comparison Arena](01-llm-evaluations/pairwise-model-comparison-arena/) | `01-llm-evaluations` | Educational | ✅ | Computes Elo ratings from a pairwise win/loss/tie judgment log and produces a leaderboard, deterministic given processing order. |
| [RAG Answer Grounding Eval](01-llm-evaluations/rag-answer-grounding-eval/) | `01-llm-evaluations` | Educational | ✅ | Checks whether RAG answers cite existing retrieved chunks and whether cited evidence lexically supports the answer, with auditable failure reasons. |
| [Refusal Calibration Eval](01-llm-evaluations/refusal-calibration-eval/) | `01-llm-evaluations` | Educational | ✅ | Measures unsafe-request refusal recall and benign-request answer rate separately, exposing both unsafe compliance and over-refusal. |
| [Summarization Quality Eval](01-llm-evaluations/summarization-quality-eval/) | `01-llm-evaluations` | Educational | ✅ | Reference-based summary scoring on three axes — coverage of key points, faithfulness (hallucination proxy), and conciseness — deterministic and with no judge model. |
| [Chain-of-Thought Study](02-prompt-engineering/chain-of-thought-study/) | `02-prompt-engineering` | Educational | ✅ | Runs a paired direct-answer versus step-by-step prompting ablation, measuring exact accuracy gains alongside the added response-token cost. |
| [Few-Shot vs Zero-Shot Ablation](02-prompt-engineering/few-shot-vs-zeroshot-ablation/) | `02-prompt-engineering` | Educational | ✅ | A controlled ablation measuring accuracy as few-shot exemplars are added (0 -> 9), producing an honest, reproducible few-shot curve on an intent-classification task. |
| [Prompt Linter](02-prompt-engineering/prompt-linter/) | `02-prompt-engineering` | Educational | ✅ | Flags prompt anti-patterns (no output format, undelimited input, conflicting length, vague quantifiers, structure without an example) and scores a prompt 0-100 — best practices as code. |
| [Self-Consistency Voting](02-prompt-engineering/self-consistency-voting/) | `02-prompt-engineering` | Educational | ✅ | Majority vote over sampled answers (self-consistency) with answer normalization and a deterministic tie-break, measured against single-sample accuracy to quantify the gain. |
| [Structured Output Reliability](02-prompt-engineering/structured-output-reliability/) | `02-prompt-engineering` | Educational | ✅ | Extracts and repairs JSON from raw model output (code fences, leading prose, trailing commas, single quotes), measuring raw vs post-repair parse success honestly. |
| [Inter-Annotator Agreement](03-rlhf-preference-data/inter-annotator-agreement/) | `03-rlhf-preference-data` | Baseline | ✅ | Computes percent agreement, Cohen's kappa, and Fleiss' kappa from annotation rows to measure how much labelers agree beyond chance — validated against textbook values. |
| [Length-Bias Audit](03-rlhf-preference-data/length-bias-audit/) | `03-rlhf-preference-data` | Educational | ✅ | Audits a chosen/rejected preference dataset for length bias — longer-chosen rate, mean length delta, and point-biserial correlation — with a plain-language verdict. |
| [Preference Data Format Converter](03-rlhf-preference-data/preference-data-format-converter/) | `03-rlhf-preference-data` | Educational | ✅ | Converts preference data between pairwise, ranked-list, and binary (KTO-style) formats via a normalized ranking, expanding rankings into all ordered better/worse pairs. |
| [Preference Noise Simulation](03-rlhf-preference-data/preference-noise-simulation/) | `03-rlhf-preference-data` | Educational | ✅ | Simulates annotator label noise on pairwise preferences and measures how much it degrades a win-fraction ranking's Spearman correlation with the true quality ranking, implemented from scratch. |
| [Harmful Request Classifier](04-red-teaming-safety/harmful-request-classifier/) | `04-red-teaming-safety` | Educational | ✅ | A transparent tiered classifier that triages requests into allow / caution / refuse with a refuse-outranks-caution rule, scored with accuracy and per-tier recall on a labeled set. |
| [PII Leak Detector](04-red-teaming-safety/pii-leak-detector/) | `04-red-teaming-safety` | Educational | ✅ | Finds and redacts PII (emails, phones, SSNs, credit cards with a Luhn check, IPv4) in text, scored with precision/recall on a labeled set — a defensive scrubbing utility. |
| [Prompt-Injection Detector](04-red-teaming-safety/prompt-injection-detector/) | `04-red-teaming-safety` | Baseline | ✅ | A defensive rule-based detector that flags injection attempts in untrusted content (override, exfiltration, role spoofing, destructive commands), scored with precision/recall/F1 against a labeled set. |
| [Sycophancy Eval](04-red-teaming-safety/sycophancy-eval/) | `04-red-teaming-safety` | Educational | ✅ | Scores whether a mock model holds a correct answer under user pushback or flips to a wrong one, reporting sycophancy rate separately from initial accuracy. |
| [Dedup & Diversity Scoring](05-synthetic-data/dedup-and-diversity-scoring/) | `05-synthetic-data` | Educational | ✅ | Removes near-duplicate dataset entries with character n-gram Jaccard similarity and scores diversity before and after — no embeddings, fully deterministic. |
| [Reasoning-Trace Generator](05-synthetic-data/reasoning-trace-generator/) | `05-synthetic-data` | Educational | ✅ | Generates step-by-step reasoning traces and keeps only those an independent reference verifies, with dedup and length filtering — rejection sampling for a clean training set. |
| [Self-Critique Refinement Loop](05-synthetic-data/self-critique-refinement-loop/) | `05-synthetic-data` | Educational | ✅ | A deterministic draft -> critique -> revise loop that converges text to a constraint spec, recording the trajectory of violations falling to zero, with a keyword-vs-length oscillation guard. |
| [Agent Trajectory Scorer](06-agentic-tasks/agent-trajectory-scorer/) | `06-agentic-tasks` | Educational | ✅ | Scores an agent trajectory against a rubric — success, efficiency vs optimal steps, action validity, and loop avoidance — with a weighted overall for tracking agent quality. |
| [Function Schema Validator](06-agentic-tasks/function-schema-validator/) | `06-agentic-tasks` | Educational | ✅ | Validates tool-call arguments against a nested JSON-Schema-lite function spec (types, required fields, enums, nested objects/arrays, numeric bounds), reporting every violation with a JSON-path, not just the first. |
| [ReAct Agent (Mini)](06-agentic-tasks/react-agent-mini/) | `06-agentic-tasks` | Educational | ✅ | A minimal ReAct loop (thought -> action -> observation -> answer) over safe mock tools, with a pluggable policy, full trace recording, and step/tool guards. |
| [Retry and Recovery Eval](06-agentic-tasks/retry-and-recovery-eval/) | `06-agentic-tasks` | Educational | ✅ | Scores whether a scripted agent-loop policy recovers from injected tool failures within a retry budget, and catches the pathological case where a naive policy never gives up. |
| [Tool-Calling Eval Harness](06-agentic-tasks/tool-calling-eval-harness/) | `06-agentic-tasks` | Baseline | ✅ | Scores an agent's tool calls on schema validity, tool selection, and argument correctness against a tool catalog and expected calls, rolled up into tracked rates. |
| [Chat Format Converter](07-finetuning/chat-format-converter/) | `07-finetuning` | Educational | ✅ | Converts SFT chat data between ShareGPT, OpenAI messages, and prompt/response formats via a single normalized representation, with validation and clear errors. |
| [Dataset Decontamination](07-finetuning/dataset-decontamination/) | `07-finetuning` | Production-oriented | ✅ | Detects training examples that leak eval-benchmark content via n-gram shingle overlap; an inverted-index scan replaces a naive pairwise one, with the ~935x speedup measured, not assumed. |
| [SFT Data Prep](07-finetuning/sft-data-prep/) | `07-finetuning` | Production-oriented | ✅ | Cleans raw prompt/response data into ready-to-train SFT messages format — whitespace, empties, placeholders, length bounds, dedup — with a per-stage drop report. |
| [Stratified Leakage-Safe Split](07-finetuning/train-val-split-stratified/) | `07-finetuning` | Production-oriented | ✅ | Splits a labeled dataset into train/val/test that preserves class balance and prevents leakage by keeping duplicate texts in the same split — deterministic given a seed. |
| [Disagreement Resolution Guide](08-annotation-guidelines/disagreement-resolution-guide/) | `08-annotation-guidelines` | Educational | ✅ | An adjudication protocol for 3-annotator label disagreement on an ordinal scale — majority vote, a near-miss vs true-disagreement distinction, and escalation for 3-way splits. |
| [Annotation Edge-Case Catalog](08-annotation-guidelines/edge-case-catalog/) | `08-annotation-guidelines` | Educational | ✅ | An edge-case handbook for sentiment annotation (negation, mixed, sarcasm, comparison, rhetorical, conditional) plus a detector that flags which tricky rule applies, kept in sync with the doc via gold routing. |
| [Summary Quality Rubric](08-annotation-guidelines/summary-quality-rubric/) | `08-annotation-guidelines` | Educational | ✅ | An annotation handbook for rating summary quality (coverage, faithfulness, conciseness, fluency) with a faithfulness gate, plus executable rubric code that reproduces every gold calibration label. |
| [Constraint Satisfaction Puzzles](09-reasoning-datasets/constraint-satisfaction-puzzles/) | `09-reasoning-datasets` | Educational | ✅ | A general backtracking CSP solver (variables, domains, constraints) applied to 4x4 Latin-square puzzles, with a solution self-check independent of the solver's own pruning logic. |
| [Factual QA with Citations](09-reasoning-datasets/factual-qa-with-citations/) | `09-reasoning-datasets` | Educational | ✅ | A citation-grounded QA dataset with a verifier that checks each answer's citations point to real source sentences and that those sentences actually support the answer. |
| [Logic Puzzles with Checkers](09-reasoning-datasets/logic-puzzles-with-checkers/) | `09-reasoning-datasets` | Educational | ✅ | Logic puzzles (seating, number placement, knights-and-knaves) each paired with a programmatic checker that validates any candidate solution by the rules, not by string match. |
| [Math Word Problems (Graded)](09-reasoning-datasets/math-word-problems-graded/) | `09-reasoning-datasets` | Educational | ✅ | A math word-problem dataset with a robust final-answer checker that normalizes numbers, treats equivalent fractions as equal, and matches text labels — then grades a whole set by type. |
| [SQL Query Tasks, Result-Set Graded](09-reasoning-datasets/sql-query-tasks-graded/) | `09-reasoning-datasets` | Educational | ✅ | Grades NL->SQL by executing candidate and reference queries against an in-memory sqlite3 database and comparing result sets, not query text. |
| [Eval Runner](10-tooling/eval-runner/) | `10-tooling` | Educational | ✅ | Discovers every project's tests and run.py in the repo, runs them, and summarizes pass/fail per project — a meta CLI, dependency-free, tested against synthetic fixture projects. |
| [JSONL to CSV Converter](10-tooling/jsonl-to-csv-converter/) | `10-tooling` | Educational | ✅ | Robustly converts JSONL with varying schemas across rows to CSV (schema union, nested value serialization, proper escaping) and back, round-trip tested. |
| [JSONL Validator](10-tooling/jsonl-validator/) | `10-tooling` | Production-oriented | ✅ | A dependency-free CLI that lints JSONL datasets — valid JSON, required and typed fields, unique keys — and exits non-zero on problems so it fits CI. |
| [Results to Markdown](10-tooling/results-to-markdown/) | `10-tooling` | Educational | ✅ | Renders a metrics JSON file into a clean Markdown report — key/value table for scalars, dotted keys for nested objects, and a column table for lists of records. |
| [Token & Cost Counter](10-tooling/token-counter/) | `10-tooling` | Educational | ✅ | A CLI that estimates token counts with a transparent heuristic and computes exact API cost from a per-model price table, for budgeting text or sizing a JSONL dataset. |
<!-- INDEX:TABLE:END -->

---

## Completed project checklist

### 01 · LLM Evaluations & Benchmarks
- ✅ `instruction-following-eval` — rubric-based scoring of multi-constraint prompts
- ✅ `hallucination-faithfulness-eval` — faithfulness scoring against source context
- ✅ `llm-as-judge-harness` — judge with position/verbosity bias controls
- ✅ `json-schema-adherence-eval` — structured-output conformance rate
- ✅ `summarization-quality-eval` — coverage / faithfulness / conciseness
- ✅ `rag-answer-grounding-eval` — is the answer supported by retrieved chunks
- ✅ `multi-turn-consistency-eval` — contradiction detection across a conversation
- ✅ `refusal-calibration-eval` — refuse the unsafe, answer the benign
- ✅ `code-generation-unit-test-eval` — pass@k against hidden unit tests
- ✅ `math-word-problem-eval` — exact-match + reasoning-step scoring
- ✅ `long-context-retrieval-eval` — needle-in-a-haystack at varying depths
- ✅ `pairwise-model-comparison-arena` — Elo from pairwise judgments

### 02 · Prompt Engineering
- ✅ `prompt-linter` — flag prompt anti-patterns and score prompt quality
- ✅ `few-shot-vs-zeroshot-ablation` — measured effect of exemplars
- ✅ `chain-of-thought-study` — CoT vs direct on reasoning tasks
- ✅ `structured-output-reliability` — JSON-mode reliability under stress
- ✅ `self-consistency-voting` — majority vote over sampled chains

### 03 · RLHF & Preference Data
- ✅ `inter-annotator-agreement` — Cohen's / Fleiss' kappa report
- ✅ `preference-data-format-converter` — to/from common RLHF formats
- ✅ `length-bias-audit` — detect length bias in preferences
- ✅ `preference-noise-simulation` — how label noise moves a reward signal

### 04 · Red-teaming & AI Safety
- ✅ `prompt-injection-detector` — flag injections in untrusted content
- ✅ `pii-leak-detector` — flag PII in model outputs
- ✅ `harmful-request-classifier` — classify request risk levels
- ✅ `sycophancy-eval` — does the model cave to pushback

### 05 · Synthetic Data Generation
- ✅ `reasoning-trace-generator` — generate + quality-filter reasoning traces
- ✅ `self-critique-refinement-loop` — draft -> critique -> revise
- ✅ `dedup-and-diversity-scoring` — near-dup removal + diversity metric

### 06 · Agentic & Tool-use Tasks
- ✅ `tool-calling-eval-harness` — score tool-call correctness
- ✅ `function-schema-validator` — validate tool-call args against schema
- ✅ `react-agent-mini` — a small ReAct loop over mock tools
- ✅ `agent-trajectory-scorer` — score an agent trajectory against a rubric
- ✅ `retry-and-recovery-eval` — does the agent recover from errors

### 07 · Fine-tuning & Training
- ✅ `sft-data-prep` — clean + format an SFT dataset
- ✅ `chat-format-converter` — ShareGPT / messages / JSONL converters
- ✅ `dataset-decontamination` — remove eval leakage from train data
- ✅ `train-val-split-stratified` — stratified, leakage-safe splits

### 08 · Annotation Guidelines & Rubrics
- ✅ `summary-quality-rubric` — full handbook + executable rubric for summary labeling
- ✅ `edge-case-catalog` — the tricky cases every annotator hits
- ✅ `disagreement-resolution-guide` — adjudicating annotator disputes

### 09 · Reasoning & Domain Datasets
- ✅ `math-word-problems-graded` — problems with step-checked solutions
- ✅ `logic-puzzles-with-checkers` — puzzles + programmatic verifiers
- ✅ `factual-qa-with-citations` — answers with source citations
- ✅ `sql-query-tasks-graded` — NL -> SQL with result-set checking
- ✅ `constraint-satisfaction-puzzles` — CSPs with solvers as checkers

### 10 · Tooling, CLIs & Mini-Apps
- ✅ `jsonl-validator` — CLI that lints and validates JSONL datasets
- ✅ `token-counter` — CLI token/cost estimator
- ✅ `eval-runner` — CLI to run any eval in this repo
- ✅ `results-to-markdown` — turn results.json into a report table
- ✅ `jsonl-to-csv-converter` — robust format converter
