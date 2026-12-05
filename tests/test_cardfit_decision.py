import sys
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.catalog import RewardRule
from cardfit.decision import Profile, Month, CardCosts, Scenario, Eligibility, eligibility, utility, recommend
from test_cardfit_catalog import fixture_policy, TODAY


def scenario(name="base", interest=0, alternative=0, spend=1000000, ids=("A",)):
    return Scenario(name, (Month((("grocery", spend),)),)*12,
                    tuple(CardCosts(i, interest, 0, 0) for i in ids), alternative)


class TestDecision(unittest.TestCase):
    profile = Profile(5000000, 750, 30, "salaried", True)

    def test_policy_pass_fail_unknown_and_stale(self):
        p = fixture_policy()
        self.assertEqual(eligibility(self.profile, p, TODAY, True)[0], Eligibility.PASS)
        self.assertEqual(eligibility(replace(self.profile, income_paise=0), p, TODAY, True)[0], Eligibility.FAIL)
        self.assertEqual(eligibility(replace(self.profile, credit_score=None), p, TODAY, True)[0], Eligibility.UNKNOWN)
        self.assertEqual(eligibility(self.profile, p, date(2027, 1, 1), True)[0], Eligibility.UNKNOWN)
        self.assertEqual(eligibility(self.profile, p, TODAY)[0], Eligibility.UNKNOWN)

    def test_fail_precedes_unknown(self):
        self.assertEqual(eligibility(replace(self.profile, income_paise=0, credit_score=None), fixture_policy(), TODAY, True)[0], Eligibility.FAIL)

    def test_integer_rewards_caps_and_fees(self):
        p = fixture_policy(joining_fee_paise=20000, reward_rules=(RewardRule("grocery", 500, 30000),), shared_monthly_cap_paise=25000)
        u = utility(p, scenario(interest=50000, alternative=10000), True)
        self.assertEqual(u.rewards_paise, 300000)
        self.assertEqual(u.fees_paise, 30000)
        self.assertEqual(u.net_paise, 220000)
        self.assertEqual(u.incremental_paise, 210000)
        self.assertEqual(utility(p, scenario(), False).fees_paise, 10000)

    def test_worst_case_and_no_card(self):
        p = fixture_policy()
        result = recommend(self.profile, [p], [scenario(), scenario("stress", interest=300000)], TODAY, first_year=True, allow_fixture=True)
        self.assertEqual(result["status"], "ABSTAIN")
        self.assertEqual(result["evaluation"][0]["worst_incremental_paise"], -70000)
        result = recommend(self.profile, [p], [scenario()], TODAY, first_year=True, allow_fixture=True)
        self.assertEqual(result["recommended_card_ids"], ["A"])

    def test_missing_cost_and_unsafe_repayment(self):
        p = fixture_policy()
        for profile, sc in [(self.profile, scenario(ids=())), (replace(self.profile, repayment_safe=None), scenario()), (replace(self.profile, repayment_safe=False), scenario())]:
            self.assertEqual(recommend(profile, [p], [sc], TODAY, first_year=True, allow_fixture=True)["status"], "ABSTAIN")

    def test_rank_stable_and_policy_cannot_be_bypassed(self):
        a, b = fixture_policy(), fixture_policy(card_id="B")
        s = scenario(ids=("A", "B"))
        result = recommend(self.profile, [b, a], [s], TODAY, first_year=True, allow_fixture=True)
        self.assertEqual(result["recommended_card_ids"], ["A", "B"])
        self.assertEqual(result, recommend(self.profile, [a, b], [s], TODAY, first_year=True, allow_fixture=True))
        bad = replace(a, minimum_income_paise=99999999, annual_fee_paise=0)
        self.assertEqual(recommend(self.profile, [bad, b], [s], TODAY, first_year=True, allow_fixture=True)["recommended_card_ids"], ["B"])

    def test_incomplete_terms_and_alternative(self):
        for p, s in [(fixture_policy(utility_complete=False), scenario()), (fixture_policy(), scenario(alternative=300000))]:
            self.assertEqual(recommend(self.profile, [p], [s], TODAY, first_year=True, allow_fixture=True)["status"], "ABSTAIN")

    def test_spending_validation(self):
        with self.assertRaises(ValueError):
            Month((("grocery", 100), ("grocery", 200)))
        with self.assertRaises(ValueError):
            Month((("grocery", -1),))
        with self.assertRaises(ValueError):
            recommend(self.profile, [fixture_policy()], [], TODAY, first_year=True)
