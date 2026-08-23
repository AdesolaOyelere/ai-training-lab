"""End-to-end test: the CLI's default demo run against the bundled fixtures
pins the same aggregate summary committed to results/results.json.
"""
import json
from pathlib import Path

from runner import discover_projects, run_project_tests, summarize_tests

HERE = Path(__file__).resolve().parent.parent
FIXTURES_ROOT = HERE / "tests" / "fixtures"


def test_fixture_run_pins_aggregate_summary():
    projects = discover_projects(FIXTURES_ROOT)
    results = [run_project_tests(p) for p in projects]
    summary = summarize_tests(results)
    assert summary == {
        "n_projects": 4,
        "n_projects_passing": 3,
        "n_projects_failing": 1,
        "total_tests_passed": 4,
        "total_tests_failed": 1,
    }


def test_committed_results_match_a_fresh_run():
    projects = discover_projects(FIXTURES_ROOT)
    fresh_summary = summarize_tests([run_project_tests(p) for p in projects])
    committed = json.loads((HERE / "results" / "results.json").read_text())
    assert fresh_summary == committed["summary"]
