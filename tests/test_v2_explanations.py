"""Exact ranking reason contracts; encoded rules only, not bank verification."""
import unittest
from datetime import date
from test_v2_product_compare import payload, CompareInput, compare

class TestExplanations(unittest.TestCase):
    def test_exclusion_reason_matrix(self):
        cases = [
            ({"resident_india":"no"}, None, "RESIDENCY_MISMATCH"),
            ({"amazon_invite":"unknown"}, "amazon-pay-icici", "INVITATION_UNCONFIRMED"),
            ({"amazon_invite":"no"}, "amazon-pay-icici", "INVITATION_UNCONFIRMED"),
            ({"age":71,"resident_india":"yes"}, "axis-flipkart", "AGE_OUTSIDE_LISTED_RANGE"),
            ({"age":71,"resident_india":"yes"}, "axis-cashback", "AGE_OUTSIDE_LISTED_RANGE"),
            ({"age":None,"resident_india":"yes"}, "axis-cashback", "AGE_OR_RESIDENCY_UNCONFIRMED"),
            ({"age":30,"resident_india":"unknown"}, "axis-flipkart", "AGE_OR_RESIDENCY_UNCONFIRMED"),
            ({"max_first_year_fee_inr":0}, "cashback-sbi", "FEE_BUDGET_EXCEEDED"),
            ({"max_first_year_fee_inr":600}, "axis-cashback", "FEE_BUDGET_EXCEEDED"),
            ({"low_spend_percent":0}, None, "NO_POSITIVE_CONSERVATIVE_VALUE"),
        ]
        for changes, card_id, reason in cases:
            with self.subTest(changes=changes,card=card_id):
                out=compare(CompareInput(**payload(**changes)), date(2026,12,9))
                for c in out["cards"]:
                    if card_id is None or c["card_id"]==card_id:
                        self.assertIn(reason,c["shortlist_exclusion_reasons"])
                        self.assertIsNone(c["shortlist_rank"])
    def test_ranks_and_combined_reasons(self):
        out=compare(CompareInput(**payload(age=30,resident_india="yes")),date(2026,12,9))
        for c in out["cards"]:
            rank=out["shortlist"].index(c["card_id"])+1 if c["card_id"] in out["shortlist"] else None
            self.assertEqual(c["shortlist_rank"],rank)
            self.assertEqual(bool(c["shortlist_exclusion_reasons"]),rank is None)
        out=compare(CompareInput(**payload(age=71,resident_india="no",max_first_year_fee_inr=0,low_spend_percent=0)),date(2026,12,9))
        c=next(c for c in out["cards"] if c["card_id"]=="axis-cashback")
        self.assertEqual(set(c["shortlist_exclusion_reasons"]),{"RESIDENCY_MISMATCH","AGE_OUTSIDE_LISTED_RANGE","FEE_BUDGET_EXCEEDED","NO_POSITIVE_CONSERVATIVE_VALUE"})
