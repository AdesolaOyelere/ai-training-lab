"""Order-swapped aggregation for recorded pairwise judge verdicts."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from ai_training_lab.dataio import iter_jsonl, write_json_atomic

_VERDICTS = {"A", "B", "tie"}


def evaluate_judgements(records: list[object], a_name: str = "a", b_name: str = "b") -> dict:
    if (
        not isinstance(a_name, str)
        or not isinstance(b_name, str)
        or not a_name.strip()
        or not b_name.strip()
        or a_name == b_name
    ):
        raise ValueError("model names must be non-empty and different")
    results = []
    seen_ids = set()
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict):
            raise ValueError(f"record {index}: expected object")
        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id:
            raise ValueError(f"record {index}: id must be a non-empty string")
        if record_id in seen_ids:
            raise ValueError(f"record {index}: duplicate id {record_id!r}")
        seen_ids.add(record_id)
        order1, order2 = record.get("order1_verdict"), record.get("order2_verdict")
        if order1 not in _VERDICTS or order2 not in _VERDICTS:
            raise ValueError(f"record {index}: verdicts must be A, B, or tie")
        first = {"A": a_name, "B": b_name, "tie": "tie"}[order1]
        second = {"A": b_name, "B": a_name, "tie": "tie"}[order2]
        consistent = first == second
        winner = first if consistent and first != "tie" else "tie"
        position_bias = first != second and "tie" not in (first, second)
        results.append({
            "id": record_id,
            "winner": winner,
            "consistent": consistent,
            "order1_favored": first,
            "order2_favored": second,
            "position_bias": position_bias,
        })
    total = len(results)
    winners = Counter(result["winner"] for result in results)
    return {
        "records": total,
        "model_a": a_name,
        "model_b": b_name,
        "a_win_rate": round(winners[a_name] / total, 4) if total else 0.0,
        "b_win_rate": round(winners[b_name] / total, 4) if total else 0.0,
        "tie_rate": round(winners["tie"] / total, 4) if total else 0.0,
        "consistent_rate": round(sum(result["consistent"] for result in results) / total, 4) if total else 0.0,
        "position_bias_rate": round(sum(result["position_bias"] for result in results) / total, 4) if total else 0.0,
        "results": results,
    }


def evaluate_judgement_file(
    input_path: Path,
    output_path: Path | None = None,
    a_name: str = "a",
    b_name: str = "b",
) -> dict:
    records = [record for _, record in iter_jsonl(input_path)]
    report = evaluate_judgements(records, a_name, b_name)
    if output_path:
        write_json_atomic(output_path, report)
    return report
