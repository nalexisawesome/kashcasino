#!/usr/bin/env python3
"""Run the scenario suite in evals/scenarios.json against the operator scripts.

Unit tests pin the mechanics; these scenarios pin the judgement, so a rubric
change that quietly starts approving a bad product fails here.
"""

from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
TEMPLATE = ROOT / "assets" / "control-ledger-template.json"
SCENARIOS = Path(__file__).resolve().parent / "scenarios.json"


def load_module(name: str) -> ModuleType:
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def deep_merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(base)
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def run_scenario(scenario: dict[str, Any]) -> list[str]:
    script = scenario["script"]
    expect = scenario.get("expect", {})
    failures: list[str] = []

    if script == "gate_check":
        module = load_module("gate_check")
        ledger = deep_merge(json.loads(TEMPLATE.read_text(encoding="utf-8")), scenario["payload"])
        result = module.evaluate(ledger)
        if "advance_to" in expect:
            result["advance"] = module.check_advance(result, expect["advance_to"])
    else:
        module = load_module(script)
        if script == "evaluate_product":
            result = module.evaluate(scenario["payload"], 14)
        else:
            result = module.evaluate(scenario["payload"])

    if "verdict" in expect and result.get("verdict") != expect["verdict"]:
        failures.append(f"expected verdict {expect['verdict']}, got {result.get('verdict')}")
    if "current_gate" in expect and result.get("current_gate") != expect["current_gate"]:
        failures.append(
            f"expected current_gate {expect['current_gate']}, got {result.get('current_gate')}"
        )
    if "advance_permitted" in expect:
        actual = result.get("advance", {}).get("advance_permitted")
        if actual != expect["advance_permitted"]:
            failures.append(
                f"expected advance_permitted {expect['advance_permitted']}, got {actual}"
            )
    if "hard_failure_contains" in expect:
        needle = expect["hard_failure_contains"]
        if not any(needle in item for item in result.get("hard_failures", [])):
            failures.append(f"no hard failure containing {needle!r}")
    if "diagnosis_contains" in expect:
        needle = expect["diagnosis_contains"]
        if not any(needle in item for item in result.get("diagnoses", [])):
            failures.append(f"no diagnosis containing {needle!r}")
    if "blocker_contains" in expect:
        needle = expect["blocker_contains"]
        pooled = [b for gate in result.get("gates", []) for b in gate["blockers"]]
        if not any(needle in item for item in pooled):
            failures.append(f"no blocker containing {needle!r}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the operator scenario evals.")
    parser.add_argument("--scenarios", default=str(SCENARIOS))
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    suite = json.loads(Path(args.scenarios).read_text(encoding="utf-8"))
    passed = 0
    failed: list[tuple[str, list[str]]] = []

    for scenario in suite["scenarios"]:
        name = scenario["name"]
        try:
            failures = run_scenario(scenario)
        except Exception as exc:  # noqa: BLE001 - a raising scenario is a failing scenario
            failures = [f"raised {type(exc).__name__}: {exc}"]
        if failures:
            failed.append((name, failures))
            print(f"FAIL {name}")
            for failure in failures:
                print(f"       {failure}")
            if scenario.get("why"):
                print(f"       rationale: {scenario['why']}")
        else:
            passed += 1
            if args.verbose:
                print(f"pass {name}")

    print(f"\n{passed}/{len(suite['scenarios'])} scenarios passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
