import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.customer_journeys import report


class TestCustomerJourneys(unittest.TestCase):
    def setUp(self):
        self.report = report()
        self.views = {r["journey"]: r["view"] for r in self.report["journeys"]}

    def test_no_human_claim(self):
        self.assertEqual(self.report["actual_human_participants"], 0)
        self.assertEqual(len(self.views), 5)
        for view in self.views.values():
            self.assertTrue(view["fixture_mode"])
            self.assertIn("Fictional demonstration", view["notice"])

    def test_unknown_credit_score_not_rejection(self):
        view = self.views["first_card"]
        self.assertEqual(view["status"], "ABSTAIN")
        self.assertIsNone(view["fictional_inputs"]["credit_score"])
        for c in view["cards"]:
            self.assertEqual(c["eligibility"], "UNKNOWN")
            self.assertIn("not a rejection", " ".join(c["details"]))
            self.assertIsNone(c["rank"])

    def test_reward_cap_and_tax_breakdown(self):
        view = self.views["cashback_caps"]
        self.assertEqual(view["fictional_inputs"]["spending_scenarios"][0]["annual_qualifying_spend_paise"], 48000000)
        a, b = view["cards"]
        self.assertEqual(a["card_id"], "DEMO-2PCT")
        self.assertEqual(a["breakdowns"][0]["net_paise"], 960000)
        self.assertEqual(b["breakdowns"][0]["rewards_paise"], 720000)
        self.assertEqual(b["breakdowns"][0]["tax_paise"], 18000)
        self.assertEqual(b["breakdowns"][0]["net_paise"], 602000)

    def test_repayment_and_existing_card(self):
        for card in self.views["repayment_risk"]["cards"]:
            self.assertEqual(card["heading"], "Repayment needs review")
        view = self.views["existing_card"]
        self.assertEqual(view["status"], "ABSTAIN")
        self.assertEqual(view["alternatives"][0]["net_paise"], 800000)
        self.assertLess(view["cards"][0]["worst_incremental_paise"], 0)

    def test_variable_spend_and_incomplete_costs(self):
        a, b = self.views["variable_spend"]["cards"]
        self.assertEqual(a["worst_incremental_paise"], 72000)
        self.assertEqual(a["best_incremental_paise"], 240000)
        self.assertEqual(b["not_calculated_scenarios"], ["low"])
        self.assertIsNone(b["worst_incremental_paise"])
        self.assertIsNone(b["rank"])
