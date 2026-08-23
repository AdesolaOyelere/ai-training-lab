"""Extract and repair JSON from raw model output.

"JSON mode" is not 100% reliable in practice: models wrap output in markdown
code fences, add a sentence of prose before or after the object, leave a
trailing comma, or use single quotes. This module extracts the JSON payload
from surrounding text and applies a small, well-defined set of repairs, and
reports which repairs were needed rather than silently guessing.

What this deliberately does NOT do: complete truncated/unclosed JSON. A
cut-off object has no well-defined repair — guessing what was meant to close
it is a fabrication, not a repair — so truncated input is reported as an
honest parse failure.
"""
from __future__ import annotations

import json
import re

_FENCE_RE = re.compile(r"```(?:json)?\s*\n?(.*?)```", re.DOTALL)


def _strip_code_fence(text: str) -> tuple[str, bool]:
    match = _FENCE_RE.search(text)
    if match:
        return match.group(1).strip(), True
    return text, False


def _extract_outermost_braces(text: str) -> tuple[str, bool]:
    """Slice out the outermost {...} or [...] span, dropping surrounding prose."""
    first_obj, first_arr = text.find("{"), text.find("[")
    candidates = [i for i in (first_obj, first_arr) if i != -1]
    if not candidates:
        return text, False
    start = min(candidates)
    opener = text[start]
    closer = "}" if opener == "{" else "]"
    end = text.rfind(closer)
    if end == -1 or end < start:
        return text, False
    sliced = text[start : end + 1]
    changed = sliced != text.strip()
    return sliced, changed


def _remove_trailing_commas(text: str) -> tuple[str, bool]:
    repaired = re.sub(r",\s*([}\]])", r"\1", text)
    return repaired, repaired != text


def _normalize_single_quotes(text: str) -> tuple[str, bool]:
    """Only applied when the text contains no double quotes at all — otherwise a
    mixed-quote string could be misinterpreted and this is skipped as unsafe."""
    if '"' in text:
        return text, False
    if "'" not in text:
        return text, False
    repaired = text.replace("'", '"')
    return repaired, True


def extract_and_repair_json(raw_text: str) -> tuple[object | None, list[str]]:
    """Try to parse `raw_text` as JSON, applying repairs as needed.

    Returns (parsed_value, repairs_applied). parsed_value is None if parsing
    failed even after every repair; repairs_applied lists only the repairs
    that were actually needed to reach that outcome (empty list means the
    raw text parsed as-is).
    """
    repairs: list[str] = []
    text = raw_text

    text, fenced = _strip_code_fence(text)
    if fenced:
        repairs.append("stripped_code_fence")

    try:
        return json.loads(text), repairs
    except json.JSONDecodeError:
        pass

    text, sliced = _extract_outermost_braces(text)
    if sliced:
        repairs.append("stripped_surrounding_prose")

    try:
        return json.loads(text), repairs
    except json.JSONDecodeError:
        pass

    text, quoted = _normalize_single_quotes(text)
    if quoted:
        repairs.append("normalized_single_quotes")

    try:
        return json.loads(text), repairs
    except json.JSONDecodeError:
        pass

    text, commas = _remove_trailing_commas(text)
    if commas:
        repairs.append("removed_trailing_commas")

    try:
        return json.loads(text), repairs
    except json.JSONDecodeError:
        return None, repairs
