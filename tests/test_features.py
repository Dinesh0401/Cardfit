"""Unit tests for feature engineering module."""

import sys
import os
import unittest
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml-service", "src"))
from feature_engineering import compute_customer_features, compute_interaction_features


class TestFeatureEngineering(unittest.TestCase):
    """Test customer and interaction feature computations."""

    def _make_customer(self, **overrides):
        """Create a test customer profile."""
        base = {
            "customer_id": "TEST_001",
            "age": 30,
            "monthly_income": 50000,
            "employment_type": "salaried",
            "credit_score": 750,
            "monthly_spending": 25000,
            "grocery_spending": 5000,
            "travel_spending": 5000,
            "dining_spending": 5000,
            "fuel_spending": 5000,
            "online_spending": 5000,
            "existing_loans": 5000,
            "preferred_reward_type": "travel",
            "annual_fee_preference": "low",
        }
        base.update(overrides)
        return pd.DataFrame([base])

    def test_customer_features_normal(self):
        """Test feature computation with normal values."""
        df = self._make_customer()
        result = compute_customer_features(df)

        # income_to_spending_ratio = 50000/25000 = 2.0
        self.assertAlmostEqual(result["income_to_spending_ratio"].iloc[0], 2.0, places=2)

        # debt_burden_proxy = 5000/50000 = 0.1
        self.assertAlmostEqual(result["debt_burden_proxy"].iloc[0], 0.1, places=2)

        # All affinities should be 0.2 (5000/25000)
        for col in ["travel_affinity", "dining_affinity", "fuel_affinity",
                     "shopping_affinity", "grocery_affinity"]:
            self.assertAlmostEqual(result[col].iloc[0], 0.2, places=2)

        # All features should be non-negative
        for col in result.select_dtypes(include=[np.number]).columns:
            self.assertTrue(
                (result[col] >= 0).all(),
                f"Feature {col} has negative values"
            )

    def test_zero_spending_edge_case(self):
        """Test that zero spending doesn't cause division by zero."""
        df = self._make_customer(
            monthly_spending=0,
            grocery_spending=0,
            travel_spending=0,
            dining_spending=0,
            fuel_spending=0,
            online_spending=0
        )
        result = compute_customer_features(df)

        # Should not have NaN or Inf
        numeric_cols = result.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            self.assertFalse(
                result[col].isna().any(),
                f"Feature {col} has NaN with zero spending"
            )
            self.assertFalse(
                np.isinf(result[col]).any(),
                f"Feature {col} has Inf with zero spending"
            )

    def test_spending_diversity(self):
        """Test Shannon entropy spending diversity."""
        # Equal spending across categories → high diversity
        equal_df = self._make_customer(
            monthly_spending=25000,
            grocery_spending=5000,
            travel_spending=5000,
            dining_spending=5000,
            fuel_spending=5000,
            online_spending=5000
        )
        equal_result = compute_customer_features(equal_df)

        # All spending in one category → low diversity
        skewed_df = self._make_customer(
            monthly_spending=25000,
            grocery_spending=0,
            travel_spending=25000,
            dining_spending=0,
            fuel_spending=0,
            online_spending=0
        )
        skewed_result = compute_customer_features(skewed_df)

        self.assertGreater(
            equal_result["spending_diversity"].iloc[0],
            skewed_result["spending_diversity"].iloc[0],
            "Equal spending should have higher diversity than skewed"
        )

    def test_interaction_features(self):
        """Test interaction feature computation."""
        customers = self._make_customer()
        cards = pd.DataFrame([{
            "card_id": "CC_TEST",
            "card_name": "Test Card",
            "issuer": "Test Bank",
            "annual_fee": 500,
            "minimum_income": 25000,
            "minimum_credit_score": 700,
            "cashback_rate": 2.0,
            "reward_type": "travel",
            "travel_benefits": "2x points on travel",
            "dining_benefits": "none",
            "fuel_benefits": "none",
            "lounge_access": "none",
            "welcome_bonus": "1000 points",
            "category": "mid_tier",
            "eligibility": "All",
            "restrictions": "none",
            "description": "Test card for unit testing",
        }])
        interactions = pd.DataFrame([{
            "customer_id": "TEST_001",
            "card_id": "CC_TEST",
            "interaction": 1,
            "preference_score": 0.7,
        }])

        result = compute_interaction_features(customers, cards, interactions)

        # Reward match should be 1.0 (both are "travel")
        self.assertEqual(result["reward_match_score"].iloc[0], 1.0)

        # All interaction features should be in [0, 1]
        interaction_cols = [
            "reward_match_score", "travel_match", "dining_match",
            "fuel_match", "shopping_match", "fee_affordability",
            "income_eligibility", "credit_score_eligibility",
            "benefit_match_score", "overall_card_affinity"
        ]
        for col in interaction_cols:
            val = result[col].iloc[0]
            self.assertGreaterEqual(val, 0.0, f"{col} < 0")
            self.assertLessEqual(val, 1.01, f"{col} > 1")


if __name__ == "__main__":
    unittest.main()
