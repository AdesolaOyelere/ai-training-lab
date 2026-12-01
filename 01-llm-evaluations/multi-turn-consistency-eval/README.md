# Multi-turn Consistency Eval

Tracks simple subject/value facts across assistant turns and flags later contradictions, including negation reversals. User claims are excluded so the evaluator measures the assistant rather than treating user corrections as model commitments.

```bash
python run.py
python -m pytest
```

This deterministic baseline targets explicit copular facts; production evaluation can replace extraction with structured model output while preserving the scoring trace.
