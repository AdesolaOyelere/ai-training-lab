"""Adjudicate 3-annotator label disagreement on an ordinal label scale.

See DISAGREEMENT_GUIDE.md for the written protocol this implements. In
short: 3-of-3 agreement needs nothing; 2-of-3 agreement resolves by majority,
but the minority label's *distance* on the ordinal scale from the majority
still matters (a lone "neutral" against two "positive"s is a near-miss; a
lone "negative" against two "positive"s is a real disagreement even though a
majority exists); and a 3-way split has no majority to resolve to, so it's
always escalated rather than guessed.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

SENTIMENT_SCALE = ["negative", "neutral", "positive"]


@dataclass
class AdjudicationResult:
    final_label: str | None
    agreement: str  # "unanimous" | "majority" | "split"
    disagreement_type: str  # "none" | "near_miss" | "true_disagreement"
    needs_review: bool


def ordinal_distance(a: str, b: str, scale: list[str]) -> int:
    return abs(scale.index(a) - scale.index(b))


def adjudicate(labels: list[str], scale: list[str] = SENTIMENT_SCALE) -> AdjudicationResult:
    if len(labels) != 3:
        raise ValueError(f"expected exactly 3 annotator labels, got {len(labels)}")
    for label in labels:
        if label not in scale:
            raise ValueError(f"label {label!r} is not on the scale {scale}")

    counts = Counter(labels)

    if len(counts) == 1:
        return AdjudicationResult(
            final_label=labels[0], agreement="unanimous", disagreement_type="none", needs_review=False,
        )

    if len(counts) == 2:
        (majority_label, _), (minority_label, _) = counts.most_common(2)
        distance = ordinal_distance(majority_label, minority_label, scale)
        if distance <= 1:
            return AdjudicationResult(
                final_label=majority_label, agreement="majority",
                disagreement_type="near_miss", needs_review=False,
            )
        return AdjudicationResult(
            final_label=majority_label, agreement="majority",
            disagreement_type="true_disagreement", needs_review=True,
        )

    # len(counts) == 3: all three annotators picked different labels, no majority at all.
    return AdjudicationResult(
        final_label=None, agreement="split", disagreement_type="true_disagreement", needs_review=True,
    )
