"""Unit tests for the recursive schema validator.

The validator is the load-bearing part of this project, so each constraint
type gets direct coverage, including the bool-is-not-an-int gotcha that a
naive `isinstance(v, int)` check would miss.
"""
from validator import validate, validate_call


def test_type_mismatch_reports_path_and_kinds():
    errors = validate("not a number", {"type": "integer"}, path="$.age")
    assert len(errors) == 1
    assert errors[0].path == "$.age"
    assert "integer" in errors[0].message and "str" in errors[0].message


def test_bool_is_rejected_as_integer_and_number():
    # bool is a subclass of int in Python; a naive isinstance(v, int) check
    # would wrongly accept True/False as valid integers.
    assert validate(True, {"type": "integer"})
    assert validate(True, {"type": "number"})
    assert not validate(True, {"type": "boolean"})


def test_required_property_missing():
    schema = {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}
    errors = validate({}, schema)
    assert len(errors) == 1
    assert errors[0].path == "$.name"
    assert "required" in errors[0].message


def test_additional_property_rejected_when_disallowed():
    schema = {"type": "object", "properties": {"name": {"type": "string"}}, "additionalProperties": False}
    errors = validate({"name": "ok", "extra": 1}, schema)
    assert len(errors) == 1
    assert errors[0].path == "$.extra"


def test_additional_property_allowed_by_default():
    schema = {"type": "object", "properties": {"name": {"type": "string"}}}
    assert validate({"name": "ok", "extra": 1}, schema) == []


def test_nested_object_errors_carry_full_path():
    schema = {
        "type": "object",
        "properties": {
            "location": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            }
        },
        "required": ["location"],
    }
    errors = validate({"location": {}}, schema)
    assert len(errors) == 1
    assert errors[0].path == "$.location.city"


def test_array_items_are_validated_by_index():
    schema = {"type": "array", "items": {"type": "string"}}
    errors = validate(["ok", 5, "ok"], schema)
    assert len(errors) == 1
    assert errors[0].path == "$[1]"


def test_array_min_and_max_items():
    schema = {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 3}
    assert validate(["a"], schema) != []
    assert validate(["a", "b"], schema) == []
    assert validate(["a", "b", "c", "d"], schema) != []


def test_string_enum_min_max_length():
    schema = {"type": "string", "enum": ["a", "b"]}
    assert validate("c", schema) != []
    assert validate("a", schema) == []

    schema = {"type": "string", "minLength": 2, "maxLength": 4}
    assert validate("x", schema) != []
    assert validate("xx", schema) == []
    assert validate("xxxxx", schema) != []


def test_number_minimum_maximum_enum():
    schema = {"type": "number", "minimum": 0, "maximum": 10}
    assert validate(-1, schema) != []
    assert validate(11, schema) != []
    assert validate(5, schema) == []
    assert validate(5.5, schema) == []

    schema = {"type": "integer", "enum": [1, 2, 3]}
    assert validate(4, schema) != []
    assert validate(2, schema) == []


def test_all_violations_are_collected_not_just_the_first():
    schema = {
        "type": "object",
        "properties": {"a": {"type": "string"}, "b": {"type": "integer"}},
        "required": ["a", "b"],
    }
    errors = validate({}, schema)
    assert len(errors) == 2
    paths = {e.path for e in errors}
    assert paths == {"$.a", "$.b"}


def test_validate_call_unknown_tool():
    result = validate_call("nope", {}, catalog={})
    assert not result.valid
    assert result.unknown_tool
    assert "unknown tool" in result.errors[0]


def test_validate_call_against_catalog():
    catalog = {
        "greet": {
            "parameters": {
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "required": ["name"],
            }
        }
    }
    ok = validate_call("greet", {"name": "Ada"}, catalog)
    assert ok.valid and ok.errors == []

    bad = validate_call("greet", {}, catalog)
    assert not bad.valid
    assert bad.errors == ["$.name: required property missing"]


def test_missing_type_in_schema_raises():
    import pytest

    with pytest.raises(ValueError):
        validate("x", {})
