"""Unit tests for the sandboxed candidate executor.

Candidates are untrusted, model-generated code, so the executor is tested for
the failure modes that would otherwise crash or hang the eval harness itself:
a correct solution, a wrong one, a syntax error, and a timeout.
"""
from sandbox import run_candidate

ADD_TEST = "assert add(2, 3) == 5\nassert add(-1, 1) == 0\n"


def test_correct_candidate_passes():
    code = "def add(a, b):\n    return a + b\n"
    result = run_candidate(code, ADD_TEST)
    assert result.passed
    assert result.error is None


def test_wrong_candidate_fails_with_assertion_error():
    code = "def add(a, b):\n    return a - b\n"
    result = run_candidate(code, ADD_TEST)
    assert not result.passed
    assert result.error == "AssertionError"


def test_syntax_error_is_caught_not_raised():
    code = "def add(a, b)\n    return a + b\n"  # missing colon
    result = run_candidate(code, ADD_TEST)
    assert not result.passed
    assert result.error == "syntax_error"


def test_undefined_entry_point_fails_cleanly():
    code = "def wrong_name(a, b):\n    return a + b\n"
    result = run_candidate(code, ADD_TEST)
    assert not result.passed
    assert "NameError" in result.error


def test_infinite_loop_times_out():
    code = "def add(a, b):\n    while True:\n        pass\n"
    result = run_candidate(code, ADD_TEST, timeout=1.0)
    assert not result.passed
    assert result.error == "timeout"


def test_timeout_is_bounded_by_the_deadline():
    import time

    code = "def add(a, b):\n    while True:\n        pass\n"
    start = time.monotonic()
    run_candidate(code, ADD_TEST, timeout=1.0)
    elapsed = time.monotonic() - start
    assert elapsed < 5.0  # generous margin over the 1s timeout + subprocess overhead
