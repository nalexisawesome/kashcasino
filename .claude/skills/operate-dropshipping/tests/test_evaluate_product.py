"""Boundary and regression tests for the product scorer."""

from __future__ import annotations

import unittest

from _harness import load

product = load("evaluate_product")


def base(**overrides):
    payload = {
        "name": "Test product",
        "active_ad_days": 30,
        "cross_channel_demand": 4,
        "unique_mechanism": 4,
        "pain_severity": 4,
        "wow_factor": 4,
        "supplier_quality": 4,
        "sale_price": 60,
        "landed_cost": 10,
        "shipping_days": 7,
        "claim_risk": "low",
        "platform_risk": "low",
        "sample_status": "pass",
        "competitor_count": 5,
    }
    payload.update(overrides)
    return payload


class HardScreenBoundaries(unittest.TestCase):
    def test_markup_exactly_three_times_passes(self):
        result = product.evaluate(base(sale_price=30, landed_cost=10), 14)
        self.assertNotIn("Sale price is below three times landed cost", result["hard_failures"])

    def test_markup_just_below_three_times_fails(self):
        result = product.evaluate(base(sale_price=29.99, landed_cost=10), 14)
        self.assertIn("Sale price is below three times landed cost", result["hard_failures"])
        self.assertEqual(result["verdict"], "KILL")

    def test_ad_days_exactly_fourteen_passes(self):
        result = product.evaluate(base(active_ad_days=14), 14)
        self.assertNotIn(
            "Competitor demand evidence is younger than 14 days", result["hard_failures"]
        )

    def test_ad_days_just_below_fourteen_fails(self):
        result = product.evaluate(base(active_ad_days=13.9), 14)
        self.assertEqual(result["verdict"], "KILL")

    def test_shipping_at_ceiling_passes_and_above_fails(self):
        self.assertNotEqual(product.evaluate(base(shipping_days=14), 14)["verdict"], "KILL")
        self.assertEqual(product.evaluate(base(shipping_days=14.1), 14)["verdict"], "KILL")

    def test_rating_exactly_three_is_not_a_hard_failure(self):
        result = product.evaluate(base(pain_severity=3), 14)
        self.assertNotIn("Pain severity is below 3/5", result["hard_failures"])

    def test_failed_sample_kills(self):
        self.assertEqual(product.evaluate(base(sample_status="fail"), 14)["verdict"], "KILL")


class EconomicsTerm(unittest.TestCase):
    """Regression: the economics term used to saturate at the 3x hard-fail floor,
    so every surviving product scored identically on 15 of 100 points."""

    def test_higher_markup_scores_higher_than_bare_minimum(self):
        low = product.evaluate(base(sale_price=30, landed_cost=10), 14)
        high = product.evaluate(base(sale_price=60, landed_cost=10), 14)
        self.assertGreater(high["score"], low["score"])
        self.assertGreater(
            high["score_breakdown"]["economics"], low["score_breakdown"]["economics"]
        )

    def test_economics_caps_at_full_credit(self):
        six = product.evaluate(base(sale_price=60, landed_cost=10), 14)
        ten = product.evaluate(base(sale_price=100, landed_cost=10), 14)
        self.assertEqual(six["score_breakdown"]["economics"], 15)
        self.assertEqual(ten["score_breakdown"]["economics"], 15)


class Saturation(unittest.TestCase):
    """Regression: ad longevity used to be monotonically good, so a product run
    for 400 days by 40 sellers scored the same as a fresh one."""

    def test_crowded_long_running_market_is_killed(self):
        result = product.evaluate(base(active_ad_days=400, competitor_count=40), 14)
        self.assertEqual(result["verdict"], "KILL")
        self.assertTrue(any("saturated" in f for f in result["hard_failures"]))

    def test_long_running_with_few_sellers_is_not_penalised(self):
        result = product.evaluate(base(active_ad_days=400, competitor_count=3), 14)
        self.assertEqual(result["saturation_index"], 0.0)
        self.assertNotEqual(result["verdict"], "KILL")

    def test_crowded_market_scores_below_uncrowded(self):
        crowded = product.evaluate(base(active_ad_days=60, competitor_count=40), 14)
        clear = product.evaluate(base(active_ad_days=60, competitor_count=4), 14)
        self.assertLess(crowded["score"], clear["score"])

    def test_missing_competitor_count_is_flagged_not_penalised(self):
        payload = base()
        del payload["competitor_count"]
        result = product.evaluate(payload, 14)
        self.assertEqual(result["saturation_index"], 0.0)
        self.assertTrue(any("Competitor count" in m for m in result["missing_proof"]))
        self.assertNotEqual(result["verdict"], "LAUNCH_CANDIDATE")

    def test_saturation_index_is_bounded(self):
        for days in (0, 14, 120, 400, 5000):
            for competitors in (0, 8, 40, 500):
                value = product.saturation_index(days, competitors)
                self.assertGreaterEqual(value, 0.0)
                self.assertLessEqual(value, 1.0)


class ScoreShape(unittest.TestCase):
    def test_perfect_product_scores_one_hundred(self):
        result = product.evaluate(
            base(
                active_ad_days=45,
                cross_channel_demand=5,
                unique_mechanism=5,
                pain_severity=5,
                wow_factor=5,
                supplier_quality=5,
                sale_price=60,
                landed_cost=10,
                shipping_days=5,
                competitor_count=0,
            ),
            14,
        )
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["verdict"], "LAUNCH_CANDIDATE")

    def test_score_never_exceeds_bounds(self):
        result = product.evaluate(base(active_ad_days=10000, sale_price=10000), 14)
        self.assertLessEqual(result["score"], 100.0)
        self.assertGreaterEqual(result["score"], 0.0)

    def test_unverified_risk_downgrades_to_sample_required(self):
        result = product.evaluate(base(claim_risk="unknown"), 14)
        self.assertEqual(result["verdict"], "SAMPLE_REQUIRED")

    def test_launch_threshold_is_configurable(self):
        payload = base(sale_price=30, landed_cost=10)
        self.assertEqual(product.evaluate(payload, 14, 75)["verdict"], "VALIDATE_MORE")
        self.assertNotEqual(product.evaluate(payload, 14, 50)["verdict"], "VALIDATE_MORE")


class InputValidation(unittest.TestCase):
    def test_rating_above_five_rejected(self):
        with self.assertRaises(ValueError):
            product.evaluate(base(wow_factor=6), 14)

    def test_zero_price_rejected(self):
        with self.assertRaises(ValueError):
            product.evaluate(base(sale_price=0), 14)

    def test_negative_ad_days_rejected(self):
        with self.assertRaises(ValueError):
            product.evaluate(base(active_ad_days=-1), 14)

    def test_negative_competitor_count_rejected(self):
        with self.assertRaises(ValueError):
            product.evaluate(base(competitor_count=-1), 14)

    def test_boolean_is_not_a_number(self):
        with self.assertRaises(ValueError):
            product.evaluate(base(sale_price=True), 14)

    def test_unknown_risk_label_rejected(self):
        with self.assertRaises(ValueError):
            product.evaluate(base(claim_risk="quite bad"), 14)

    def test_currency_defaults_and_echoes(self):
        self.assertEqual(product.evaluate(base(), 14)["currency"], "USD")
        self.assertEqual(product.evaluate(base(currency="gbp"), 14)["currency"], "GBP")


if __name__ == "__main__":
    unittest.main()
