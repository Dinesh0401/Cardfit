"""Seeded invariants for the public two-stage calculator; not issuer verification."""
import random
import unittest
from datetime import date
from test_v2_product_compare import payload, CompareInput, compare

class ProductAuditTests(unittest.TestCase):
    def test_seeded_profiles(self):
        rng=random.Random(20261209)
        for i in range(300):
            with self.subTest(profile=i):
                values={k:rng.randrange(0,150001) for k in (
                    "amazon_monthly_inr","other_online_monthly_inr","offline_monthly_inr",
                    "flipkart_monthly_inr","myntra_monthly_inr","food_delivery_monthly_inr")}
                data=CompareInput(**payload(**values,age=rng.choice([None,18,35,70,71]),
                    resident_india=rng.choice(["yes","no","unknown"]),
                    max_first_year_fee_inr=rng.choice([None,0,600,1200]),
                    amazon_invite=rng.choice(["yes","no","unknown"]),
                    prime=rng.choice(["yes","no","unknown"]),
                    amazon_balance_use_percent=rng.randrange(101),low_spend_percent=rng.randrange(101),
                    current_card_base_inr=rng.randrange(-1000,50001),
                    current_card_low_inr=rng.randrange(-1000,50001)))
                out=compare(data,date(2026,12,9))
                self.assertEqual(len(out["cards"]),5)
                self.assertFalse(out["real_card_recommendations"])
                allowed=[]
                for c in out["cards"]:
                    base,low=c["scenarios"]
                    self.assertLessEqual(low["gross_rewards_paise"],base["gross_rewards_paise"])
                    for row,alt in zip((base,low),(data.current_card_base_inr,data.current_card_low_inr)):
                        self.assertGreaterEqual(row["usable_rewards_paise"],0)
                        self.assertLessEqual(row["usable_rewards_paise"],row["gross_rewards_paise"])
                        self.assertEqual(row["net_paise"],row["usable_rewards_paise"]-row["fees_paise"]-row["tax_paise"])
                        self.assertEqual(row["incremental_paise"],row["net_paise"]-alt*100)
                    worst=min(base["incremental_paise"],low["incremental_paise"])
                    self.assertEqual(c["worst_incremental_paise"],worst)
                    fee=base["fees_paise"]+base["tax_paise"]
                    within=data.max_first_year_fee_inr is None or fee<=data.max_first_year_fee_inr*100
                    self.assertEqual(c["within_fee_budget"],within)
                    eligible=data.resident_india!="no"
                    if c["card_id"]=="amazon-pay-icici": eligible=eligible and data.amazon_invite=="yes"
                    if c["card_id"] in ("axis-flipkart","axis-cashback"):
                        eligible=eligible and data.resident_india=="yes" and data.age is not None and data.age<=70
                    if eligible and within and worst>0: allowed.append((-worst,c["card_id"]))
                expected=[card_id for _,card_id in sorted(allowed)]
                self.assertEqual(out["shortlist"],expected)
                self.assertEqual(out["highest_modeled_value_card_id"],expected[0] if expected else None)
    def test_no_spend_and_zero_lower_scenario(self):
        for changes in (dict(amazon_monthly_inr=0,other_online_monthly_inr=0,offline_monthly_inr=0),
                        dict(low_spend_percent=0),dict(current_card_base_inr=1000000,current_card_low_inr=1000000)):
            out=compare(CompareInput(**payload(**changes)),date(2026,12,9))
            self.assertEqual(out["shortlist"],[])
            self.assertIsNone(out["highest_modeled_value_card_id"])
