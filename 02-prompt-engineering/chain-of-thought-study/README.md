# Chain-of-Thought Study

A paired ablation of direct-answer prompting versus explicit step-by-step prompting.
Both conditions answer the same reasoning items, so the report measures accuracy change,
condition-specific wins, and the extra response-token cost.

## Run

```bash
python run.py
python -m pytest
```

The committed dataset stores both responses to keep the experiment deterministic and
offline. Replace those fields with outputs from a model provider to run a live study;
keep model, temperature, sampling count, and item order fixed across conditions.

## Interpretation

The sample demonstrates a gain, not a universal claim: step-by-step prompting fixes two
items but harms one. Outputs are paired by item, and verbosity is reported alongside
accuracy so a small improvement is not treated as free.

## Skills shown

- Controlled prompt ablation design
- Paired outcome analysis
- Exact-answer normalization
- Accuracy-versus-token tradeoff reporting
