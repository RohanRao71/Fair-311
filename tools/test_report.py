"""Run every test suite and write the test report.

    uv run python tools/test_report.py [--skip-java] [--skip-python]

1. ``pytest`` with JUnit XML and coverage (HTML + XML) of ``src/``;
2. ``gradlew cleanTest test jacocoTestReport`` (JUnit XML + JaCoCo HTML/XML);
3. collects everything under ``tests/reports/``: ``junit-python.xml``, ``junit-java/``,
   ``coverage-python/`` (HTML), ``coverage-java/`` (HTML), ``summary.md``;
4. writes ``docs/TEST_REPORT.md``: one row per test (name, category, what it checks, result),
   pass rates, coverage percentages and the date.

Exit status is non-zero if any test failed.
"""

from __future__ import annotations

import argparse
import ast
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "tests" / "reports"
JAVA = ROOT / "stream-java"

# category of each test file / class (everything else is verification)
CATEGORY = {"test_validation": "validation", "test_kafka_integration": "integration"}
# what a Java test class checks, prefixed to the humanised method name
JAVA_CONTEXT = {"BacklogAppTest": "Topology (parity scenario with tests/test_simulator.py)",
                "BacklogTopologyTest": "Topology (TopologyTestDriver)",
                "JsonContractTest": "Java <-> Python JSON",
                "SchemaContractTest": "JSON Schema contract"}


@dataclass
class Case:
    suite: str      # python | java
    file: str       # module or class
    name: str
    category: str
    what: str
    result: str     # passed | failed | skipped
    seconds: float


def humanise(name: str) -> str:
    name = re.sub(r"\[.*\]$", "", name)
    name = re.sub(r"^test_", "", name)
    words = re.sub(r"(?<!^)(?=[A-Z])", " ", name).replace("_", " ").lower()
    return words[:1].upper() + words[1:]


def python_docstrings() -> dict[tuple[str, str], str]:
    """(module, test function) -> first sentence of its docstring."""
    out = {}
    for path in (ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                doc = ast.get_docstring(node)
                if doc:
                    out[(path.stem, node.name)] = " ".join(doc.split("\n\n")[0].split())
    return out


def parse_junit(path: Path, suite: str, docs: dict[tuple[str, str], str]) -> list[Case]:
    cases = []
    for tc in ET.parse(path).getroot().iter("testcase"):
        cls, name = tc.get("classname", ""), tc.get("name", "")
        if tc.find("failure") is not None or tc.find("error") is not None:
            result = "failed"
        elif tc.find("skipped") is not None:
            result = "skipped"
        else:
            result = "passed"
        if suite == "python":
            module = cls.split(".")[-1]
            base = re.sub(r"\[.*\]$", "", name)
            what = docs.get((module, base), humanise(name))
            params = re.search(r"\[(.*)\]$", name)
            if params and (module, base) in docs:
                what += f" [{params.group(1)}]"
            cat = CATEGORY.get(module, "verification")
            file = f"tests/{module}.py"
        else:
            short = cls.split(".")[-1]
            what = f"{JAVA_CONTEXT.get(short, short)}: {humanise(name.split('(')[0])}"
            cat, file = "verification", short
        cases.append(Case(suite, file, name, cat, what, result, float(tc.get("time", 0))))
    return cases


def run(cmd: list[str], cwd: Path) -> int:
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=cwd, check=False).returncode


def python_suite() -> tuple[int, float | None]:
    REPORTS.mkdir(parents=True, exist_ok=True)
    cov_html = REPORTS / "coverage-python"
    shutil.rmtree(cov_html, ignore_errors=True)
    code = run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                f"--junitxml={REPORTS / 'junit-python.xml'}", "--cov=src", "--cov-branch",
                f"--cov-report=html:{cov_html}", f"--cov-report=xml:{REPORTS / 'coverage-python.xml'}",
                "--cov-report=term"], ROOT)
    cov = None
    xml = REPORTS / "coverage-python.xml"
    if xml.exists():
        cov = float(ET.parse(xml).getroot().get("line-rate", 0)) * 100
    return code, cov


def java_suite() -> tuple[int, float | None]:
    gradlew = JAVA / ("gradlew.bat" if os.name == "nt" else "gradlew")
    code = run([str(gradlew), "cleanTest", "test", "jacocoTestReport", "--console=plain"], JAVA)
    dst = REPORTS / "junit-java"
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(JAVA / "build" / "test-results" / "test", dst, ignore=shutil.ignore_patterns("binary"))
    jacoco = JAVA / "build" / "reports" / "jacoco" / "test"
    shutil.rmtree(REPORTS / "coverage-java", ignore_errors=True)
    if (jacoco / "html").exists():
        shutil.copytree(jacoco / "html", REPORTS / "coverage-java")
    cov = None
    xml = jacoco / "jacocoTestReport.xml"
    if xml.exists():
        for c in ET.parse(xml).getroot().findall("counter"):
            if c.get("type") == "LINE":
                missed, covered = int(c.get("missed", 0)), int(c.get("covered", 0))
                cov = 100 * covered / (missed + covered)
    return code, cov


def write_reports(cases: list[Case], cov_py: float | None, cov_java: float | None) -> str:
    now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")

    def counts(sel: list[Case]) -> str:
        p = sum(c.result == "passed" for c in sel)
        f = sum(c.result == "failed" for c in sel)
        s = sum(c.result == "skipped" for c in sel)
        run_ = p + f
        rate = f"{100 * p / run_:.1f}%" if run_ else "n/a"
        return f"{len(sel)} tests: {p} passed, {f} failed, {s} skipped (pass rate {rate})"

    py = [c for c in cases if c.suite == "python"]
    jv = [c for c in cases if c.suite == "java"]
    lines = [
        "# Test report", "",
        f"Run: **{now}** with `uv run python tools/test_report.py`. Raw outputs in `tests/reports/`: "
        "`junit-python.xml`, `junit-java/`, `coverage-python/index.html`, `coverage-java/index.html`.", "",
        "| Suite | Result | Line coverage |", "|---|---|---|",
        f"| Python (pytest) | {counts(py)} | {cov_py:.1f}% of `src/` (branch-aware) |" if cov_py is not None
        else f"| Python (pytest) | {counts(py)} | n/a |",
        f"| Java (JUnit 5, Gradle) | {counts(jv)} | {cov_java:.1f}% (JaCoCo) |" if cov_java is not None
        else f"| Java (JUnit 5, Gradle) | {counts(jv)} | n/a |",
        f"| **All** | **{counts(cases)}** | |", "",
        "By category: " + "; ".join(f"{cat}: {counts([c for c in cases if c.category == cat])}"
                                     for cat in ("verification", "validation", "integration")), "",
        "Categories: **verification** = the code does what it specifies (toy optima, invariants, topology "
        "semantics, contracts, API); **validation** = the method is right for the problem (estimator recovery "
        "against known truth, reconstruction of HPD's real waits, fairness sanity); **integration** = the "
        "real Kafka + Java + Python stack end to end (skipped when no broker is running).", "",
        "| # | Test | Category | What it checks | Result |", "|---|---|---|---|---|",
    ]
    order = {"verification": 0, "validation": 1, "integration": 2}
    icon = {"passed": "✅ passed", "failed": "❌ failed", "skipped": "⏭ skipped"}
    for i, c in enumerate(sorted(cases, key=lambda c: (order[c.category], c.suite, c.file, c.name)), 1):
        what = c.what.replace("|", "\\|")
        lines.append(f"| {i} | `{c.file}::{c.name}` | {c.category} | {what} | {icon[c.result]} |")
    val = sorted(REPORTS.glob("validation_*.csv"))
    if val:
        lines += ["", "## Validation outputs", ""]
        lines += [f"- [`tests/reports/{p.name}`](../tests/reports/{p.name})" for p in val]
    text = "\n".join(lines) + "\n"
    (ROOT / "docs" / "TEST_REPORT.md").write_text(text, encoding="utf-8")
    summary = "\n".join(lines[:12]) + "\n"
    (REPORTS / "summary.md").write_text(summary, encoding="utf-8")
    return summary


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skip-java", action="store_true")
    ap.add_argument("--skip-python", action="store_true")
    args = ap.parse_args()
    code_py = code_java = 0
    cov_py = cov_java = None
    if not args.skip_python:
        code_py, cov_py = python_suite()
    if not args.skip_java:
        code_java, cov_java = java_suite()
    docs = python_docstrings()
    cases: list[Case] = []
    if (REPORTS / "junit-python.xml").exists():
        cases += parse_junit(REPORTS / "junit-python.xml", "python", docs)
    for p in sorted((REPORTS / "junit-java").glob("TEST-*.xml")):
        cases += parse_junit(p, "java", docs)
    print(write_reports(cases, cov_py, cov_java))
    sys.exit(1 if code_py or code_java or any(c.result == "failed" for c in cases) else 0)


if __name__ == "__main__":
    main()
