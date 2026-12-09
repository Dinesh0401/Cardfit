"""Fifty deterministic, independently named boundary cases for the current encoded rules.

These are regression tests, not fifty user interviews or issuer confirmations.
"""
import unittest
from datetime import date
from test_v2_product_compare import payload, CompareInput, compare

class FiftyBoundaryCases(unittest.TestCase):
    pass

# Gross cashback expected in paise, hand-derived at tier and cap boundaries.
CASES=[]
for spend,expected in [(0,0),(1,60),(999,59940),(1000,60000),(10000,600000),(39999,2399940),(40000,2400000),(40001,2400060),(100000,6000000),(150000,9000000)]:
    CASES.append((f"amazon_prime_{spend}",{"amazon_monthly_inr":spend},"amazon-pay-icici","gross_rewards_paise",expected))
for spend,expected in [(0,0),(1,60),(39999,2399940),(40000,2400000),(40001,2400000),(100000,2400000)]:
    CASES.append((f"sbi_online_{spend}",{"other_online_monthly_inr":spend},"cashback-sbi","gross_rewards_paise",expected))
for spend,expected in [(1,12),(199999,2399988),(200000,2400000),(200001,2400000)]:
    CASES.append((f"sbi_offline_{spend}",{"offline_monthly_inr":spend},"cashback-sbi","gross_rewards_paise",expected))
for spend,expected in [(0,0),(1,48),(12499,599952),(12500,600000),(12501,600000),(50000,600000)]:
    CASES.append((f"ace_food_{spend}",{"food_delivery_monthly_inr":spend},"axis-ace","gross_rewards_paise",expected))
for spend,expected in [(0,0),(1,60),(26666,1599960),(26667,1600000),(30000,1600000),(100000,1600000)]:
    CASES.append((f"flipkart_quarterly_{spend}",{"flipkart_monthly_inr":spend},"axis-flipkart","gross_rewards_paise",expected))
for spend,expected in [(0,0),(1,88),(17777,1599928),(17778,1600000),(30000,1600000),(100000,1600000)]:
    CASES.append((f"myntra_quarterly_{spend}",{"myntra_monthly_inr":spend},"axis-flipkart","gross_rewards_paise",expected))
for spend,expected in [(0,0),(1,24),(4999,119976),(5000,120000),(5001,120060),(39999,2219940),(40000,2220000),(40001,2220084),(70000,4740000),(100000,4800000),(150000,4800000),(200000,4800000)]:
    CASES.append((f"axis_progressive_{spend}",{"other_online_monthly_inr":spend},"axis-cashback","gross_rewards_paise",expected))
assert len(CASES)==50
for name,changes,card_id,field,expected in CASES:
    # Merge overrides before calling payload to avoid duplicate keyword arguments.
    def make(changes=changes,card_id=card_id,field=field,expected=expected):
        def test(self):
            values=dict(amazon_monthly_inr=0,other_online_monthly_inr=0,offline_monthly_inr=0)
            values.update(changes)
            out=compare(CompareInput(**payload(**values)),date(2026,12,9))
            row=next(c for c in out["cards"] if c["card_id"]==card_id)
            self.assertEqual(row["scenarios"][0][field],expected)
        return test
    setattr(FiftyBoundaryCases,"test_"+name,make())
