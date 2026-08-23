"""Validate tool-call arguments against a JSON-Schema-lite function spec.

Agent function-calling APIs (OpenAI, Anthropic, and most agent frameworks)
describe a tool's arguments with a JSON Schema object. Before an agent's call
is executed, its arguments need validating against that schema — and a
useful validator reports *every* violation with a JSON-path to it, not just
"invalid arguments" or the first error it happens to trip over.

Supported subset: object (properties, required, additionalProperties), array
(items, minItems, maxItems), string (enum, minLength, maxLength), integer /
number (enum, minimum, maximum), boolean, null. Values are already-parsed
JSON (the output of `json.loads` on a tool call's arguments) — this checks
structure, not string-encoded numbers.
"""
from __future__ import annotations

from dataclasses import dataclass

JSON_TYPES = ("object", "array", "string", "integer", "number", "boolean", "null")


@dataclass
class ValidationError:
    path: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


def _type_ok(value: object, type_name: str) -> bool:
    if type_name == "object":
        return isinstance(value, dict)
    if type_name == "array":
        return isinstance(value, list)
    if type_name == "string":
        return isinstance(value, str)
    if type_name == "boolean":
        return isinstance(value, bool)
    if type_name == "integer":
        # bool is a subclass of int in Python; a bare `isinstance(v, int)` check
        # would silently accept `True`/`False` as valid integers.
        return isinstance(value, int) and not isinstance(value, bool)
    if type_name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if type_name == "null":
        return value is None
    raise ValueError(f"unknown schema type: {type_name!r}")


def validate(value: object, schema: dict, path: str = "$") -> list[ValidationError]:
    """Recursively validate `value` against `schema`, collecting every violation."""
    type_name = schema.get("type")
    if type_name is None:
        raise ValueError(f"schema at {path} is missing required 'type'")
    if type_name not in JSON_TYPES:
        raise ValueError(f"schema at {path} has unknown type {type_name!r}")

    if not _type_ok(value, type_name):
        got = "boolean" if isinstance(value, bool) else type(value).__name__
        return [ValidationError(path, f"expected type {type_name!r}, got {got}")]

    errors: list[ValidationError] = []

    if type_name == "object":
        props = schema.get("properties", {})
        required = schema.get("required", [])
        additional = schema.get("additionalProperties", True)
        for req in required:
            if req not in value:
                errors.append(ValidationError(f"{path}.{req}", "required property missing"))
        for key, val in value.items():
            if key in props:
                errors.extend(validate(val, props[key], f"{path}.{key}"))
            elif not additional:
                errors.append(ValidationError(f"{path}.{key}", "additional property not allowed"))

    elif type_name == "array":
        items_schema = schema.get("items")
        min_items, max_items = schema.get("minItems"), schema.get("maxItems")
        if min_items is not None and len(value) < min_items:
            errors.append(ValidationError(path, f"expected at least {min_items} items, got {len(value)}"))
        if max_items is not None and len(value) > max_items:
            errors.append(ValidationError(path, f"expected at most {max_items} items, got {len(value)}"))
        if items_schema is not None:
            for i, item in enumerate(value):
                errors.extend(validate(item, items_schema, f"{path}[{i}]"))

    elif type_name == "string":
        enum = schema.get("enum")
        if enum is not None and value not in enum:
            errors.append(ValidationError(path, f"{value!r} is not one of {enum}"))
        min_len, max_len = schema.get("minLength"), schema.get("maxLength")
        if min_len is not None and len(value) < min_len:
            errors.append(ValidationError(path, f"length {len(value)} is below minLength {min_len}"))
        if max_len is not None and len(value) > max_len:
            errors.append(ValidationError(path, f"length {len(value)} exceeds maxLength {max_len}"))

    elif type_name in ("integer", "number"):
        enum = schema.get("enum")
        if enum is not None and value not in enum:
            errors.append(ValidationError(path, f"{value!r} is not one of {enum}"))
        minimum, maximum = schema.get("minimum"), schema.get("maximum")
        if minimum is not None and value < minimum:
            errors.append(ValidationError(path, f"{value} is below minimum {minimum}"))
        if maximum is not None and value > maximum:
            errors.append(ValidationError(path, f"{value} exceeds maximum {maximum}"))

    # boolean / null: type check above is the whole story.

    return errors


@dataclass
class CallResult:
    tool: str
    valid: bool
    unknown_tool: bool
    errors: list[str]


def validate_call(tool: str, arguments: dict, catalog: dict) -> CallResult:
    """Validate a {tool, arguments} call's arguments against the catalog's schema for it."""
    if tool not in catalog:
        return CallResult(tool=tool, valid=False, unknown_tool=True, errors=[f"unknown tool: {tool!r}"])
    schema = catalog[tool]["parameters"]
    errors = validate(arguments, schema, path="$")
    return CallResult(tool=tool, valid=not errors, unknown_tool=False, errors=[str(e) for e in errors])
