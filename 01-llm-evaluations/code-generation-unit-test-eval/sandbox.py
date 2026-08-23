"""Execute untrusted candidate code against hidden unit tests, safely.

Each candidate is a string of Python source that should define `entry_point`.
It is combined with a test snippet (plain `assert` statements) and run as a
*subprocess* rather than via `exec()` in-process: a candidate that hangs,
recurses without bound, or is simply malformed must not be able to hang or
crash the eval harness itself. The subprocess is time-limited, and on POSIX
its CPU time and address space are also capped so a runaway allocation or
infinite loop is killed quickly instead of exhausting the host.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

DEFAULT_TIMEOUT = 5.0
CPU_SECONDS_LIMIT = 5
MEMORY_BYTES_LIMIT = 256 * 1024 * 1024  # 256 MB


@dataclass
class ExecutionResult:
    passed: bool
    error: str | None  # None on pass; "timeout", "syntax_error", or a short failure summary


def _limit_resources() -> None:
    """preexec_fn: cap CPU time and address space in the child (POSIX only)."""
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS_LIMIT, CPU_SECONDS_LIMIT))
        resource.setrlimit(resource.RLIMIT_AS, (MEMORY_BYTES_LIMIT, MEMORY_BYTES_LIMIT))
    except (ImportError, ValueError, OSError):
        pass  # not available (e.g. Windows) or not permitted; timeout is still enforced


def run_candidate(code: str, test: str, timeout: float = DEFAULT_TIMEOUT) -> ExecutionResult:
    """Run `code` followed by `test` in an isolated subprocess.

    A clean exit (0) means every assertion in `test` held. Any raised exception
    (AssertionError from a failed check, or a NameError/SyntaxError from bad
    candidate code) produces a non-zero exit, which counts as a fail rather
    than crashing the harness.
    """
    script = f"{code}\n\n{test}\n"

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    ) as f:
        f.write(script)
        script_path = Path(f.name)

    try:
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(script_path)],  # -I: isolated, ignore user/site config
                capture_output=True,
                text=True,
                timeout=timeout,
                preexec_fn=_limit_resources if sys.platform != "win32" else None,
            )
        except subprocess.TimeoutExpired:
            return ExecutionResult(passed=False, error="timeout")

        if proc.returncode == 0:
            return ExecutionResult(passed=True, error=None)

        stderr_tail = proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else "non-zero exit"
        kind = "syntax_error" if "SyntaxError" in proc.stderr else stderr_tail
        return ExecutionResult(passed=False, error=kind)
    finally:
        script_path.unlink(missing_ok=True)
