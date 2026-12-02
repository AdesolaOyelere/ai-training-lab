"""Tests for the file-level round trip: real CSV escaping (commas, embedded
quotes, embedded newlines) through an actual file on disk, not just in-memory dicts.
"""
from pathlib import Path

from jsonl_csv import read_csv, write_csv


def test_embedded_comma_and_quote_and_newline_survive_a_real_csv_file(tmp_path: Path):
    rows = [
        {"id": 1, "text": 'Contains, a comma and "quotes" and\na newline.'},
        {"id": 2, "text": "plain"},
    ]
    csv_path = tmp_path / "out.csv"
    write_csv(rows, csv_path)
    result = read_csv(csv_path)
    assert result == rows


def test_nested_object_and_list_survive_a_real_csv_file(tmp_path: Path):
    rows = [{"id": 1, "meta": {"a": 1, "b": [1, 2, 3]}, "tags": ["x", "y"]}]
    csv_path = tmp_path / "out.csv"
    write_csv(rows, csv_path)
    result = read_csv(csv_path)
    assert result == rows


def test_empty_list_is_distinct_from_a_missing_field(tmp_path: Path):
    rows = [{"id": 1, "tags": []}, {"id": 2}]
    csv_path = tmp_path / "out.csv"
    write_csv(rows, csv_path)
    result = read_csv(csv_path)
    assert result[0] == {"id": 1, "tags": []}
    assert result[1] == {"id": 2}
