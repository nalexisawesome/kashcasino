"""Tests for gate derivation and advance enforcement."""

from __future__ import annotations

import copy
import json
import unittest

from _harness import ASSETS, load

gate_check = load("gate_check")

TEMPLATE = json.loads((ASSETS / "control-ledger-template.json").read_text(encoding="utf-8"))


def complete_ledger():
    ledger = copy.deepcopy(TEMPLATE)
    ledger["cash_guardrails"].update(
        available_test_cash=1000,
        protected_reserve_floor=200,
        max_weekly_loss=250,
        daily_ad_cap=50,
        authorized_markets=["US"],
        jurisdiction="US-CA",
        accounts={
            "shopify": "active",
            "meta": "active",
            "payment": "active",
            "fulfillment": "active",
        },
    )
    ledger["products"] = [
        {
            "name": "Winner",
            "verdict": "LAUNCH_CANDIDATE",
            "score": 84,
            "evidence_url": "https://example.com/evidence",
            "observed_on": "2026-08-01",
        },
        {"name": "Backup", "verdict": "KILL", "score": 40},
    ]
    ledger["supplier"].update(
        selected="Supplier A",
        landed_cost_verified=True,
        shipping_verified=True,
        returns_terms="30-day replacement",
        sample_status="pass",
    )
    ledger["economics"].update(
        selling_price=60,
        contribution_margin_before_ads=28,
        break_even_cac=28,
        break_even_roas=2.1,
        approved_max_downside=400,
    )
    ledger["store"]["required_pages"] = {k: True for k in ledger["store"]["required_pages"]}
    ledger["store"]["settings"] = {k: True for k in ledger["store"]["settings"]}
    ledger["creatives"] = [
        {
            "creative_id": f"C{i}",
            "hypothesis": "Outcome-led hook wins",
            "controlled_variable": "hook",
            "compliance_reviewed": True,
        }
        for i in range(1, 4)
    ]
    ledger["launch_qa"] = {
        "checkout_path_verified": True,
        "test_order_passed": True,
        "tracking_events_verified": True,
    }
    ledger["campaign"] = {"spend": 300, "purchases": 15, "decision_threshold_reached": True}
    ledger["outcome"] = {"verdict": "SCALE"}
    return ledger


class EmptyLedger(unittest.TestCase):
    def test_blank_template_sits_at_gate_zero(self):
        report = gate_check.evaluate(copy.deepcopy(TEMPLATE))
        self.assertEqual(report["current_gate"], 0)
        self.assertFalse(report["all_gates_complete"])
        self.assertTrue(report["blockers"])

    def test_blank_template_cannot_advance(self):
        report = gate_check.evaluate(copy.deepcopy(TEMPLATE))
        advance = gate_check.check_advance(report, 7)
        self.assertFalse(advance["advance_permitted"])
        self.assertTrue(advance["unmet_prerequisites"])


class CompleteLedger(unittest.TestCase):
    def test_all_gates_complete(self):
        report = gate_check.evaluate(complete_ledger())
        incomplete = [g for g in report["gates"] if not g["complete"]]
        self.assertEqual(incomplete, [], f"unexpected blockers: {incomplete}")
        self.assertTrue(report["all_gates_complete"])

    def test_advance_permitted_at_every_gate(self):
        report = gate_check.evaluate(complete_ledger())
        for target in range(9):
            self.assertTrue(gate_check.check_advance(report, target)["advance_permitted"])


class GateBlockers(unittest.TestCase):
    def blockers_for(self, ledger, gate):
        report = gate_check.evaluate(ledger)
        return report["gates"][gate]["blockers"]

    def test_unknown_account_blocks_gate_zero(self):
        ledger = complete_ledger()
        ledger["cash_guardrails"]["accounts"]["meta"] = "unknown"
        self.assertTrue(any("meta" in b for b in self.blockers_for(ledger, 0)))

    def test_passing_product_without_evidence_blocks_gate_one(self):
        ledger = complete_ledger()
        del ledger["products"][0]["evidence_url"]
        self.assertTrue(any("evidence_url" in b for b in self.blockers_for(ledger, 1)))

    def test_unpassed_sample_blocks_gate_two(self):
        ledger = complete_ledger()
        ledger["supplier"]["sample_status"] = "ordered"
        self.assertTrue(any("sample" in b for b in self.blockers_for(ledger, 2)))

    def test_downside_above_test_cash_blocks_gate_three(self):
        ledger = complete_ledger()
        ledger["economics"]["approved_max_downside"] = 1500
        self.assertTrue(
            any("exceeds available_test_cash" in b for b in self.blockers_for(ledger, 3))
        )

    def test_downside_breaching_reserve_blocks_gate_three(self):
        ledger = complete_ledger()
        ledger["economics"]["approved_max_downside"] = 900
        self.assertTrue(
            any("protected reserve floor" in b for b in self.blockers_for(ledger, 3))
        )

    def test_placeholder_blocks_gate_four(self):
        ledger = complete_ledger()
        ledger["store"]["placeholders_or_unsupported_claims"] = ["fake review count"]
        self.assertTrue(any("placeholder" in b for b in self.blockers_for(ledger, 4)))

    def test_too_few_creatives_blocks_gate_five(self):
        ledger = complete_ledger()
        ledger["creatives"] = ledger["creatives"][:2]
        self.assertTrue(any("at least 3" in b for b in self.blockers_for(ledger, 5)))

    def test_uncompliant_creative_blocks_gate_five(self):
        ledger = complete_ledger()
        ledger["creatives"][0]["compliance_reviewed"] = False
        self.assertTrue(any("compliance" in b for b in self.blockers_for(ledger, 5)))

    def test_missing_test_order_blocks_gate_six(self):
        ledger = complete_ledger()
        ledger["launch_qa"]["test_order_passed"] = False
        self.assertTrue(any("test order" in b for b in self.blockers_for(ledger, 6)))

    def test_unreached_threshold_blocks_gate_seven(self):
        ledger = complete_ledger()
        ledger["campaign"]["decision_threshold_reached"] = False
        self.assertTrue(any("threshold" in b for b in self.blockers_for(ledger, 7)))

    def test_missing_outcome_blocks_gate_eight(self):
        ledger = complete_ledger()
        ledger["outcome"]["verdict"] = None
        self.assertTrue(self.blockers_for(ledger, 8))


class OrderingEnforcement(unittest.TestCase):
    def test_later_gate_completion_does_not_skip_an_earlier_one(self):
        ledger = complete_ledger()
        ledger["supplier"]["sample_status"] = "not_ordered"
        report = gate_check.evaluate(ledger)
        self.assertEqual(report["current_gate"], 2)
        self.assertFalse(gate_check.check_advance(report, 7)["advance_permitted"])

    def test_malformed_ledger_does_not_crash(self):
        report = gate_check.evaluate({})
        self.assertEqual(report["current_gate"], 0)


if __name__ == "__main__":
    unittest.main()
