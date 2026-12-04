import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.challenger import bounded_order
from cardfit.decision import recommend
from test_cardfit_catalog import fixture_policy, TODAY
from test_cardfit_decision import scenario
from cardfit.decision import Profile


class TestChallengerBoundary(unittest.TestCase):
    profile = Profile(5000000, 750, 30, "salaried", True)

    def setUp(self):
        self.a = fixture_policy()
        self.b = fixture_policy(card_id="B", annual_fee_paise=15000)
        self.c = fixture_policy(card_id="C", annual_fee_paise=90000)
        self.d = fixture_policy(card_id="D", minimum_income_paise=99999999)
        self.result = recommend(self.profile, [self.d, self.c, self.b, self.a],
                                [scenario(ids=("A", "B", "C", "D"))], TODAY,
                                first_year=True, allow_fixture=True)

    def test_bounded_preference_order(self):
        self.assertEqual(bounded_order(self.result, {"A": .1, "B": .9, "C": 1, "D": 1}, 5000), ("B", "A", "C"))
        self.assertEqual(bounded_order(self.result, {"A": .1, "B": .9}, 0), ("A", "B", "C"))

    def test_abstain_is_immutable(self):
        result = recommend(self.profile, [self.a], [scenario(interest=99999999)], TODAY,
                           first_year=True, allow_fixture=True)
        self.assertEqual(bounded_order(result, {"A": 1}, 100000000), ())

    def test_invalid_prediction_falls_back(self):
        for scores in ({"A": .1}, {"A": .1, "B": float("nan")}, {"A": .1, "B": 2}):
            self.assertEqual(bounded_order(self.result, scores, 5000), ("A", "B", "C"))

    def test_tampered_candidates_rejected(self):
        self.result["recommended_card_ids"].insert(0, "D")
        with self.assertRaises(ValueError):
            bounded_order(self.result, {"D": 1}, 5000)

    def test_fixture_flag_must_be_boolean(self):
        with self.assertRaises(ValueError):
            self.a.evidence.usable(TODAY, "false")
        with self.assertRaises(ValueError):
            recommend(self.profile, [self.a], [scenario()], TODAY,
                      first_year=True, allow_fixture="false")

    def test_negative_tolerance_rejected(self):
        with self.assertRaises(ValueError):
            bounded_order(self.result, {}, -1)
