# Math Word Problem Eval

Separates two questions often collapsed into one score: is the final answer correct, and are the written arithmetic steps valid? Exact `Fraction` arithmetic treats equivalent fractions and terminating decimals equally without floats.

```bash
python run.py
python -m pytest
```

Responses label their result as `Answer:` or `Final answer:`. Parseable arithmetic lines are checked independently, and invalid line numbers are preserved for diagnosis.
