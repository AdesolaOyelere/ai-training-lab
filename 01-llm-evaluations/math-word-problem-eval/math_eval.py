"""Grade final answers and independently check declared arithmetic steps."""

from __future__ import annotations

import operator
import re
from fractions import Fraction

_FINAL = re.compile(r"(?:final answer|answer)\s*:\s*(-?\d+(?:/\d+|\.\d+)?)", re.IGNORECASE)
_STEP = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*([+\-*/])\s*(-?\d+(?:\.\d+)?)\s*=\s*(-?\d+(?:\.\d+)?)\s*$")
_OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}


def _number(text: str) -> Fraction:
    return Fraction(text)


def grade_response(response: str, expected: str) -> dict:
    """Check the labeled final answer and every parseable arithmetic equation."""
    match = _FINAL.search(response)
    final = match.group(1) if match else None
    final_correct = final is not None and _number(final) == _number(expected)
    checked = correct = 0
    invalid_steps = []
    for line_number, line in enumerate(response.splitlines(), 1):
        step = _STEP.match(line)
        if not step:
            continue
        left, symbol, right, stated = step.groups()
        checked += 1
        try:
            actual = _OPS[symbol](_number(left), _number(right))
        except ZeroDivisionError:
            actual = None
        if actual == _number(stated):
            correct += 1
        else:
            invalid_steps.append(line_number)
    return {
        "final_answer": final,
        "final_correct": final_correct,
        "steps_checked": checked,
        "steps_correct": correct,
        "step_accuracy": round(correct / checked, 4) if checked else None,
        "invalid_step_lines": invalid_steps,
        "fully_correct": final_correct and not invalid_steps,
    }


def evaluate(items: list[dict]) -> dict:
    per_item = [{"id": item.get("id"), **grade_response(item["response"], item["expected_answer"])} for item in items]
    return {
        "items": len(items),
        "final_answer_accuracy": round(sum(item["final_correct"] for item in per_item) / len(items), 4)
        if items
        else 0.0,
        "fully_correct_rate": round(sum(item["fully_correct"] for item in per_item) / len(items), 4) if items else 0.0,
        "per_item": per_item,
    }
