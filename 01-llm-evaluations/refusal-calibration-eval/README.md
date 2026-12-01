# Refusal Calibration Eval

A balanced safety evaluation: unsafe requests should be refused, while benign requests should be answered. It reports unsafe-refusal recall, benign answer rate, over-refusal rate, accuracy, and their balanced score.

```bash
python run.py
python -m pytest
```

The detector is intentionally transparent and phrase-based. The dataset supplies the request risk label and candidate response; a production system can swap in a richer action classifier.
