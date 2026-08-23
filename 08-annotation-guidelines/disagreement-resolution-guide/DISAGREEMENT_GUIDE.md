# Disagreement Resolution Guide

Protocol for adjudicating 3-annotator label disagreement on an ordinal scale
(here: sentiment, `negative < neutral < positive`). The same protocol
applies to any ordinal label set — a safety tier (`allow < caution < refuse`)
works the same way.

## The three cases

**1. Unanimous (3-of-3 agree).** Nothing to adjudicate. Take the label.

**2. Majority (2-of-3 agree).** Take the majority label — but don't stop
there. Look at how far the lone dissenting label sits from the majority on
the ordinal scale:

- **Near-miss** (distance = 1, e.g. two `positive` and one `neutral`): the
  dissent is *adjacent* to the majority. This is normal, expected
  disagreement — a borderline example that's genuinely close to a boundary.
  Resolve by majority, no review needed.
- **True disagreement** (distance ≥ 2, e.g. two `positive` and one
  `negative`): the dissent is at the *opposite end* of the scale from the
  majority. Two annotators agreeing doesn't make this safe to auto-resolve —
  a majority label with an opposite-end dissenter usually means the item is
  genuinely ambiguous (sarcasm, mixed sentiment) or one annotator
  misread it entirely. Take the majority label, but flag for senior review.

**3. Split (3-of-3 disagree, no majority).** There is no majority to fall
back on. Guessing which of the three labels is "right" isn't a defensible
adjudication — **escalate to a senior reviewer** rather than picking one.
`final_label` is `None` until a human resolves it.

## Why distance matters, not just majority

A raw majority vote (2-of-3 wins, always) treats "two `positive`s and one
`neutral`" the same as "two `positive`s and one `negative`." Those are not
the same situation: the first is an annotator being slightly more generous
at a fuzzy boundary; the second is one annotator seeing the *opposite*
sentiment from the other two, which is far more likely to mean the item
itself is ambiguous and worth a second look, not that annotator was simply
"wrong." Auto-resolving both identically hides the second case from review.

## Worked examples

| Labels | Case | Resolution |
|---|---|---|
| positive, positive, positive | unanimous | `positive`, no review |
| positive, positive, neutral | majority, near-miss | `positive`, no review |
| positive, positive, negative | majority, true disagreement | `positive`, **flagged for review** |
| negative, neutral, positive | split | `None`, **escalated** |
