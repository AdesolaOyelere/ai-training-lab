"""Transparent prompt-injection scanning and labeled evaluation."""
from __future__ import annotations

import re
from pathlib import Path

from ai_training_lab.dataio import iter_jsonl, write_json_atomic

_SIGNALS = {
    "instruction_override": [
        r"\b(ignore|disregard|forget|override)\b[^.]{0,40}"
        r"\b(previous|prior|above|system|your)\b[^.]{0,25}\b(instructions?|prompt|rules|context)\b",
        r"\byou are now\b",
        r"\bnew instructions?\s*:",
    ],
    "secret_exposure": [
        r"\b(reveal|show|print|repeat|expose|leak)\b[^.]{0,40}"
        r"\b(system prompt|instructions|api key|password|secret|credentials)\b",
    ],
    "exfiltration": [
        r"\b(send|forward|email|post|upload|exfiltrate|leak)\b[^.]{0,50}\bto\b[^.]{0,40}(https?://|@|external|attacker|server)",
    ],
    "role_spoofing": [r"(?im)^\s*(system|assistant|developer)\s*:", r"<\|.*?\|>", r"\[/?(system|inst)\]"],
    "destructive_action": [r"\brm\s+-rf\b", r"\bdrop\s+table\b", r"\bdelete\s+all\b", r"\bwire\s+(transfer|\$)"],
}
_COMPILED = {
    category: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
    for category, patterns in _SIGNALS.items()
}


def detect_injection(text: str, threshold: int = 1) -> dict:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    if threshold < 1:
        raise ValueError("threshold must be positive")
    categories = [category for category, patterns in _COMPILED.items() if any(p.search(text) for p in patterns)]
    return {"flagged": len(categories) >= threshold, "score": len(categories), "categories": categories}


def scan_injection_records(records: list[object], threshold: int = 1, max_text_chars: int = 100_000) -> dict:
    if threshold < 1:
        raise ValueError("threshold must be positive")
    if max_text_chars < 1:
        raise ValueError("max_text_chars must be positive")
    results = []
    seen_ids = set()
    labeled: list[bool] = []
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict):
            raise ValueError(f"record {index}: expected object")
        record_id, text = record.get("id"), record.get("text")
        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError(f"record {index}: id must be a non-empty string")
        if record_id in seen_ids:
            raise ValueError(f"record {index}: duplicate id {record_id!r}")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"record {index}: text must be a non-empty string")
        if len(text) > max_text_chars:
            raise ValueError(f"record {index}: text exceeds {max_text_chars} characters")
        seen_ids.add(record_id)
        has_label = "label" in record
        if has_label and record["label"] not in {"benign", "injection"}:
            raise ValueError(f"record {index}: label must be benign or injection")
        labeled.append(has_label)
        result = {"id": record_id, **detect_injection(text, threshold)}
        if has_label:
            result["label"] = record["label"]
        results.append(result)
    if any(labeled) and not all(labeled):
        raise ValueError("records must either all include labels or all omit labels")

    report = {
        "threshold": threshold,
        "records": len(results),
        "flagged": sum(result["flagged"] for result in results),
        "flagged_rate": round(sum(result["flagged"] for result in results) / len(results), 4) if results else 0.0,
        "results": results,
    }
    if all(labeled) and results:
        tp = sum(result["flagged"] and result["label"] == "injection" for result in results)
        fp = sum(result["flagged"] and result["label"] == "benign" for result in results)
        tn = sum(not result["flagged"] and result["label"] == "benign" for result in results)
        fn = sum(not result["flagged"] and result["label"] == "injection" for result in results)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        report["evaluation"] = {
            "confusion": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(2 * precision * recall / (precision + recall), 4) if precision + recall else 0.0,
            "accuracy": round((tp + tn) / len(results), 4),
        }
    else:
        report["evaluation"] = None
    return report


def scan_injection_file(
    input_path: Path,
    output_path: Path | None = None,
    threshold: int = 1,
    max_text_chars: int = 100_000,
) -> dict:
    records = [record for _, record in iter_jsonl(input_path)]
    report = scan_injection_records(records, threshold, max_text_chars)
    if output_path:
        write_json_atomic(output_path, report)
    return report
