import json

from ai_training_lab.cli import main
from ai_training_lab.sft import SFTPreparer, prepare_sft_file


def test_preparer_tracks_every_drop_reason():
    rows = [
        "not an object",
        {"response": "missing prompt"},
        {"prompt": 7, "response": "wrong type"},
        {"prompt": "", "response": "empty"},
        {"prompt": "TODO", "response": "placeholder"},
        {"prompt": "ab", "response": "short"},
        {"prompt": "valid prompt", "response": "valid answer"},
        {"prompt": "VALID PROMPT", "response": "VALID ANSWER"},
        {"prompt": "long enough", "response": "this response is too long"},
    ]
    preparer = SFTPreparer(max_response_chars=15)
    records = [record for row in rows if (record := preparer.process(row)) is not None]
    report = preparer.report()
    assert len(records) == 1
    assert report["input"] == 9
    assert report["kept"] == 1
    for key in (
        "dropped_not_object",
        "dropped_missing_field",
        "dropped_invalid_type",
        "dropped_empty",
        "dropped_placeholder",
        "dropped_too_short",
        "dropped_too_long",
        "dropped_duplicate",
    ):
        assert report[key] == 1


def test_prepare_sft_streams_to_messages_and_preserves_system(tmp_path):
    source = tmp_path / "raw.jsonl"
    output = tmp_path / "nested" / "sft.jsonl"
    source.write_text(
        json.dumps({"prompt": "  Explain\nthis ", "response": " Clearly ", "system": " Be brief "}) + "\n",
        encoding="utf-8",
    )
    report = prepare_sft_file(source, output, SFTPreparer())
    record = json.loads(output.read_text(encoding="utf-8"))
    assert [message["role"] for message in record["messages"]] == ["system", "user", "assistant"]
    assert record["messages"][1]["content"] == "Explain this"
    assert report["kept"] == 1


def test_prepare_sft_cli_supports_custom_fields_and_report(tmp_path):
    source = tmp_path / "raw.jsonl"
    output = tmp_path / "sft.jsonl"
    report_path = tmp_path / "reports" / "sft.json"
    source.write_text('{"question":"Why?","answer":"Because."}\n', encoding="utf-8")
    assert main([
        "prepare-sft",
        str(source),
        str(output),
        "--prompt-field",
        "question",
        "--response-field",
        "answer",
        "--report",
        str(report_path),
    ]) == 0
    assert json.loads(report_path.read_text(encoding="utf-8"))["kept"] == 1


def test_prepare_sft_failure_preserves_existing_output(tmp_path):
    source = tmp_path / "bad.jsonl"
    output = tmp_path / "sft.jsonl"
    source.write_text('{"prompt":"ok","response":"ok"}\n{bad json}\n', encoding="utf-8")
    output.write_text("existing\n", encoding="utf-8")
    assert main(["prepare-sft", str(source), str(output)]) == 2
    assert output.read_text(encoding="utf-8") == "existing\n"
    assert list(tmp_path.glob(".sft.jsonl.*")) == []
