"""Unit tests for JSON extraction and repair."""
from repair import extract_and_repair_json


def test_clean_json_parses_with_no_repairs():
    value, repairs = extract_and_repair_json('{"a": 1}')
    assert value == {"a": 1}
    assert repairs == []


def test_code_fence_is_stripped():
    value, repairs = extract_and_repair_json('```json\n{"a": 1}\n```')
    assert value == {"a": 1}
    assert repairs == ["stripped_code_fence"]


def test_leading_prose_is_stripped():
    value, repairs = extract_and_repair_json('Sure, here you go:\n{"a": 1}')
    assert value == {"a": 1}
    assert repairs == ["stripped_surrounding_prose"]


def test_trailing_comma_is_removed():
    value, repairs = extract_and_repair_json('{"a": 1, "b": 2,}')
    assert value == {"a": 1, "b": 2}
    assert repairs == ["removed_trailing_commas"]


def test_nested_trailing_comma_is_removed():
    value, repairs = extract_and_repair_json('{"a": {"b": 1,}, "c": 2}')
    assert value == {"a": {"b": 1}, "c": 2}


def test_single_quotes_normalized_when_unambiguous():
    value, repairs = extract_and_repair_json("{'a': 1, 'b': 2}")
    assert value == {"a": 1, "b": 2}
    assert repairs == ["normalized_single_quotes"]


def test_single_quote_normalization_skipped_when_double_quotes_present():
    # Mixing quote styles is ambiguous to rewrite safely, so this is left to fail
    # rather than risk mangling a string that legitimately contains an apostrophe.
    value, repairs = extract_and_repair_json("{'name': \"O'Brien\"}")
    assert value is None
    assert "normalized_single_quotes" not in repairs


def test_truncated_json_fails_honestly_rather_than_guessing():
    value, repairs = extract_and_repair_json('{"a": 1, "b": 2')
    assert value is None


def test_empty_string_fails():
    value, repairs = extract_and_repair_json("")
    assert value is None


def test_multiple_repairs_compose():
    value, repairs = extract_and_repair_json('```json\n{"a": 1,}\n```')
    assert value == {"a": 1}
    assert repairs == ["stripped_code_fence", "removed_trailing_commas"]


def test_array_payload_supported():
    value, repairs = extract_and_repair_json("['a', 'b', 'c']")
    assert value == ["a", "b", "c"]
