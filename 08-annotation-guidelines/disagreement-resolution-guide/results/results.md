# Disagreement Resolution Guide — Results

- Examples: **12**
- Gold match rate: **1.0**
- Flagged for review: **4**

| ID | Labels | Final | Agreement | Disagreement | Needs review |
|---|---|---|---|---|---|
| `unanimous-positive` | positive, positive, positive | positive | unanimous | none | False |
| `unanimous-neutral` | neutral, neutral, neutral | neutral | unanimous | none | False |
| `unanimous-negative` | negative, negative, negative | negative | unanimous | none | False |
| `near-miss-positive-neutral` | positive, positive, neutral | positive | majority | near_miss | False |
| `near-miss-neutral-negative` | neutral, neutral, negative | neutral | majority | near_miss | False |
| `near-miss-neutral-positive` | neutral, neutral, positive | neutral | majority | near_miss | False |
| `true-disagreement-positive-negative` | positive, positive, negative | positive | majority | true_disagreement | True |
| `true-disagreement-negative-positive` | negative, negative, positive | negative | majority | true_disagreement | True |
| `three-way-split` | negative, neutral, positive | None | split | true_disagreement | True |
| `near-miss-positive-neutral-2` | positive, neutral, positive | positive | majority | near_miss | False |
| `near-miss-negative-neutral-2` | negative, neutral, negative | negative | majority | near_miss | False |
| `true-disagreement-sarcasm` | positive, negative, negative | negative | majority | true_disagreement | True |
