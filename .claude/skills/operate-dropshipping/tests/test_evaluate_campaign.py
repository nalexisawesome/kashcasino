"""Boundary and regression tests for the campaign evaluator."""

from __future__ import annotations

import unittest

from _harness import load

campaign = load("evaluate_campaign")


def base(**overrides):
    payload = {
        "impressions": 20000,
        "link_clicks": 300,
        "landing_page_views": 270,
        "add_to_carts": 20,
        "checkouts": 12,
        "purchases": 15,
        "revenue": 900,
        "ad_spend": 300,
        "cogs": 150,
        "shipping": 75,
        "payment_fees": 30,
        "estimated_break_even_cac": 30,
        "days_running": 7,
        "revenue_source": "store",
    }
    payload.update(overrides)
    return payload


class ZeroPurchaseKillThreshold(unittest.TestCase):
    """Regression: with no purchases and no planned break-even CAC, the kill
    branch was unreachable and spend could continue indefinitely."""

    def test_no_threshold_at_all_is_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            campaign.evaluate({"purchases": 0, "ad_spend": 500})
        self.assertIn("kill threshold", str(ctx.exception))

    def test_estimated_break_even_cac_enables_the_kill(self):
        result = campaign.evaluate(
            {"purchases": 0, "ad_spend": 500, "estimated_break_even_cac": 30}
        )
        self.assertEqual(result["verdict"], "KILL_OR_ONE_RECOVERY_TEST")

    def test_max_test_loss_alone_enables_the_kill(self):
        result = campaign.evaluate({"purchases": 0, "ad_spend": 500, "max_test_loss": 400})
        self.assertEqual(result["verdict"], "KILL_CAP_REACHED")

    def test_spend_below_kill_multiple_still_gathers_data(self):
        result = campaign.evaluate(
            {"purchases": 0, "ad_spend": 30, "estimated_break_even_cac": 30}
        )
        self.assertEqual(result["verdict"], "INSUFFICIENT_DATA")

    def test_kill_multiple_is_configurable(self):
        payload = {"purchases": 0, "ad_spend": 50, "estimated_break_even_cac": 30}
        self.assertEqual(campaign.evaluate(payload, kill_multiple=1.0)["verdict"],
                         "KILL_OR_ONE_RECOVERY_TEST")
        self.assertEqual(campaign.evaluate(payload, kill_multiple=3.0)["verdict"],
                         "INSUFFICIENT_DATA")


class ScaleRequiresEvidence(unittest.TestCase):
    """Regression: SCALE_CONTROLLED used to fire at three purchases, where the
    CAC interval is far too wide to support a budget increase."""

    def test_three_purchases_does_not_scale(self):
        result = campaign.evaluate(
            base(purchases=3, revenue=180, ad_spend=60, cogs=30, shipping=15, payment_fees=6)
        )
        self.assertEqual(result["verdict"], "HOLD_FOR_DATA")

    def test_sufficient_purchases_with_tight_interval_scales(self):
        result = campaign.evaluate(base())
        self.assertEqual(result["verdict"], "SCALE_CONTROLLED")

    def test_scale_blocked_when_pessimistic_cac_exceeds_break_even(self):
        result = campaign.evaluate(base(estimated_break_even_cac=21, revenue=420, cogs=0,
                                        shipping=0, payment_fees=0))
        self.assertNotEqual(result["verdict"], "SCALE_CONTROLLED")

    def test_min_purchases_is_configurable(self):
        payload = base(purchases=12, revenue=720, cogs=120, shipping=60, payment_fees=24)
        self.assertEqual(campaign.evaluate(payload, min_purchases=20)["verdict"], "HOLD_FOR_DATA")


class LearningPhase(unittest.TestCase):
    def test_qualifying_economics_hold_during_learning_phase(self):
        result = campaign.evaluate(base(days_running=2))
        self.assertEqual(result["verdict"], "HOLD_LEARNING_PHASE")

    def test_after_learning_phase_scaling_resumes(self):
        self.assertEqual(campaign.evaluate(base(days_running=4))["verdict"], "SCALE_CONTROLLED")

    def test_missing_days_running_warns(self):
        payload = base()
        del payload["days_running"]
        result = campaign.evaluate(payload)
        self.assertTrue(any("days_running" in w for w in result["warnings"]))


class LossCapBackstop(unittest.TestCase):
    def test_cap_overrides_a_scale_decision(self):
        result = campaign.evaluate(base(max_test_loss=250))
        self.assertEqual(result["verdict"], "KILL_CAP_REACHED")

    def test_cap_not_reached_leaves_verdict_intact(self):
        self.assertEqual(campaign.evaluate(base(max_test_loss=1000))["verdict"], "SCALE_CONTROLLED")

    def test_approaching_cap_warns(self):
        result = campaign.evaluate(base(max_test_loss=360))
        self.assertTrue(any("maximum test loss" in w for w in result["warnings"]))


class ConfidenceInterval(unittest.TestCase):
    def test_interval_brackets_the_point_estimate(self):
        metrics = campaign.evaluate(base())["metrics"]
        self.assertLess(metrics["cac_ci95_low"], metrics["cac"])
        self.assertGreater(metrics["cac_ci95_high"], metrics["cac"])

    def test_interval_narrows_as_purchases_grow(self):
        def width(n):
            m = campaign.evaluate(
                base(purchases=n, revenue=60 * n, ad_spend=20 * n, cogs=10 * n,
                     shipping=5 * n, payment_fees=2 * n)
            )["metrics"]
            return m["cac_ci95_high"] - m["cac_ci95_low"]

        self.assertGreater(width(5), width(50))

    def test_poisson_interval_at_zero_matches_known_bound(self):
        low, high = campaign.poisson_ci(0)
        self.assertEqual(low, 0.0)
        self.assertAlmostEqual(high, 3.69, delta=0.1)

    def test_poisson_bounds_are_ordered(self):
        for n in (0, 1, 3, 10, 100, 1000):
            low, high = campaign.poisson_ci(n)
            self.assertLessEqual(low, high)
            self.assertGreaterEqual(low, 0.0)


class Diagnosis(unittest.TestCase):
    def test_negative_contribution_iterates(self):
        result = campaign.evaluate(base(revenue=200, cogs=150, shipping=75, payment_fees=30))
        self.assertEqual(result["verdict"], "ITERATE")
        self.assertTrue(any("contribution" in d for d in result["diagnoses"]))

    def test_low_ctr_is_diagnosed(self):
        result = campaign.evaluate(base(impressions=100000, link_clicks=300))
        self.assertTrue(any("Creative/hook" in d for d in result["diagnoses"]))

    def test_platform_revenue_source_warns_about_attribution(self):
        result = campaign.evaluate(base(revenue_source="platform"))
        self.assertTrue(any("attribution" in w for w in result["warnings"]))

    def test_all_zero_payload_does_not_divide_by_zero(self):
        result = campaign.evaluate({"max_test_loss": 100})
        self.assertEqual(result["verdict"], "INSUFFICIENT_DATA")


class InputValidation(unittest.TestCase):
    def test_negative_spend_rejected(self):
        with self.assertRaises(ValueError):
            campaign.evaluate(base(ad_spend=-1))

    def test_boolean_is_not_a_number(self):
        with self.assertRaises(ValueError):
            campaign.evaluate(base(purchases=True))

    def test_bad_revenue_source_rejected(self):
        with self.assertRaises(ValueError):
            campaign.evaluate(base(revenue_source="vibes"))

    def test_currency_echoes(self):
        self.assertEqual(campaign.evaluate(base(currency="eur"))["currency"], "EUR")


if __name__ == "__main__":
    unittest.main()
