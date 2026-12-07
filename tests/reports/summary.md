# Test report

Run: **2026-12-08 00:00 India Standard Time** with `uv run python tools/test_report.py`. Raw outputs in `tests/reports/`: `junit-python.xml`, `junit-java/`, `coverage-python/index.html`, `coverage-java/index.html`.

| Suite | Result | Line coverage |
|---|---|---|
| Python (pytest) | 77 tests: 77 passed, 0 failed, 0 skipped (pass rate 100.0%) | 58.2% of `src/` (branch-aware) |
| Java (JUnit 5, Gradle) | 23 tests: 23 passed, 0 failed, 0 skipped (pass rate 100.0%) | 46.9% (JaCoCo) |
| **All** | **100 tests: 100 passed, 0 failed, 0 skipped (pass rate 100.0%)** | |

By category: verification: 95 tests: 95 passed, 0 failed, 0 skipped (pass rate 100.0%); validation: 4 tests: 4 passed, 0 failed, 0 skipped (pass rate 100.0%); integration: 1 tests: 1 passed, 0 failed, 0 skipped (pass rate 100.0%)

