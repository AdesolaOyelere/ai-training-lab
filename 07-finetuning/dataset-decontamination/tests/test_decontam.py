"""Unit tests for shingling, scoring, and the two decontamination implementations.

The core invariant under test: the indexed implementation is an optimization,
not a behavior change — it must agree with the naive one on every input.
"""
from decontam import (
    Item,
    build_index,
    decontaminate,
    naive_decontaminate,
    normalize,
    shingles,
    summarize,
)


def test_normalize_strips_punctuation_and_case():
    assert normalize("Hello, World!") == "hello world"
    assert normalize("  multiple   spaces  ") == "multiple spaces"


def test_shingles_basic_windowing():
    assert shingles("one two three four", n=2) == {"one two", "two three", "three four"}


def test_shingles_shorter_than_n_returns_whole_text_as_one_shingle():
    assert shingles("only three words", n=6) == {"only three words"}


def test_shingles_empty_text_is_empty():
    assert shingles("", n=3) == set()


def test_exact_duplicate_is_fully_contaminated():
    eval_items = [Item(id="e1", text="the quick brown fox jumps over the lazy dog")]
    train_items = [Item(id="t1", text="the quick brown fox jumps over the lazy dog")]
    results = decontaminate(train_items, eval_items, n=4, threshold=0.5)
    assert results[0].overlap_score == 1.0
    assert results[0].contaminated
    assert results[0].matched_eval_ids == ["e1"]


def test_unrelated_text_has_zero_overlap():
    eval_items = [Item(id="e1", text="the quick brown fox jumps over the lazy dog")]
    train_items = [Item(id="t1", text="completely different content about volcanoes today")]
    results = decontaminate(train_items, eval_items, n=4, threshold=0.5)
    assert results[0].overlap_score == 0.0
    assert not results[0].contaminated
    assert results[0].matched_eval_ids == []


def test_partial_overlap_below_threshold_is_not_flagged():
    eval_items = [Item(id="e1", text="one two three four five six seven eight")]
    # shares only the leading 4-gram "one two three four" out of 5 shingles at n=4
    train_items = [Item(id="t1", text="one two three four nine ten eleven")]
    results = decontaminate(train_items, eval_items, n=4, threshold=0.5)
    assert 0.0 < results[0].overlap_score < 0.5
    assert not results[0].contaminated


def test_build_index_maps_shingles_to_all_containing_eval_ids():
    eval_items = [
        Item(id="e1", text="one two three four"),
        Item(id="e2", text="one two three five"),
    ]
    index = build_index(eval_items, n=3)
    assert index["one two three"] == {"e1", "e2"}


def test_naive_and_indexed_agree_on_mixed_corpus():
    eval_items = [
        Item(id="e1", text="the mitochondria is the powerhouse of the cell"),
        Item(id="e2", text="force equals mass times acceleration in classical mechanics"),
    ]
    train_items = [
        Item(id="t1", text="the mitochondria is the powerhouse of the cell"),  # exact
        Item(id="t2", text="acceleration equals force divided by mass instead"),  # scrambled
        Item(id="t3", text="volcanoes erupt when magma pressure exceeds crust strength"),  # clean
    ]
    naive = naive_decontaminate(train_items, eval_items, n=4, threshold=0.5)
    indexed = decontaminate(train_items, eval_items, n=4, threshold=0.5)
    assert naive == indexed


def test_summarize_counts_and_lists_contaminated_ids():
    eval_items = [Item(id="e1", text="one two three four five six")]
    train_items = [
        Item(id="t1", text="one two three four five six"),  # exact -> contaminated
        Item(id="t2", text="totally unrelated sentence about weather patterns"),  # clean
    ]
    results = decontaminate(train_items, eval_items, n=4, threshold=0.5)
    summary = summarize(results)
    assert summary["n_train"] == 2
    assert summary["n_contaminated"] == 1
    assert summary["contamination_rate"] == 0.5
    assert summary["contaminated_ids"] == ["t1"]
