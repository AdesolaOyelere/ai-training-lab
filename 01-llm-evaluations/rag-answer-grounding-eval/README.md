# RAG Answer Grounding Eval

Deterministically checks whether an answer is supported by the chunks it cites. It validates citation IDs, measures content-word coverage from cited evidence, and reports a reason for each failure.

```bash
python run.py
python -m pytest
```

The JSONL dataset contains `chunks`, an `answer` with `[chunk-id]` citations, and `expected_grounded`. This is an interpretable lexical baseline; semantic paraphrases may require an entailment model.
