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

        # Offline fixture: no network model download or silent skips.
        from retriever import SimpleKeywordRetriever
        self.retriever = SimpleKeywordRetriever()
        self.retriever.index_cards(self.cards)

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
        results = self.retriever.search(
            "travel lounge", top_k=3, metadata_filter={"reward_type": "shopping"}
        )
        self.assertEqual([r["card_id"] for r in results], ["CC_T3"])
        self.assertEqual(self.retriever.search("travel", metadata_filter={"annual_fee": 0})[0]["card_id"], "CC_T2")
        self.assertEqual(self.retriever.search("travel", metadata_filter={"reward_type": "unknown"}), [])

    def test_unsupported_filter_fails_explicitly(self):
        with self.assertRaises(ValueError):
            self.retriever.search("travel", metadata_filter={"annual_fee": {"$lte": 1000}})


if __name__ == "__main__":
    unittest.main()
