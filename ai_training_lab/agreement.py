"""Validated inter-annotator agreement analysis for JSONL annotations."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from ai_training_lab.dataio import iter_jsonl, write_json_atomic


def _cohens_kappa(labels_a: list[str], labels_b: list[str]) -> tuple[float, float]:
    total = len(labels_a)
    observed = sum(a == b for a, b in zip(labels_a, labels_b, strict=True)) / total
    counts_a, counts_b = Counter(labels_a), Counter(labels_b)
    expected = sum(counts_a[label] * counts_b[label] for label in counts_a | counts_b) / total**2
    if expected == 1.0:
        return observed, 1.0 if observed == 1.0 else 0.0
    return observed, (observed - expected) / (1 - expected)


def _fleiss_kappa(item_labels: dict[str, list[str]], categories: list[str]) -> float:
    rater_count = len(next(iter(item_labels.values())))
    total_ratings = len(item_labels) * rater_count
    category_totals = Counter(label for labels in item_labels.values() for label in labels)
    expected = sum((category_totals[label] / total_ratings) ** 2 for label in categories)
    agreements = []
    for labels in item_labels.values():
        counts = Counter(labels)
        agreements.append(sum(count * (count - 1) for count in counts.values()) / (rater_count * (rater_count - 1)))
    observed = sum(agreements) / len(agreements)
    if expected == 1.0:
        return 1.0 if observed == 1.0 else 0.0
    return (observed - expected) / (1 - expected)


def evaluate_annotations(records: list[object]) -> dict:
    """Validate flat annotations and return pairwise Cohen and overall Fleiss metrics."""
    annotations: dict[str, dict[str, str]] = defaultdict(dict)
    annotators: set[str] = set()
    categories: set[str] = set()
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict):
            raise ValueError(f"record {index}: expected object")
        values = {field: record.get(field) for field in ("item", "annotator", "label")}
        for field, value in values.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"record {index}: {field} must be a non-empty string")
        item, annotator, label = values["item"], values["annotator"], values["label"]
        if annotator in annotations[item]:
            raise ValueError(f"record {index}: duplicate annotation for item {item!r} by {annotator!r}")
        annotations[item][annotator] = label
        annotators.add(annotator)
        categories.add(label)

    ordered_annotators = sorted(annotators)
    pairwise = []
    for first, second in combinations(ordered_annotators, 2):
        shared = [labels for labels in annotations.values() if first in labels and second in labels]
        if not shared:
            continue
        observed, kappa = _cohens_kappa(
            [labels[first] for labels in shared],
            [labels[second] for labels in shared],
        )
        pairwise.append({
            "annotator_a": first,
            "annotator_b": second,
            "shared_items": len(shared),
            "percent_agreement": round(observed, 4),
            "cohens_kappa": round(kappa, 4),
        })

    rater_counts = Counter(len(labels) for labels in annotations.values())
    balanced = len(rater_counts) == 1 and next(iter(rater_counts), 0) >= 2
    item_labels = {item: list(labels.values()) for item, labels in annotations.items()}
    return {
        "records": len(records),
        "items": len(annotations),
        "annotators": ordered_annotators,
        "categories": sorted(categories),
        "ratings_per_item": {str(count): items for count, items in sorted(rater_counts.items())},
        "mean_percent_agreement": (
            round(sum(pair["percent_agreement"] for pair in pairwise) / len(pairwise), 4) if pairwise else None
        ),
        "mean_pairwise_cohens_kappa": (
            round(sum(pair["cohens_kappa"] for pair in pairwise) / len(pairwise), 4) if pairwise else None
        ),
        "fleiss_kappa": (
            round(_fleiss_kappa(item_labels, sorted(categories)), 4) if balanced and item_labels else None
        ),
        "pairwise": pairwise,
    }


def evaluate_annotation_file(input_path: Path, output_path: Path | None = None) -> dict:
    records = [record for _, record in iter_jsonl(input_path)]
    report = evaluate_annotations(records)
    if output_path:
        write_json_atomic(output_path, report)
    return report
