#!/usr/bin/env python3
"""Compute campaign economics and return the next bounded action."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

# Purchases required before a scale decision is considered at all.
MIN_PURCHASES_TO_SCALE = 10
# Multiple of break-even CAC that may be spent on zero purchases before killing.
KILL_SPEND_MULTIPLE = 2.0
# Days a campaign must run before scaling, covering the ad-platform learning phase.
MIN_DAYS_BEFORE_SCALE = 4.0
# Fraction of break-even CAC the pessimistic CAC bound must stay under.
CAC_SAFETY_MARGIN = 1.0
Z_95 = 1.959964


def load_payload(path: str) -> dict[str, Any]:
    if path == "-":
        return json.load(sys.stdin)
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def number(payload: dict[str, Any], key: str, default: float = 0) -> float:
    value = payload.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{key} must be a number")
    value = float(value)
    if value < 0:
        raise ValueError(f"{key} cannot be negative")
    return value


def optional_number(payload: dict[str, Any], key: str) -> float | None:
    if payload.get(key) is None:
        return None
    return number(payload, key)


def ratio(numerator: float, denominator: float) -> float | None:
    return numerator / denominator if denominator else None


def rounded(value: float | None, scale: float = 1) -> float | None:
    return round(value * scale, 2) if value is not None else None


def poisson_ci(count: float, z: float = Z_95) -> tuple[float, float]:
    """Byar's approximation to the exact Poisson confidence interval.

    Purchases are a small count, so the point estimate of CAC carries an
    interval wide enough to change the decision. Stdlib only, valid at n=0.
    """
    lower = 0.0
    if count > 0:
        lower = count * (1 - 1 / (9 * count) - z / (3 * math.sqrt(count))) ** 3
        lower = max(lower, 0.0)
    upper = (count + 1) * (1 - 1 / (9 * (count + 1)) + z / (3 * math.sqrt(count + 1))) ** 3
    return lower, upper


def evaluate(
    payload: dict[str, Any],
    min_purchases: int = MIN_PURCHASES_TO_SCALE,
    kill_multiple: float = KILL_SPEND_MULTIPLE,
    min_days: float = MIN_DAYS_BEFORE_SCALE,
    cac_safety_margin: float = CAC_SAFETY_MARGIN,
) -> dict[str, Any]:
    currency = str(payload.get("currency", "USD")).upper()
    revenue_source = str(payload.get("revenue_source", "unknown")).lower()
    if revenue_source not in {"store", "platform", "blended", "unknown"}:
        raise ValueError("revenue_source must be store, platform, blended, or unknown")

    impressions = number(payload, "impressions")
    clicks = number(payload, "link_clicks")
    lpv = number(payload, "landing_page_views")
    atc = number(payload, "add_to_carts")
    checkouts = number(payload, "checkouts")
    purchases = number(payload, "purchases")
    revenue = number(payload, "revenue")
    spend = number(payload, "ad_spend")
    cogs = number(payload, "cogs")
    shipping = number(payload, "shipping")
    fees = number(payload, "payment_fees")
    refunds = number(payload, "refunds")
    other = number(payload, "other_variable_costs")
    estimated_be_cac = optional_number(payload, "estimated_break_even_cac")
    max_test_loss = optional_number(payload, "max_test_loss")
    days_running = optional_number(payload, "days_running")

    contribution_before_ads = revenue - cogs - shipping - fees - refunds - other
    net_contribution = contribution_before_ads - spend
    actual_be_cac = ratio(contribution_before_ads, purchases)
    decision_be_cac = actual_be_cac if actual_be_cac and actual_be_cac > 0 else estimated_be_cac

    # A campaign with no purchases has no measured break-even CAC, so without a
    # planned one or a loss cap there is no threshold that can ever stop spend.
    if purchases == 0 and not decision_be_cac and max_test_loss is None:
        raise ValueError(
            "purchases is 0, so no break-even CAC can be measured: supply "
            "estimated_break_even_cac (from Gate 3) or max_test_loss (from Gate 0), "
            "otherwise no kill threshold exists"
        )

    cac = ratio(spend, purchases)
    roas = ratio(revenue, spend)
    break_even_roas = ratio(revenue, contribution_before_ads) if contribution_before_ads > 0 else None

    purchases_low, purchases_high = poisson_ci(purchases)
    cac_low = ratio(spend, purchases_high)
    cac_high = ratio(spend, purchases_low)

    funnel = {
        "ctr_pct": rounded(ratio(clicks, impressions), 100),
        "cpc": rounded(ratio(spend, clicks)),
        "landing_page_arrival_pct": rounded(ratio(lpv, clicks), 100),
        "add_to_cart_pct": rounded(ratio(atc, lpv), 100),
        "checkout_from_cart_pct": rounded(ratio(checkouts, atc), 100),
        "purchase_from_checkout_pct": rounded(ratio(purchases, checkouts), 100),
        "store_conversion_pct": rounded(ratio(purchases, lpv), 100),
    }

    diagnoses: list[str] = []
    if impressions >= 1000 and funnel["ctr_pct"] is not None and funnel["ctr_pct"] < 1:
        diagnoses.append("Creative/hook is the first bottleneck (CTR below the 1% diagnostic heuristic)")
    if clicks >= 20 and funnel["landing_page_arrival_pct"] is not None and funnel["landing_page_arrival_pct"] < 70:
        diagnoses.append("Landing-page load, link, or speed is the first bottleneck")
    if lpv >= 30 and funnel["add_to_cart_pct"] is not None and funnel["add_to_cart_pct"] < 5:
        diagnoses.append("Product page, offer, trust, or product-market fit is the first bottleneck")
    if atc >= 10 and funnel["checkout_from_cart_pct"] is not None and funnel["checkout_from_cart_pct"] < 40:
        diagnoses.append("Shipping, trust, price, or cart-to-checkout friction is the first bottleneck")
    if checkouts >= 5 and funnel["purchase_from_checkout_pct"] is not None and funnel["purchase_from_checkout_pct"] < 40:
        diagnoses.append("Payment or final checkout friction is the first bottleneck")
    if purchases > 0 and contribution_before_ads <= 0:
        diagnoses.append("The offer has no positive contribution margin before ads")
    if purchases > 0 and net_contribution < 0:
        diagnoses.append("Acquisition cost exceeds current contribution margin")

    warnings: list[str] = []
    if revenue_source == "platform":
        warnings.append(
            "Revenue is ad-platform reported and is normally inflated by attribution; "
            "reconcile against store totals before scaling"
        )
    if revenue_source == "unknown":
        warnings.append("Revenue source is unrecorded, so attribution cannot be reconciled")
    if days_running is None:
        warnings.append("days_running is unrecorded, so learning-phase instability cannot be ruled out")
    if max_test_loss is not None and spend >= 0.8 * max_test_loss:
        warnings.append(
            f"Spend has reached {spend / max_test_loss:.0%} of the approved maximum test loss"
        )

    cap_reached = max_test_loss is not None and spend >= max_test_loss
    in_learning_phase = days_running is not None and days_running < min_days
    scale_ready = (
        purchases >= min_purchases
        and cac_high is not None
        and decision_be_cac is not None
        and decision_be_cac > 0
        and cac_high <= decision_be_cac * cac_safety_margin
        and net_contribution > 0
    )

    if cap_reached:
        verdict = "KILL_CAP_REACHED"
        next_action = "Stop spend now: the approved maximum test loss is exhausted"
    elif scale_ready and in_learning_phase:
        verdict = "HOLD_LEARNING_PHASE"
        next_action = (
            f"Economics qualify but the campaign has run {days_running:g} of the "
            f"{min_days:g} days required; hold variables constant before scaling"
        )
    elif scale_ready:
        verdict = "SCALE_CONTROLLED"
        next_action = "Increase the winning budget only within the standing cap; preserve the control"
    elif purchases > 0 and net_contribution > 0:
        verdict = "HOLD_FOR_DATA"
        next_action = "Continue unchanged until the precommitted decision threshold is reached"
    elif purchases == 0 and decision_be_cac and spend >= kill_multiple * decision_be_cac:
        verdict = "KILL_OR_ONE_RECOVERY_TEST"
        next_action = "Stop spend unless the funnel identifies one credible single-variable recovery test"
    elif purchases > 0 and net_contribution <= 0:
        verdict = "ITERATE"
        next_action = "Fix the first diagnosed bottleneck without raising the budget"
    else:
        verdict = "INSUFFICIENT_DATA"
        next_action = "Hold variables constant and gather only the data allowed by the loss cap"

    return {
        "verdict": verdict,
        "next_action": next_action,
        "currency": currency,
        "revenue_source": revenue_source,
        "metrics": {
            "revenue": round(revenue, 2),
            "ad_spend": round(spend, 2),
            "purchases": purchases,
            "aov": rounded(ratio(revenue, purchases)),
            "cac": rounded(cac),
            "cac_ci95_low": rounded(cac_low),
            "cac_ci95_high": rounded(cac_high),
            "roas": rounded(roas),
            "contribution_before_ads": round(contribution_before_ads, 2),
            "net_contribution": round(net_contribution, 2),
            "break_even_cac": rounded(decision_be_cac),
            "break_even_roas": rounded(break_even_roas),
            "days_running": days_running,
        },
        "funnel": funnel,
        "diagnoses": diagnoses or ["No funnel stage has crossed a diagnostic threshold"],
        "warnings": warnings,
        "note": (
            "Diagnostic percentages are configurable heuristics, not universal industry "
            "guarantees. The CAC interval is a 95% Poisson bound on purchase count: a wide "
            "interval means the point estimate is not yet a decision."
        ),
    }


def to_markdown(result: dict[str, Any]) -> str:
    metrics = result["metrics"]
    cur = result["currency"]
    funnel = result["funnel"]
    diagnoses = "\n".join(f"- {item}" for item in result["diagnoses"])
    warnings = "\n".join(f"- {item}" for item in result["warnings"]) or "- None"
    return "\n".join(
        [
            f"## {result['verdict']}",
            f"- Next action: {result['next_action']}",
            f"- Revenue / spend: {metrics['revenue']:.2f} / {metrics['ad_spend']:.2f} {cur}"
            f" (revenue source: {result['revenue_source']})",
            f"- Purchases: {metrics['purchases']:g}",
            f"- CAC / break-even CAC: {metrics['cac']} / {metrics['break_even_cac']} {cur}",
            f"- CAC 95% interval: {metrics['cac_ci95_low']} to {metrics['cac_ci95_high']} {cur}",
            f"- ROAS / break-even ROAS: {metrics['roas']} / {metrics['break_even_roas']}",
            f"- Net contribution: {metrics['net_contribution']:.2f} {cur}",
            f"- Funnel: {json.dumps(funnel, sort_keys=True)}",
            "### Diagnosis",
            diagnoses,
            "### Warnings",
            warnings,
            f"_{result['note']}_",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate aggregate campaign and funnel metrics from JSON.",
        epilog=(
            "Accepted keys: impressions, link_clicks, landing_page_views, add_to_carts, "
            "checkouts, purchases, revenue, ad_spend, cogs, shipping, payment_fees, "
            "refunds, other_variable_costs, estimated_break_even_cac, max_test_loss, "
            "days_running, currency, revenue_source. Numeric keys default to zero, but "
            "a payload with zero purchases must supply estimated_break_even_cac or "
            "max_test_loss so a kill threshold exists."
        ),
    )
    parser.add_argument("input", help="JSON path or - for stdin")
    parser.add_argument(
        "--min-purchases",
        type=int,
        default=MIN_PURCHASES_TO_SCALE,
        help="Purchases required before scaling (default: %(default)s)",
    )
    parser.add_argument(
        "--kill-multiple",
        type=float,
        default=KILL_SPEND_MULTIPLE,
        help="Multiples of break-even CAC spent on zero purchases before killing (default: %(default)s)",
    )
    parser.add_argument(
        "--min-days",
        type=float,
        default=MIN_DAYS_BEFORE_SCALE,
        help="Days a campaign must run before scaling (default: %(default)s)",
    )
    parser.add_argument(
        "--cac-safety-margin",
        type=float,
        default=CAC_SAFETY_MARGIN,
        help="Fraction of break-even CAC the pessimistic CAC bound must clear (default: %(default)s)",
    )
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()
    try:
        result = evaluate(
            load_payload(args.input),
            args.min_purchases,
            args.kill_multiple,
            args.min_days,
            args.cac_safety_margin,
        )
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(to_markdown(result) if args.markdown else json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
