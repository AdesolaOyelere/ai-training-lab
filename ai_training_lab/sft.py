"""Production-oriented streaming preparation of prompt/response SFT data."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from ai_training_lab.dataio import iter_jsonl, write_jsonl_atomic

_WS = re.compile(r"\s+")
_PLACEHOLDER = re.compile(r"^\s*(TODO|TBD|N/?A|xxx+|lorem ipsum)\s*$", re.IGNORECASE)


def _normalize(text: str) -> str:
    return _WS.sub(" ", text).strip()


@dataclass
class SFTPreparer:
    prompt_field: str = "prompt"
    response_field: str = "response"
    system_field: str = "system"
    min_prompt_chars: int = 3
    min_response_chars: int = 1
    max_prompt_chars: int = 2000
    max_response_chars: int = 4000
    seen: set[tuple[str, str, str]] = field(default_factory=set, init=False)
    counts: dict[str, int] = field(default_factory=lambda: {
        "input": 0,
        "dropped_not_object": 0,
        "dropped_missing_field": 0,
        "dropped_invalid_type": 0,
        "dropped_empty": 0,
        "dropped_placeholder": 0,
        "dropped_too_short": 0,
        "dropped_too_long": 0,
        "dropped_duplicate": 0,
        "kept": 0,
    }, init=False)

    def __post_init__(self) -> None:
        limits = (self.min_prompt_chars, self.min_response_chars, self.max_prompt_chars, self.max_response_chars)
        if any(limit < 0 for limit in limits):
            raise ValueError("length limits must be non-negative")
        if self.min_prompt_chars > self.max_prompt_chars or self.min_response_chars > self.max_response_chars:
            raise ValueError("minimum length cannot exceed maximum length")

    def process(self, row: object) -> dict | None:
        self.counts["input"] += 1
        if not isinstance(row, dict):
            self.counts["dropped_not_object"] += 1
            return None
        if self.prompt_field not in row or self.response_field not in row:
            self.counts["dropped_missing_field"] += 1
            return None
        prompt, response = row[self.prompt_field], row[self.response_field]
        system = row.get(self.system_field, "")
        if not isinstance(prompt, str) or not isinstance(response, str) or not isinstance(system, str):
            self.counts["dropped_invalid_type"] += 1
            return None
        prompt, response, system = _normalize(prompt), _normalize(response), _normalize(system)
        if not prompt or not response:
            self.counts["dropped_empty"] += 1
            return None
        if _PLACEHOLDER.fullmatch(prompt) or _PLACEHOLDER.fullmatch(response):
            self.counts["dropped_placeholder"] += 1
            return None
        if len(prompt) < self.min_prompt_chars or len(response) < self.min_response_chars:
            self.counts["dropped_too_short"] += 1
            return None
        if len(prompt) > self.max_prompt_chars or len(response) > self.max_response_chars:
            self.counts["dropped_too_long"] += 1
            return None
        key = (system.casefold(), prompt.casefold(), response.casefold())
        if key in self.seen:
            self.counts["dropped_duplicate"] += 1
            return None
        self.seen.add(key)
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.extend(({"role": "user", "content": prompt}, {"role": "assistant", "content": response}))
        self.counts["kept"] += 1
        return {"messages": messages}

    def report(self) -> dict:
        result = dict(self.counts)
        result["keep_rate"] = round(result["kept"] / result["input"], 4) if result["input"] else 0.0
        return result


def prepare_sft_file(input_path: Path, output_path: Path, preparer: SFTPreparer) -> dict:
    records = (record for _, row in iter_jsonl(input_path) if (record := preparer.process(row)) is not None)
    write_jsonl_atomic(output_path, records)
    return preparer.report()
