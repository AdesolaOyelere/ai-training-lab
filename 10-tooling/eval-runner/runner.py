"""Discover and run every project's tests (and optionally its run.py) in a
repo laid out like this one: `<NN>-<category>/<slug>/` folders, each
optionally holding `tests/test_*.py` and/or a `run.py` entry point.

Kept dependency-free (subprocess + pathlib only) so it can run anywhere
Python and pytest are already installed — no extra install step for a tool
whose whole job is running other things.
"""
from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ProjectInfo:
    slug: str
    category: str
    path: Path
    has_tests: bool
    has_run: bool


@dataclass
class TestResult:
    slug: str
    passed: int
    failed: int
    exit_code: int
    output: str


@dataclass
class RunResult:
    slug: str
    ok: bool
    exit_code: int
    output: str


def discover_projects(root: Path) -> list[ProjectInfo]:
    """Find every `<NN>-*/*/ ` project folder under `root` that has tests and/or run.py."""
    projects = []
    for category_dir in sorted(root.glob("[0-9][0-9]-*")):
        if not category_dir.is_dir():
            continue
        for project_dir in sorted(category_dir.iterdir()):
            if not project_dir.is_dir():
                continue
            has_tests = any(project_dir.glob("tests/test_*.py")) or any(project_dir.glob("test_*.py"))
            has_run = (project_dir / "run.py").is_file()
            if has_tests or has_run:
                projects.append(ProjectInfo(
                    slug=project_dir.name, category=category_dir.name,
                    path=project_dir, has_tests=has_tests, has_run=has_run,
                ))
    return projects


def _parse_pytest_summary(output: str) -> tuple[int, int]:
    """Pull passed/failed counts out of pytest's short summary line, e.g.
    '5 passed in 0.02s' or '3 passed, 2 failed in 0.10s'."""
    passed = failed = 0
    for line in output.splitlines():
        if " passed" not in line and " failed" not in line:
            continue
        words = line.replace(",", " ").split()
        for i, word in enumerate(words):
            if word == "passed" and i > 0 and words[i - 1].isdigit():
                passed = int(words[i - 1])
            elif word == "failed" and i > 0 and words[i - 1].isdigit():
                failed = int(words[i - 1])
    return passed, failed


def run_project_tests(project: ProjectInfo, timeout: float = 60.0) -> TestResult:
    if not project.has_tests:
        return TestResult(slug=project.slug, passed=0, failed=0, exit_code=0, output="(no tests)")
    proc = subprocess.run(
        # -o addopts="" overrides any addopts inherited from an ini file found by pytest's
        # upward rootdir search (e.g. this repo's own pyproject.toml) — without it, a
        # project nested under another pytest-configured repo can get "-q" applied twice,
        # which raises pytest into a quiet level that drops the summary line this parses.
        [sys.executable, "-m", "pytest", "-q", "-o", "addopts="],
        cwd=project.path, capture_output=True, text=True, timeout=timeout,
    )
    passed, failed = _parse_pytest_summary(proc.stdout)
    output = proc.stdout + proc.stderr
    return TestResult(slug=project.slug, passed=passed, failed=failed, exit_code=proc.returncode, output=output)


def run_project_entrypoint(project: ProjectInfo, timeout: float = 60.0) -> RunResult:
    if not project.has_run:
        return RunResult(slug=project.slug, ok=True, exit_code=0, output="(no run.py)")
    proc = subprocess.run(
        [sys.executable, "run.py"],
        cwd=project.path, capture_output=True, text=True, timeout=timeout,
    )
    return RunResult(
        slug=project.slug, ok=proc.returncode == 0, exit_code=proc.returncode,
        output=proc.stdout + proc.stderr,
    )


def summarize_tests(results: list[TestResult]) -> dict:
    return {
        "n_projects": len(results),
        "n_projects_passing": sum(1 for r in results if r.exit_code == 0),
        "n_projects_failing": sum(1 for r in results if r.exit_code != 0),
        "total_tests_passed": sum(r.passed for r in results),
        "total_tests_failed": sum(r.failed for r in results),
    }
