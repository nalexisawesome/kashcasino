#!/usr/bin/env python3
"""Compute which revenue gate a control ledger has actually reached.

The gate sequence in SKILL.md is only as strong as its enforcement. This
script derives the current gate from recorded evidence instead of from an
assertion, so a gate cannot be declared complete while its "done when"
condition is unmet.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable

PASSING_PRODUCT_VERDICTS = {"SAMPLE_REQUIRED", "LAUNCH_CANDIDATE"}
TERMINAL_OUTCOMES = {"SCALE", "ITERATE", "KILLED"}


def load_ledger(path: str) -> dict[str, Any]:
    if path == "-":
        return json.load(sys.stdin)
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def dig(ledger: dict[str, Any], *keys: str) -> Any:
    node: Any = ledger
    for key in keys:
        if not isinstance(node, dict):
            return None
        node = node.get(key)
    return node


def positive(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def non_negative(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0


def filled(value: Any) -> bool:
    return isinstance(value, str) and value.strip() != ""


def check_gate_0(ledger: dict[str, Any]) -> list[str]:
    cash = dig(ledger, "cash_guardrails") or {}
    blockers: list[str] = []
    if not positive(cash.get("available_test_cash")):
        blockers.append("available_test_cash is not a positive number")
    if not non_negative(cash.get("protected_reserve_floor")):
        blockers.append("protected_reserve_floor is not recorded")
    if not positive(cash.get("max_weekly_loss")):
        blockers.append("max_weekly_loss is not a positive number")
    if not positive(cash.get("daily_ad_cap")):
        blockers.append("daily_ad_cap is not a positive number")
    if not cash.get("authorized_markets"):
        blockers.append("authorized_markets is empty")
    if not filled(cash.get("jurisdiction")):
        blockers.append("jurisdiction is not recorded")
    accounts = cash.get("accounts") or {}
    unknown = sorted(k for k, v in accounts.items() if str(v).lower() == "unknown")
    if unknown:
        blockers.append(f"account status is unknown for: {', '.join(unknown)}")
    if not accounts:
        blockers.append("no account statuses are recorded")
    return blockers


def check_gate_1(ledger: dict[str, Any]) -> list[str]:
    products = ledger.get("products") or []
    blockers: list[str] = []
    if not products:
        blockers.append("no products have been evaluated")
        return blockers
    passing = [p for p in products if str(p.get("verdict", "")).upper() in PASSING_PRODUCT_VERDICTS]
    if not passing:
        blockers.append("no product reached SAMPLE_REQUIRED or LAUNCH_CANDIDATE")
    undecided = [
        str(p.get("name") or "unnamed") for p in products if not filled(p.get("verdict"))
    ]
    if undecided:
        blockers.append(f"products without a recorded verdict: {', '.join(undecided)}")
    unsourced = [
        str(p.get("name") or "unnamed")
        for p in products
        if str(p.get("verdict", "")).upper() in PASSING_PRODUCT_VERDICTS
        and not filled(p.get("evidence_url"))
    ]
    if unsourced:
        blockers.append(f"passing products without an evidence_url: {', '.join(unsourced)}")
    return blockers


def check_gate_2(ledger: dict[str, Any]) -> list[str]:
    supplier = dig(ledger, "supplier") or {}
    blockers: list[str] = []
    if not filled(supplier.get("selected")):
        blockers.append("no supplier is selected")
    if supplier.get("landed_cost_verified") is not True:
        blockers.append("landed cost is not verified")
    if supplier.get("shipping_verified") is not True:
        blockers.append("shipping is not verified")
    if not filled(supplier.get("returns_terms")):
        blockers.append("return/replacement terms are not recorded")
    if str(supplier.get("sample_status", "")).lower() != "pass":
        blockers.append(
            f"physical sample has not passed (status: {supplier.get('sample_status')})"
        )
    return blockers


def check_gate_3(ledger: dict[str, Any]) -> list[str]:
    econ = dig(ledger, "economics") or {}
    cash = dig(ledger, "cash_guardrails") or {}
    blockers: list[str] = []
    if not positive(econ.get("contribution_margin_before_ads")):
        blockers.append("contribution margin before ads is not positive")
    if not positive(econ.get("break_even_cac")):
        blockers.append("break-even CAC is not recorded")
    if not positive(econ.get("break_even_roas")):
        blockers.append("break-even ROAS is not recorded")
    downside = econ.get("approved_max_downside")
    if not positive(downside):
        blockers.append("approved maximum downside is not recorded")
    else:
        test_cash = cash.get("available_test_cash")
        reserve = cash.get("protected_reserve_floor")
        if positive(test_cash) and downside > test_cash:
            blockers.append(
                f"approved_max_downside ({downside}) exceeds available_test_cash ({test_cash})"
            )
        if positive(test_cash) and non_negative(reserve) and downside > test_cash - reserve:
            blockers.append(
                f"approved_max_downside ({downside}) breaches the protected reserve floor"
            )
    return blockers


def check_gate_4(ledger: dict[str, Any]) -> list[str]:
    store = dig(ledger, "store") or {}
    pages = store.get("required_pages") or {}
    settings = store.get("settings") or {}
    blockers: list[str] = []
    if not pages:
        blockers.append("no required pages are tracked")
    missing_pages = sorted(k for k, v in pages.items() if v is not True)
    if missing_pages:
        blockers.append(f"incomplete pages: {', '.join(missing_pages)}")
    if not settings:
        blockers.append("no store settings are tracked")
    missing_settings = sorted(k for k, v in settings.items() if v is not True)
    if missing_settings:
        blockers.append(f"incomplete settings: {', '.join(missing_settings)}")
    placeholders = store.get("placeholders_or_unsupported_claims") or []
    if placeholders:
        blockers.append(f"unresolved placeholders or unsupported claims: {len(placeholders)}")
    return blockers


def check_gate_5(ledger: dict[str, Any]) -> list[str]:
    creatives = ledger.get("creatives") or []
    blockers: list[str] = []
    if len(creatives) < 3:
        blockers.append(f"only {len(creatives)} creatives recorded; at least 3 are required")
    for creative in creatives:
        label = str(creative.get("creative_id") or "unnamed")
        if not filled(creative.get("hypothesis")):
            blockers.append(f"creative {label} has no hypothesis")
        if not filled(creative.get("controlled_variable")):
            blockers.append(f"creative {label} has no controlled variable")
        if creative.get("compliance_reviewed") is not True:
            blockers.append(f"creative {label} has not passed compliance review")
    return blockers


def check_gate_6(ledger: dict[str, Any]) -> list[str]:
    qa = dig(ledger, "launch_qa") or {}
    blockers: list[str] = []
    if qa.get("checkout_path_verified") is not True:
        blockers.append("the ad-to-tracking checkout path is not verified")
    if qa.get("test_order_passed") is not True:
        blockers.append("no test order has passed")
    if qa.get("tracking_events_verified") is not True:
        blockers.append("tracking/conversion events are not verified")
    return blockers


def check_gate_7(ledger: dict[str, Any]) -> list[str]:
    campaign = dig(ledger, "campaign") or {}
    blockers: list[str] = []
    if not non_negative(campaign.get("spend")):
        blockers.append("campaign spend is not recorded")
    if not non_negative(campaign.get("purchases")):
        blockers.append("campaign purchases are not recorded")
    if campaign.get("decision_threshold_reached") is not True:
        blockers.append("the precommitted decision threshold has not been reached")
    return blockers


def check_gate_8(ledger: dict[str, Any]) -> list[str]:
    verdict = str(dig(ledger, "outcome", "verdict") or "").upper()
    if verdict not in TERMINAL_OUTCOMES:
        return [f"outcome verdict must be one of {sorted(TERMINAL_OUTCOMES)} (found: {verdict or 'none'})"]
    return []


GATES: list[tuple[int, str, Callable[[dict[str, Any]], list[str]]]] = [
    (0, "Cash and account guardrails", check_gate_0),
    (1, "Product radar and validation", check_gate_1),
    (2, "Supplier and product reality", check_gate_2),
    (3, "Economics and offer", check_gate_3),
    (4, "Testing store and product page", check_gate_4),
    (5, "Controlled creative system", check_gate_5),
    (6, "Launch QA", check_gate_6),
    (7, "Paid test", check_gate_7),
    (8, "Diagnose, scale, iterate, or kill", check_gate_8),
]


def evaluate(ledger: dict[str, Any]) -> dict[str, Any]:
    results = []
    current_gate = None
    for gate_id, name, check in GATES:
        blockers = check(ledger)
        complete = not blockers
        results.append(
            {"gate": gate_id, "name": name, "complete": complete, "blockers": blockers}
        )
        if current_gate is None and not complete:
            current_gate = gate_id
    all_complete = current_gate is None
    return {
        "current_gate": 8 if all_complete else current_gate,
        "all_gates_complete": all_complete,
        "gates": results,
        "blockers": [] if all_complete else results[current_gate]["blockers"],
    }


def check_advance(report: dict[str, Any], target: int) -> dict[str, Any]:
    """A gate may be entered only when every earlier gate is complete."""
    unmet = [g for g in report["gates"] if g["gate"] < target and not g["complete"]]
    permitted = not unmet
    return {
        "requested_gate": target,
        "advance_permitted": permitted,
        "unmet_prerequisites": [
            {"gate": g["gate"], "name": g["name"], "blockers": g["blockers"]} for g in unmet
        ],
    }


def to_markdown(report: dict[str, Any]) -> str:
    lines = [f"## Current gate: {report['current_gate']}"]
    for gate in report["gates"]:
        mark = "x" if gate["complete"] else " "
        lines.append(f"- [{mark}] Gate {gate['gate']} — {gate['name']}")
        for blocker in gate["blockers"]:
            lines.append(f"      - {blocker}")
    advance = report.get("advance")
    if advance:
        verdict = "PERMITTED" if advance["advance_permitted"] else "BLOCKED"
        lines.append(f"### Advance to gate {advance['requested_gate']}: {verdict}")
        for unmet in advance["unmet_prerequisites"]:
            lines.append(f"- Gate {unmet['gate']} ({unmet['name']}): {'; '.join(unmet['blockers'])}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Derive the current revenue gate from a control ledger.",
        epilog=(
            "Reads the JSON control ledger (see assets/control-ledger-template.json). "
            "With --advance-to, exits 1 when an earlier gate is incomplete, so gate "
            "transitions can be enforced rather than asserted."
        ),
    )
    parser.add_argument("input", help="Ledger JSON path or - for stdin")
    parser.add_argument(
        "--advance-to",
        type=int,
        metavar="GATE",
        help="Check whether the ledger permits entering this gate (0-8)",
    )
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()
    if args.advance_to is not None and not 0 <= args.advance_to <= 8:
        print("error: --advance-to must be between 0 and 8", file=sys.stderr)
        return 2
    try:
        report = evaluate(load_ledger(args.input))
    except (OSError, json.JSONDecodeError, ValueError, AttributeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.advance_to is not None:
        report["advance"] = check_advance(report, args.advance_to)
    print(to_markdown(report) if args.markdown else json.dumps(report, indent=2))
    if args.advance_to is not None and not report["advance"]["advance_permitted"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
