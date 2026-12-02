"""Unit tests for JSONL <-> CSV conversion."""
from jsonl_csv import (
    csv_dicts_to_rows,
    format_value,
    infer_value,
    rows_to_csv_dicts,
    union_fieldnames,
)


def test_union_fieldnames_preserves_first_appearance_order():
    rows = [{"a": 1, "b": 2}, {"c": 3, "a": 4}, {"d": 5}]
    assert union_fieldnames(rows) == ["a", "b", "c", "d"]


def test_format_value_bool_is_lowercase_text_not_python_str():
    assert format_value(True) == "true"
    assert format_value(False) == "false"


def test_format_value_none_is_empty_string():
    assert format_value(None) == ""


def test_format_value_nested_structures_are_json_serialized():
    assert format_value({"x": 1}) == '{"x": 1}'
    assert format_value([1, 2, 3]) == "[1, 2, 3]"


def test_infer_value_reverses_format_value_for_supported_types():
    assert infer_value("true") is True
    assert infer_value("false") is False
    assert infer_value("") is None
    assert infer_value("42") == 42
    assert infer_value("3.14") == 3.14
    assert infer_value('{"x": 1}') == {"x": 1}
    assert infer_value("[1, 2, 3]") == [1, 2, 3]
    assert infer_value("hello") == "hello"


def test_missing_field_becomes_empty_cell_and_back_to_omitted_key():
    rows = [{"a": 1}, {"a": 2, "b": "x"}]
    fieldnames, csv_rows = rows_to_csv_dicts(rows)
    assert fieldnames == ["a", "b"]
    assert csv_rows[0]["b"] == ""  # row 1 never had "b"

    reconstructed = csv_dicts_to_rows(fieldnames, csv_rows)
    assert reconstructed[0] == {"a": 1}  # "b" omitted, not present as empty/null
    assert reconstructed[1] == {"a": 2, "b": "x"}


def test_explicit_null_and_missing_key_both_collapse_to_omitted_on_the_way_back():
    # documented limitation: CSV can't distinguish these, so both collapse the same way.
    rows = [{"a": 1, "b": None}, {"a": 2}]
    fieldnames, csv_rows = rows_to_csv_dicts(rows)
    assert csv_rows[0]["b"] == csv_rows[1].get("b", "") == ""
    reconstructed = csv_dicts_to_rows(fieldnames, csv_rows)
    assert reconstructed[0] == {"a": 1}
    assert reconstructed[1] == {"a": 2}


def test_row_specific_field_does_not_leak_into_other_rows():
    rows = [{"a": 1}, {"a": 2, "unique": "only here"}]
    fieldnames, csv_rows = rows_to_csv_dicts(rows)
    assert csv_rows[0]["unique"] == ""
    reconstructed = csv_dicts_to_rows(fieldnames, csv_rows)
    assert "unique" not in reconstructed[0]
    assert reconstructed[1]["unique"] == "only here"
