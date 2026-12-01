# Hallucination Faithfulness Eval

A deterministic, claim-level baseline for answering: **is each statement in a model
response supported by the supplied source?** It produces an evidence trace rather than
only a score, so false positives and false negatives can be inspected directly.

## Approach

1. Split the response and source into sentence-like claims.
2. Find the source sentence with the greatest content-token coverage for each claim.
3. Require at least 75% coverage, with exact guards for numbers and negation polarity.
4. Report claim-level evidence, corpus faithfulness/hallucination rates, and—when gold
   labels are present—precision, recall, and F1 for hallucination detection.

This is an interpretable lexical baseline, not a general natural-language inference
system. Paraphrases with different vocabulary can be false negatives; a strong semantic
entailment model can replace the matcher while preserving the evaluation interface.

## Run

```bash
python run.py
python -m pytest
```

Custom data is JSONL with `source` and `response`; `id` and the Boolean list
`expected_supported` are optional:

```json
{"id":"example","source":"The trial enrolled 50 people.","response":"The trial enrolled 51 people.","expected_supported":[false]}
```

Use `--input`, `--output`, and `--threshold` to override the defaults. The committed
sample output is in `results/results.json`.

## Skills shown

- Claim-level evaluation design and evidence tracing
- Faithfulness and hallucination metrics
- Explicit handling of numeric and negation contradictions
- Reproducible, dependency-free Python with unit tests
