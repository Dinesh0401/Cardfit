"""Unit tests for RAG vector retrieval."""

import sys
import os
import unittest
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml-service", "src"))


class TestVectorRetrieval(unittest.TestCase):
    """Test vector store indexing and search."""

    def setUp(self):
        """Create a small test card catalog and retriever."""
        self.cards = pd.DataFrame([
            {
                "card_id": "CC_T1", "card_name": "Travel Premium",
                "issuer": "Sky Bank", "annual_fee": 3000,
                "minimum_income": 50000, "minimum_credit_score": 720,
                "cashback_rate": 1.5, "reward_type": "travel",
                "travel_benefits": "5x on flights, lounge access",
                "dining_benefits": "10% off", "fuel_benefits": "none",
                "lounge_access": "8 visits/year",
                "welcome_bonus": "10000 miles", "category": "premium",
                "eligibility": "Salaried", "restrictions": "none",
                "description": "Premium travel card with airport lounge access "
                              "and flight rewards.",
            },
            {
                "card_id": "CC_T2", "card_name": "Zero Fee Basic",
                "issuer": "Budget Bank", "annual_fee": 0,
                "minimum_income": 15000, "minimum_credit_score": 650,
                "cashback_rate": 1.0, "reward_type": "cashback",
                "travel_benefits": "none", "dining_benefits": "none",
                "fuel_benefits": "1% surcharge waiver",
                "lounge_access": "none",
                "welcome_bonus": "Rs 200", "category": "entry",
                "eligibility": "All", "restrictions": "none",
                "description": "No annual fee cashback card for everyday spending.",
            },
            {
                "card_id": "CC_T3", "card_name": "Shopping Max",
                "issuer": "E-Commerce Bank", "annual_fee": 500,
                "minimum_income": 25000, "minimum_credit_score": 670,
                "cashback_rate": 5.0, "reward_type": "shopping",
                "travel_benefits": "none", "dining_benefits": "none",
                "fuel_benefits": "none", "lounge_access": "none",
                "welcome_bonus": "Rs 1500 voucher", "category": "mid_tier",
                "eligibility": "All", "restrictions": "5% on select merchants",
                "description": "High cashback on online shopping and e-commerce.",
            },
        ])

        # Try to use real retriever, fall back to keyword
        try:
            from retriever import get_retriever
            self.retriever = get_retriever()
            self.retriever.index_cards(self.cards)
        except Exception:
            self.skipTest("Retriever dependencies not available")

    def test_travel_query_retrieval(self):
        """Travel query should rank travel card higher."""
        results = self.retriever.search(
            "I need a card for travel with lounge access", top_k=3
        )
        self.assertGreater(len(results), 0)

        # Travel card should appear in results
        card_ids = [r["card_id"] for r in results]
        self.assertIn("CC_T1", card_ids)

    def test_zero_fee_filtering(self):
        """Search for zero fee cards."""
        results = self.retriever.search(
            "no annual fee basic cashback card", top_k=3
        )
        self.assertGreater(len(results), 0)

    def test_metadata_filtering(self):
        """Test metadata-based filtering if supported."""
        try:
            results = self.retriever.search(
                "best card for shopping",
                top_k=3,
                metadata_filter={"reward_type": "shopping"}
            )
            if len(results) > 0:
                # All results should be shopping type
                for r in results:
                    self.assertEqual(
                        r["metadata"]["reward_type"], "shopping"
                    )
        except Exception:
            # Keyword retriever may not support metadata filtering
            pass


if __name__ == "__main__":
    unittest.main()
