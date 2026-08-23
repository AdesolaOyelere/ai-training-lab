"""Sample generation behind a single `generate(problem) -> list[str]` interface.

The mock provider replays the candidate solutions committed in the dataset
(a mix of correct and deliberately buggy implementations per problem), so
pass@k is fully reproducible offline and in CI. The Anthropic provider draws
live samples at temperature > 0 for real self-consistency across attempts.
"""
from __future__ import annotations

import os
import re
from collections.abc import Callable

Generator = Callable[[object], list[str]]  # object: Problem


def mock_provider() -> Generator:
    """Replay each problem's committed `samples` list verbatim."""

    def generate(problem) -> list[str]:
        return list(problem.samples)

    return generate


def _extract_code(text: str) -> str:
    """Pull the first fenced code block out of a model response, if present."""
    match = re.search(r"```(?:python)?\n(.*?)```", text, re.DOTALL)
    return match.group(1).strip() if match else text.strip()


def anthropic_provider(
    model: str = "claude-sonnet-5", n_samples: int = 5, temperature: float = 0.8
) -> Generator:
    """Live Anthropic provider. Requires ANTHROPIC_API_KEY and the `anthropic` package."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")

    import anthropic  # imported lazily so the mock path needs no dependency

    client = anthropic.Anthropic(api_key=api_key)

    def generate(problem) -> list[str]:
        prompt = (
            f"{problem.prompt}\n\n"
            f"Reply with only the function definition in a single Python code block."
        )
        samples = []
        for _ in range(n_samples):
            msg = client.messages.create(
                model=model,
                max_tokens=512,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}],
            )
            text = "".join(block.text for block in msg.content if block.type == "text")
            samples.append(_extract_code(text))
        return samples

    return generate
