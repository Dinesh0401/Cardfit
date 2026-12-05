import sys
import unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.product_compare import CompareInput, compare
from fastapi.testclient import TestClient
from cardfit.api_v2 import create_app

def payload(**changes):
    return dict(dict(amazon_monthly_inr=10000, other_online_monthly_inr=30000, offline_monthly_inr=10000,
        low_spend_percent=50, prime="yes", amazon_invite="yes", amazon_balance_use_percent=100,
        repayment="full", current_card_base_inr=0,current_card_low_inr=0,qualifying_spend_confirmed=True), **changes)

class ProductCompareTests(unittest.TestCase):
    def run_case(self, **changes):
        return compare(CompareInput(**payload(**changes)), date(2026,12,5))
    def test_exact_fees_caps_and_spending_sensitivity(self):
        a,b=self.run_case()["cards"][:2]
        self.assertEqual(a["scenarios"][0]["net_paise"],1080000)
        self.assertEqual(b["scenarios"][0]["net_paise"],2402118)
        self.assertEqual(b["scenarios"][1]["net_paise"],1142118)
        self.assertEqual(self.run_case(other_online_monthly_inr=0)["cards"][1]["scenarios"][0]["net_paise"],602118)
    def test_cap_and_baseline(self):
        a,b=self.run_case(amazon_monthly_inr=100000,other_online_monthly_inr=100000,offline_monthly_inr=300000,current_card_base_inr=50000)["cards"][:2]
        self.assertEqual(b["scenarios"][0]["gross_rewards_paise"],4800000)
        self.assertLess(b["scenarios"][0]["incremental_paise"],0)
    def test_repayment_and_qualification(self):
        for kwargs,status in [({"repayment":"unknown"},"REPAYMENT_UNCERTAIN"),({"repayment":"not_full"},"REPAYMENT_UNCERTAIN"),({"qualifying_spend_confirmed":False},"QUALIFYING_SPEND_UNKNOWN")]:
            r=self.run_case(**kwargs)
            self.assertEqual(r["status"],status)
            self.assertEqual(r["cards"],[])
    def test_expiry_and_unknown_invitation(self):
        self.assertEqual(compare(CompareInput(**payload()),date(2027,1,5))["status"],"TERMS_REVIEW_REQUIRED")
        r=self.run_case(amazon_invite="unknown",amazon_monthly_inr=10000,other_online_monthly_inr=0,offline_monthly_inr=0)
        self.assertNotEqual(r["highest_modeled_value_card_id"],"amazon-pay-icici")
        self.assertFalse(r["real_card_recommendations"])
    def test_api_strict_validation(self):
        client=TestClient(create_app())
        for changes in ({"amazon_monthly_inr":-1},{"amazon_monthly_inr":True},{"amazon_monthly_inr":"5000"},{"pan":"bad"},{"amazon_monthly_inr":1000000}):
            r=client.post("/api/v2/compare",json=payload(**changes))
            self.assertEqual(r.status_code,422)
            self.assertNotIn("pan",r.text)
        r=client.post("/api/v2/compare",json=payload())
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.headers["cache-control"],"no-store")
        self.assertFalse(r.json()["real_card_recommendations"])

    def test_expanded_catalog_arithmetic_and_profile(self):
        r=self.run_case(age=30,resident_india="yes",flipkart_monthly_inr=20000,myntra_monthly_inr=20000,food_delivery_monthly_inr=15000)
        self.assertEqual(len(r["cards"]),5)
        rows={c["card_id"]:c for c in r["cards"]}
        self.assertEqual(rows["axis-flipkart"]["scenarios"][0]["gross_rewards_paise"],3980000)
        self.assertEqual(rows["axis-ace"]["scenarios"][0]["gross_rewards_paise"],2220000)
        self.assertEqual(rows["axis-cashback"]["scenarios"][0]["gross_rewards_paise"],4890000)
        self.assertEqual(rows["axis-flipkart"]["eligibility_status"],"PUBLISHED_CRITERIA_MATCH")
        self.assertNotIn("axis-cashback",self.run_case(age=71,resident_india="yes")["shortlist"])
        self.assertTrue(all(x=="amazon-pay-icici" for x in self.run_case(max_first_year_fee_inr=0)["shortlist"]))
        self.assertEqual(self.run_case(resident_india="no")["shortlist"],[])
    def test_tier_boundary_and_card_specific_spend(self):
        r=self.run_case(amazon_monthly_inr=0,other_online_monthly_inr=70000,offline_monthly_inr=0,age=30,resident_india="yes")
        c=next(c for c in r["cards"] if c["card_id"]=="axis-cashback")
        self.assertEqual(c["scenarios"][0]["gross_rewards_paise"],4740000)
        r=self.run_case(amazon_monthly_inr=0,other_online_monthly_inr=0,offline_monthly_inr=0,flipkart_monthly_inr=30000,age=30,resident_india="yes")
        c=next(c for c in r["cards"] if c["card_id"]=="axis-flipkart")
        self.assertEqual(c["scenarios"][0]["gross_rewards_paise"],1600000)
