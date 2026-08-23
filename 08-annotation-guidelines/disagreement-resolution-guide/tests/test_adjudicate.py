"""Unit tests for the adjudication protocol."""
import pytest
from adjudicate import adjudicate, ordinal_distance


def test_ordinal_distance():
    assert ordinal_distance("positive", "positive", ["negative", "neutral", "positive"]) == 0
    assert ordinal_distance("negative", "positive", ["negative", "neutral", "positive"]) == 2
    assert ordinal_distance("neutral", "positive", ["negative", "neutral", "positive"]) == 1


def test_unanimous_needs_no_review():
    result = adjudicate(["positive", "positive", "positive"])
    assert result.final_label == "positive"
    assert result.agreement == "unanimous"
    assert result.disagreement_type == "none"
    assert not result.needs_review


def test_majority_near_miss_resolves_without_review():
    result = adjudicate(["positive", "positive", "neutral"])
    assert result.final_label == "positive"
    assert result.agreement == "majority"
    assert result.disagreement_type == "near_miss"
    assert not result.needs_review


def test_majority_opposite_end_dissent_is_flagged_despite_majority():
    result = adjudicate(["positive", "positive", "negative"])
    assert result.final_label == "positive"  # majority still resolves the label...
    assert result.disagreement_type == "true_disagreement"
    assert result.needs_review  # ...but a majority label doesn't excuse it from review


def test_three_way_split_has_no_final_label_and_is_escalated():
    result = adjudicate(["negative", "neutral", "positive"])
    assert result.final_label is None
    assert result.agreement == "split"
    assert result.needs_review


def test_near_miss_and_true_disagreement_are_symmetric_regardless_of_which_label_wins():
    near = adjudicate(["negative", "neutral", "negative"])
    assert near.disagreement_type == "near_miss"
    far = adjudicate(["negative", "positive", "negative"])
    assert far.disagreement_type == "true_disagreement"


def test_wrong_number_of_labels_raises():
    with pytest.raises(ValueError):
        adjudicate(["positive", "positive"])


def test_label_not_on_scale_raises():
    with pytest.raises(ValueError):
        adjudicate(["positive", "positive", "sideways"])
