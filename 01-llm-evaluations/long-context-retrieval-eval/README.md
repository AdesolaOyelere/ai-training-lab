# Long-context Retrieval Eval

Grades exact needle retrieval and breaks accuracy down into early, middle, and late context-depth buckets. This keeps “lost in the middle” or end-of-context failures visible instead of hiding them in one average.

```bash
python run.py
python -m pytest
```

The committed dataset records normalized needle depth, expected answer, and candidate response. In a live harness, a provider would receive generated haystacks and produce those responses; grading remains deterministic and offline.
