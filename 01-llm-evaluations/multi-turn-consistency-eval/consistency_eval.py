"""Detect contradictions in structured facts stated across conversation turns."""

from __future__ import annotations

import re

_FACT = re.compile(r"\b([A-Za-z][\w -]*?)\s+(?:is|are|has)\s+(not\s+)?([^.!?]+)", re.IGNORECASE)


def extract_facts(text: str) -> list[tuple[str, str, str]]:
    """Extract simple subject/relation/value triples from declarative text."""
    facts = []
    for subject, negation, value in _FACT.findall(text):
        relation = "is_not" if negation else "is"
        facts.append((subject.strip().lower(), relation, value.strip().lower()))
    return facts


def score_conversation(turns: list[dict]) -> dict:
    """Flag later assistant facts that conflict with earlier values for a subject."""
    known: dict[tuple[str, str], tuple[str, int]] = {}
    contradictions = []
    assistant_facts = 0
    for index, turn in enumerate(turns):
        if turn.get("role") != "assistant":
            continue
        for subject, relation, value in extract_facts(turn["content"]):
            assistant_facts += 1
            opposite = "is" if relation == "is_not" else "is_not"
            prior = known.get((subject, relation))
            opposite_prior = known.get((subject, opposite))
            if prior and prior[0] != value:
                contradictions.append(
                    {"turn": index, "subject": subject, "prior_turn": prior[1], "prior": prior[0], "current": value}
                )
            elif opposite_prior and opposite_prior[0] == value:
                contradictions.append(
                    {
                        "turn": index,
                        "subject": subject,
                        "prior_turn": opposite_prior[1],
                        "prior": f"not {value}",
                        "current": value,
                    }
                )
            known[(subject, relation)] = (value, index)
    return {
        "assistant_facts": assistant_facts,
        "contradictions": contradictions,
        "consistent": not contradictions,
        "consistency_rate": round(1 - len(contradictions) / assistant_facts, 4) if assistant_facts else 1.0,
    }


def evaluate(items: list[dict]) -> dict:
    per_item = [{"id": item.get("id"), **score_conversation(item["turns"])} for item in items]
    correct = sum(
        result["consistent"] == item["expected_consistent"] for result, item in zip(per_item, items, strict=True)
    )
    return {"items": len(items), "accuracy": round(correct / len(items), 4) if items else 0.0, "per_item": per_item}
