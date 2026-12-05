"""Unit tests for guardrails and end-to-end recommender edge cases."""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml-service", "src"))
from guardrails import validate_explanation, DISCLAIMER


class TestGuardrailsAndRecommender(unittest.TestCase):
    """Test factual grounding and hallucination prevention."""

    def test_prohibited_phrases_redaction(self):
        """Test that prohibited phrases are removed."""
        card_facts = {
            "card_name": "Test Card",
            "annual_fee": 500,
            "cashback_rate": 2.0,
            "minimum_credit_score": 700,
        }

        explanation = (
            "This card has guaranteed approval and is the best financial "
            "advice for your situation."
        )

        result = validate_explanation(explanation, card_facts)

        # Should have violations
        self.assertFalse(result["is_grounded"])
        self.assertGreater(len(result["violations"]), 0)

        # Prohibited phrases should be removed
        self.assertNotIn("guaranteed approval", result["validated_explanation"].lower())
        body = result["validated_explanation"].removesuffix(DISCLAIMER).lower()
        self.assertNotIn("financial advice", body)

        # Disclaimer should be present
        self.assertIn(DISCLAIMER, result["validated_explanation"])

    def test_end_to_end_recommender_edge_cases(self):
        """Test recommender with ineligible customer."""
        try:
            from data_pipeline import generate_credit_cards
            from candidate_generation import filter_eligible_cards

            cards = generate_credit_cards()

            # Very low income and credit score
            customer = {
                "monthly_income": 10000,
                "credit_score": 400,
                "employment_type": "student",
            }

            eligible, rejected = filter_eligible_cards(customer, cards)

            # Should have no eligible cards
            self.assertEqual(len(eligible), 0)
            self.assertGreater(len(rejected), 0)

            # Each rejection should have clear reasons
            for rej in rejected:
                self.assertIn("card_name", rej)
                self.assertIn("reasons", rej)
                self.assertGreater(len(rej["reasons"]), 0)

        except ImportError:
            self.skipTest("Data pipeline not available")


if __name__ == "__main__":
    unittest.main()
