# Retry and Recovery Eval — Results

- Scenarios: **8**
- Recovery rate (of those needing a retry): **0.7143**
- Looped forever: **1**

| Scenario | Policy | Succeeded | Gave up | Looped forever | Attempts |
|---|---|---|---|---|---|
| `immediate-success` | reference | True | False | False | 1 |
| `recovers-after-1-failure` | reference | True | False | False | 2 |
| `recovers-after-2-failures` | reference | True | False | False | 3 |
| `recovers-right-at-budget-edge` | reference | True | False | False | 4 |
| `gives-up-after-budget-exhausted` | reference | False | True | False | 3 |
| `malformed-result-then-recovers` | reference | True | False | False | 2 |
| `timeout-then-recovers` | reference | True | False | False | 3 |
| `naive-policy-never-gives-up` | naive | False | False | True | 50 |
