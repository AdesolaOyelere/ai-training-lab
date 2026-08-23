# Function Schema Validator

> Validate an agent's tool-call arguments against a JSON-Schema-lite function
> spec — nested objects and arrays, enums, numeric bounds — and report every
> violation with a JSON-path to it, not just "invalid arguments."

**Category:** `06-agentic-tasks` · **Skills:** schema validation, tool use, recursion, Python

## Problem

Agent function-calling APIs describe a tool's arguments as a JSON Schema
object, but most hand-rolled validators only check a flat list of
required/optional keys and their top-level types. Real tool schemas nest
(an event's `location` is itself an object; `attendees` is an array of
strings), and a validator needs to walk that structure and say exactly
*where* it broke — `$.location.city`, not "bad arguments."

## Approach

`validator.py`:

- **`validate(value, schema, path)`** recurses through `object` (properties,
  required, `additionalProperties`), `array` (items, `minItems`/`maxItems`),
  `string` (enum, `minLength`/`maxLength`), `integer`/`number` (enum,
  `minimum`/`maximum`), `boolean`, and `null`, accumulating every violation
  with a JSON-path (`$.location.city`, `$.attendees[3]`) instead of stopping
  at the first one.
- Explicitly excludes `bool` from `integer`/`number` checks — Python's `bool`
  is a subclass of `int`, so a bare `isinstance(v, int)` would silently
  accept `True`/`False` as valid numbers.
- **`validate_call(tool, arguments, catalog)`** looks the tool up in a
  catalog of `{name: {parameters: schema}}` and validates its arguments,
  reporting an unknown tool as its own failure mode.
- `catalog.json` / `calls.jsonl` give three realistic nested tool schemas and
  14 labeled calls (valid and invalid in different ways); `eval.py` scores
  the validator's valid/invalid verdict against those labels.

## How to run

```bash
python -m pytest
python run.py --report   # scores calls.jsonl against catalog.json
```

## Sample output

14 labeled calls (`results/results.json`):

```
calls: 14
accuracy: 1.0
```

A few of the violations caught, each with a path straight to the problem:

```
$.date: required property missing
$.duration_minutes: additional property not allowed
$.attendees: expected at most 10 items, got 11
$.location.city: required property missing
$.cabin_class: 'middle' is not one of ['economy', 'premium', 'business', 'first']
$.target_temp: expected type 'number', got boolean
```

That last one is `set_thermostat` called with `target_temp: true` — a bug a
looser validator (`isinstance(v, (int, float))`, without excluding `bool`)
would miss entirely, since `True` passes that check in Python.

## What this demonstrates

- A recursive validator for nested schemas, not just a flat key/type check —
  the harder and more realistic version of tool-call validation.
- Path-qualified errors that collect every violation in one pass, useful for
  showing an agent (or a developer) everything wrong at once.
- A concrete, tested edge case (`bool` vs `int`/`float`) that's easy to get
  wrong and easy to miss without a dedicated test.
