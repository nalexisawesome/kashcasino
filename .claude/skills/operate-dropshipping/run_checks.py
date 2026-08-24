#!/usr/bin/env python3
"""Run the skill's unit tests and scenario evals. Stdlib only, no dependencies."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_unit_tests() -> bool:
    sys.path.insert(0, str(ROOT / "tests"))
    loader = unittest.TestLoader()
    suite = loader.discover(str(ROOT / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    return result.wasSuccessful()


def run_evals() -> bool:
    completed = subprocess.run(
        [sys.executable, str(ROOT / "evals" / "run_evals.py")], check=False
    )
    return completed.returncode == 0


def main() -> int:
    print("== unit tests ==")
    tests_ok = run_unit_tests()
    print("\n== scenario evals ==")
    evals_ok = run_evals()
    print(f"\nunit tests: {'PASS' if tests_ok else 'FAIL'} | evals: {'PASS' if evals_ok else 'FAIL'}")
    return 0 if tests_ok and evals_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
