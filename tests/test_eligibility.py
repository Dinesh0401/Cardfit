"""Unit tests for eligibility filtering (Stage 1)."""

import sys
import os
import unittest
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml-service", "src"))
from candidate_generation import filter_eligible_cards


class TestEligibilityFiltering(unittest.TestCase):
    """Test hard eligibility constraint enforcement."""

    def setUp(self):
        """Create a small test card catalog."""
        self.cards = pd.DataFrame([
            {
                "card_id": "CC_LOW", "card_name": "Basic Card",
                "issuer": "Test Bank", "annual_fee": 0,
                "minimum_income": 15000, "minimum_credit_score": 650,
                "cashback_rate": 1.0, "reward_type": "cashback",
                "travel_benefits": "none", "dining_benefits": "none",
                "fuel_benefits": "none", "lounge_access": "none",
                "welcome_bonus": "none", "category": "entry",
                "eligibility": "All", "restrictions": "none",
                "description": "Basic entry card",
            },
            {
                "card_id": "CC_MID", "card_name": "Gold Card",
                "issuer": "Test Bank", "annual_fee": 1500,
                "minimum_income": 40000, "minimum_credit_score": 700,
                "cashback_rate": 2.0, "reward_type": "travel",
                "travel_benefits": "2x points", "dining_benefits": "10% off",
                "fuel_benefits": "none", "lounge_access": "4 visits",
                "welcome_bonus": "5000 points", "category": "mid_tier",
                "eligibility": "Salaried", "restrictions": "none",
                "description": "Mid-tier travel card",
            },
            {
                "card_id": "CC_HIGH", "card_name": "Platinum Card",
                "issuer": "Test Bank", "annual_fee": 5000,
                "minimum_income": 100000, "minimum_credit_score": 750,
                "cashback_rate": 3.0, "reward_type": "lifestyle",
                "travel_benefits": "premium", "dining_benefits": "premium",
                "fuel_benefits": "premium", "lounge_access": "unlimited",
                "welcome_bonus": "50000 points", "category": "super_premium",
                "eligibility": "High income", "restrictions": "Min spend 1L/quarter",
                "description": "Super-premium lifestyle card",
            },
        ])

    def test_high_income_eligible(self):
        """High-income customer should be eligible for all cards."""
        customer = {
            "monthly_income": 150000,
            "credit_score": 800,
            "employment_type": "salaried",
        }
        eligible, rejected = filter_eligible_cards(customer, self.cards)
        self.assertEqual(len(eligible), 3)
        self.assertEqual(len(rejected), 0)

    def test_low_income_filtering(self):
        """Low-income customer should be filtered from premium cards."""
        customer = {
            "monthly_income": 20000,
            "credit_score": 720,
            "employment_type": "salaried",
        }
        eligible, rejected = filter_eligible_cards(customer, self.cards)

        # Should only be eligible for Basic Card
        self.assertEqual(len(eligible), 1)
        self.assertEqual(eligible.iloc[0]["card_name"], "Basic Card")

        # Should have rejection reasons for other cards
        self.assertEqual(len(rejected), 2)

    def test_low_credit_score_no_cards(self):
        """Very low credit score should filter out all cards."""
        customer = {
            "monthly_income": 200000,
            "credit_score": 500,
            "employment_type": "salaried",
        }
        eligible, rejected = filter_eligible_cards(customer, self.cards)

        # No cards should be eligible
        self.assertEqual(len(eligible), 0)
        self.assertEqual(len(rejected), 3)

        # Each rejection should have a credit score reason
        for rej in rejected:
            has_cs_reason = any("Credit score" in r for r in rej["reasons"])
            self.assertTrue(has_cs_reason, f"Missing credit score rejection for {rej['card_name']}")


if __name__ == "__main__":
    unittest.main()
