#!/usr/bin/env python3
"""Score a dropshipping product against the operator's research gates."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

LAUNCH_THRESHOLD = 75.0

# Momentum ramp: 0 points at 0 days of proven advertising, full credit at 45 days.
MOMENTUM_FULL_CREDIT_DAYS = 45.0
# Saturation: competitor count drives the penalty, ad duration amplifies it.
SATURATION_COMPETITOR_FLOOR = 8.0
SATURATION_COMPETITOR_RANGE = 32.0
SATURATION_DAYS_FLOOR = 120.0
SATURATION_DAYS_RANGE = 240.0
SATURATION_KILL = 0.8
# Economics: no credit at 2x landed cost, full credit at 6x.
ECONOMICS_FLOOR_MULTIPLE = 2.0
ECONOMICS_RANGE_MULTIPLE = 4.0


def load_payload(path: str) -> dict[str, Any]:
    if path == "-":
        return json.load(sys.stdin)
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def as_number(payload: dict[str, Any], key: str) -> float:
    value = payload.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{key} must be a number")
    return float(value)


def optional_number(payload: dict[str, Any], key: str) -> float | None:
    if payload.get(key) is None:
        return None
    return as_number(payload, key)


def bounded_rating(payload: dict[str, Any], key: str) -> float:
    value = as_number(payload, key)
    if not 0 <= value <= 5:
        raise ValueError(f"{key} must be between 0 and 5")
    return value


def saturation_index(active_ad_days: float, competitor_count: float | None) -> float:
    """Return 0.0 (fresh market) to 1.0 (commoditized).

    A product advertised for a long time by very few sellers is a durable
    winner, not a saturated one, so competitor count drives the penalty and
    duration only amplifies it.
    """
    if competitor_count is None:
        return 0.0
    competitors = clamp(
        (competitor_count - SATURATION_COMPETITOR_FLOOR) / SATURATION_COMPETITOR_RANGE, 0, 1
    )
    duration = clamp((active_ad_days - SATURATION_DAYS_FLOOR) / SATURATION_DAYS_RANGE, 0, 1)
    return round(competitors * (0.5 + 0.5 * duration), 3)


def evaluate(
    payload: dict[str, Any],
    max_shipping_days: float,
    launch_threshold: float = LAUNCH_THRESHOLD,
) -> dict[str, Any]:
    name = str(payload.get("name") or "Unnamed product")
    currency = str(payload.get("currency", "USD")).upper()
    active_ad_days = as_number(payload, "active_ad_days")
    demand = bounded_rating(payload, "cross_channel_demand")
    unique = bounded_rating(payload, "unique_mechanism")
    pain = bounded_rating(payload, "pain_severity")
    wow = bounded_rating(payload, "wow_factor")
    supplier = bounded_rating(payload, "supplier_quality")
    sale_price = as_number(payload, "sale_price")
    landed_cost = as_number(payload, "landed_cost")
    shipping_days = as_number(payload, "shipping_days")
    competitor_count = optional_number(payload, "competitor_count")
    if sale_price <= 0 or landed_cost <= 0:
        raise ValueError("sale_price and landed_cost must be greater than zero")
    if active_ad_days < 0 or shipping_days < 0:
        raise ValueError("active_ad_days and shipping_days cannot be negative")
    if competitor_count is not None and competitor_count < 0:
        raise ValueError("competitor_count cannot be negative")

    claim_risk = str(payload.get("claim_risk", "unknown")).lower()
    platform_risk = str(payload.get("platform_risk", "unknown")).lower()
    sample_status = str(payload.get("sample_status", "not_ordered")).lower()
    allowed_risks = {"low", "medium", "high", "unknown"}
    if claim_risk not in allowed_risks or platform_risk not in allowed_risks:
        raise ValueError("claim_risk and platform_risk must be low, medium, high, or unknown")
    if sample_status not in {"not_ordered", "ordered", "pass", "fail"}:
        raise ValueError("sample_status must be not_ordered, ordered, pass, or fail")

    multiple = sale_price / landed_cost
    gross_margin = (sale_price - landed_cost) / sale_price
    saturation = saturation_index(active_ad_days, competitor_count)

    momentum_base = clamp(active_ad_days / MOMENTUM_FULL_CREDIT_DAYS, 0, 1) * 15
    momentum_score = momentum_base * (1 - saturation)
    demand_score = demand / 5 * 20
    unique_score = unique / 5 * 10
    pain_score = pain / 5 * 15
    wow_score = wow / 5 * 10
    economics_score = clamp(
        (multiple - ECONOMICS_FLOOR_MULTIPLE) / ECONOMICS_RANGE_MULTIPLE * 15, 0, 15
    )
    if shipping_days <= 7:
        shipping_score = 10.0
    elif shipping_days <= 12:
        shipping_score = 8.0
    elif shipping_days <= max_shipping_days:
        shipping_score = 5.0
    else:
        shipping_score = 0.0
    supplier_score = supplier / 5 * 5
    score = round(
        momentum_score
        + demand_score
        + unique_score
        + pain_score
        + wow_score
        + economics_score
        + shipping_score
        + supplier_score,
        1,
    )

    hard_failures: list[str] = []
    missing_proof: list[str] = []
    if active_ad_days < 14:
        hard_failures.append("Competitor demand evidence is younger than 14 days")
    if demand < 3:
        hard_failures.append("Cross-channel demand is below 3/5")
    if unique < 3:
        hard_failures.append("Unique mechanism or angle is below 3/5")
    if pain < 3:
        hard_failures.append("Pain severity is below 3/5")
    if wow < 3:
        hard_failures.append("Visual stopping power is below 3/5")
    if multiple < 3:
        hard_failures.append("Sale price is below three times landed cost")
    if shipping_days > max_shipping_days:
        hard_failures.append(f"Shipping exceeds the {max_shipping_days:g}-day ceiling")
    if claim_risk == "high" or platform_risk == "high":
        hard_failures.append("Claim or platform risk is high")
    if sample_status == "fail":
        hard_failures.append("Physical sample failed")
    if saturation >= SATURATION_KILL:
        hard_failures.append(
            f"Market is saturated ({competitor_count:g} sellers over "
            f"{active_ad_days:g} days; index {saturation})"
        )
    if claim_risk == "unknown":
        missing_proof.append("Claim risk is unverified")
    if platform_risk == "unknown":
        missing_proof.append("Platform risk is unverified")
    if sample_status in {"not_ordered", "ordered"}:
        missing_proof.append("Physical sample has not passed")
    if competitor_count is None:
        missing_proof.append("Competitor count is unknown, so saturation is unscored")

    if hard_failures:
        verdict = "KILL"
    elif score < launch_threshold:
        verdict = "VALIDATE_MORE"
    elif missing_proof:
        verdict = "SAMPLE_REQUIRED"
    else:
        verdict = "LAUNCH_CANDIDATE"

    return {
        "name": name,
        "currency": currency,
        "score": score,
        "verdict": verdict,
        "sale_to_landed_cost_multiple": round(multiple, 2),
        "gross_margin_before_other_costs_pct": round(gross_margin * 100, 1),
        "saturation_index": saturation,
        "score_breakdown": {
            "momentum": round(momentum_score, 1),
            "demand": round(demand_score, 1),
            "unique_mechanism": round(unique_score, 1),
            "pain": round(pain_score, 1),
            "wow": round(wow_score, 1),
            "economics": round(economics_score, 1),
            "shipping": round(shipping_score, 1),
            "supplier": round(supplier_score, 1),
        },
        "hard_failures": hard_failures,
        "missing_proof": missing_proof,
        "next_action": {
            "KILL": "Record the failure and evaluate the next candidate",
            "VALIDATE_MORE": "Gather stronger demand, supplier, shipping, or economics evidence",
            "SAMPLE_REQUIRED": "Resolve risk checks and pass a physical sample/test order",
            "LAUNCH_CANDIDATE": "Advance to offer, store, creative, and launch QA",
        }[verdict],
        "note": (
            "Ratings are judgement inputs, not measurements. Record a source URL and "
            "observation date for every rating of 4 or 5 in the control ledger."
        ),
    }


def to_markdown(result: dict[str, Any]) -> str:
    failures = "; ".join(result["hard_failures"]) or "None"
    missing = "; ".join(result["missing_proof"]) or "None"
    return "\n".join(
        [
            f"### {result['name']}",
            f"- Score: {result['score']}/100",
            f"- Verdict: {result['verdict']}",
            f"- Price / landed cost: {result['sale_to_landed_cost_multiple']}x ({result['currency']})",
            f"- Gross margin before other costs: {result['gross_margin_before_other_costs_pct']}%",
            f"- Saturation index: {result['saturation_index']}",
            f"- Score breakdown: {json.dumps(result['score_breakdown'], sort_keys=True)}",
            f"- Hard failures: {failures}",
            f"- Missing proof: {missing}",
            f"- Next action: {result['next_action']}",
            f"_{result['note']}_",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate one product from a JSON file or stdin.",
        epilog=(
            "Required keys: name, active_ad_days, cross_channel_demand, "
            "unique_mechanism, pain_severity, wow_factor, supplier_quality, "
            "sale_price, landed_cost, shipping_days, claim_risk, platform_risk, "
            "sample_status. Optional keys: competitor_count (distinct sellers or "
            "advertisers running this product; omitting it leaves saturation "
            "unscored), currency. Ratings use 0-5; risks use "
            "low/medium/high/unknown; sample_status uses "
            "not_ordered/ordered/pass/fail."
        ),
    )
    parser.add_argument("input", help="JSON path or - for stdin")
    parser.add_argument("--max-shipping-days", type=float, default=14)
    parser.add_argument(
        "--launch-threshold",
        type=float,
        default=LAUNCH_THRESHOLD,
        help="Score required to clear VALIDATE_MORE (default: %(default)s)",
    )
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()
    try:
        result = evaluate(load_payload(args.input), args.max_shipping_days, args.launch_threshold)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(to_markdown(result) if args.markdown else json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
