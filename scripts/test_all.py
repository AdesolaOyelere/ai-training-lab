#!/usr/bin/env python3
"""Run every project's tests in an isolated subprocess.

Projects in this repository are deliberately self-contained and sometimes reuse module
names such as ``eval`` and ``run``. Running every test in one Python interpreter can
therefore create cross-project import collisions. This script is the canonical
repository-wide test command: each project gets its own working directory and process.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER_DIR = ROOT / "10-tooling" / "eval-runner"
sys.path.insert(0, str(RUNNER_DIR))

from runner import discover_projects, run_project_tests, summarize_tests  # noqa: E402


def main() -> int:
    projects = discover_projects(ROOT)
    results = []
    for project in projects:
        result = run_project_tests(project)
        results.append(result)
        status = "PASS" if result.exit_code == 0 else "FAIL"
        print(f"{status:4s} {project.category}/{project.slug}: {result.passed} passed, {result.failed} failed")
        if result.exit_code != 0 and result.output:
            print(result.output.rstrip())

    summary = summarize_tests(results)
    print(
        f"\n{summary['n_projects_passing']}/{summary['n_projects']} projects passing | "
        f"{summary['total_tests_passed']} tests passed | {summary['total_tests_failed']} failed"
    )
    return 1 if summary["n_projects_failing"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
