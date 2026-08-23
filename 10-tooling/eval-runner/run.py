#!/usr/bin/env python3
"""Discover and run every project's tests in a repo, and write a summary.

Examples:
    python run.py                       # list discovered projects
    python run.py --test                # run every project's tests, summarize
    python run.py --test --project sft-data-prep
    python run.py --report              # also write results/results.md
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from runner import discover_projects, run_project_tests, summarize_tests

HERE = Path(__file__).parent
REPO_ROOT = HERE.parent.parent  # 10-tooling/eval-runner -> repo root
# Default demo target: the bundled fixture projects, not the live repo — the live
# project count grows over time, which would make committed sample output stale the
# moment another project is added. Pass --root .. .. (or any repo root) for the real thing.
DEFAULT_DEMO_ROOT = HERE / "tests" / "fixtures"


def write_report(results: dict, path: Path) -> None:
    lines = [
        "# Eval Runner — Results",
        "",
        f"- Projects discovered: **{results['summary']['n_projects']}**",
        f"- Passing: **{results['summary']['n_projects_passing']}**",
        f"- Failing: **{results['summary']['n_projects_failing']}**",
        f"- Total tests passed: **{results['summary']['total_tests_passed']}**",
        f"- Total tests failed: **{results['summary']['total_tests_failed']}**",
        "",
        "| Project | Passed | Failed | Exit code |",
        "|---|---|---|---|",
    ]
    for it in results["items"]:
        lines.append(f"| `{it['slug']}` | {it['passed']} | {it['failed']} | {it['exit_code']} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--root", default=str(DEFAULT_DEMO_ROOT),
        help=f"repo root to discover projects under (default: bundled fixtures; pass {REPO_ROOT} for the real repo)",
    )
    ap.add_argument("--test", action="store_true", help="run tests for discovered projects")
    ap.add_argument("--project", help="limit to a single project slug")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    projects = discover_projects(Path(args.root))
    if args.project:
        projects = [p for p in projects if p.slug == args.project]
        if not projects:
            raise SystemExit(f"no project found with slug {args.project!r}")

    if not args.test:
        for p in projects:
            print(f"{p.category}/{p.slug}  tests={p.has_tests}  run={p.has_run}")
        print(f"\n{len(projects)} project(s) discovered")
        return 0

    test_results = [run_project_tests(p) for p in projects]
    summary = summarize_tests(test_results)
    payload = {
        "summary": summary,
        "items": [
            {"slug": r.slug, "passed": r.passed, "failed": r.failed, "exit_code": r.exit_code}
            for r in test_results
        ],
    }

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if args.report:
        write_report(payload, out_dir / "results.md")

    for r in test_results:
        status = "OK" if r.exit_code == 0 else "FAIL"
        print(f"{status:4s} {r.slug}  {r.passed} passed, {r.failed} failed")
    print(f"\n{summary['n_projects_passing']}/{summary['n_projects']} projects passing")
    return 0 if summary["n_projects_failing"] == 0 else 1


if __name__ == "__main__":
    os.chdir(HERE)
    raise SystemExit(main())
