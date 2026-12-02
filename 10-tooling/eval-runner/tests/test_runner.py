"""Unit tests for project discovery and test/run aggregation.

These run against synthetic fixture projects under tests/fixtures/, not the
live repo, so discovery and aggregation logic is verified in isolation
rather than depending on the current shape of the whole portfolio.
"""
from pathlib import Path

from runner import discover_projects, run_project_entrypoint, run_project_tests, summarize_tests

FIXTURES_ROOT = Path(__file__).parent / "fixtures"


def test_discover_finds_only_projects_with_tests_or_run():
    projects = discover_projects(FIXTURES_ROOT)
    slugs = {p.slug for p in projects}
    assert slugs == {"passing-project", "failing-project", "tests-only-project", "run-only-project"}
    assert "empty-project" not in slugs


def test_discover_flags_has_tests_and_has_run_correctly():
    projects = {p.slug: p for p in discover_projects(FIXTURES_ROOT)}
    assert projects["passing-project"].has_tests and projects["passing-project"].has_run
    assert projects["tests-only-project"].has_tests and not projects["tests-only-project"].has_run
    assert projects["run-only-project"].has_run and not projects["run-only-project"].has_tests


def test_run_project_tests_passing():
    projects = {p.slug: p for p in discover_projects(FIXTURES_ROOT)}
    result = run_project_tests(projects["passing-project"])
    assert result.exit_code == 0
    assert result.passed == 2
    assert result.failed == 0


def test_run_project_tests_failing():
    projects = {p.slug: p for p in discover_projects(FIXTURES_ROOT)}
    result = run_project_tests(projects["failing-project"])
    assert result.exit_code != 0
    assert result.passed == 1
    assert result.failed == 1


def test_run_project_tests_with_no_tests_is_a_clean_noop():
    projects = {p.slug: p for p in discover_projects(FIXTURES_ROOT)}
    result = run_project_tests(projects["run-only-project"])
    assert result.exit_code == 0
    assert result.passed == 0 and result.failed == 0


def test_failed_test_output_is_preserved_for_diagnostics():
    projects = {p.slug: p for p in discover_projects(FIXTURES_ROOT)}
    result = run_project_tests(projects["failing-project"])
    assert "FAILED" in result.output or "failed" in result.output


def test_run_project_entrypoint_success_and_failure():
    projects = {p.slug: p for p in discover_projects(FIXTURES_ROOT)}
    ok = run_project_entrypoint(projects["passing-project"])
    assert ok.ok and ok.exit_code == 0

    bad = run_project_entrypoint(projects["failing-project"])
    assert not bad.ok and bad.exit_code == 1


def test_run_project_entrypoint_with_no_run_py_is_a_clean_noop():
    projects = {p.slug: p for p in discover_projects(FIXTURES_ROOT)}
    result = run_project_entrypoint(projects["tests-only-project"])
    assert result.ok and result.exit_code == 0


def test_summarize_tests_aggregates_correctly():
    projects = discover_projects(FIXTURES_ROOT)
    results = [run_project_tests(p) for p in projects]
    summary = summarize_tests(results)
    assert summary["n_projects"] == 4
    assert summary["n_projects_passing"] == 3  # passing, tests-only, run-only all exit 0
    assert summary["n_projects_failing"] == 1  # failing-project
    assert summary["total_tests_passed"] == 2 + 1 + 1  # passing(2) + failing(1 of 2) + tests-only(1)
    assert summary["total_tests_failed"] == 1
