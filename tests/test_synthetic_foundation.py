import sys
import unittest
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ml-service/src'))
from data_pipeline import generate_customers, generate_interactions, CATEGORIES
from feature_scaling import normalize_income


class TestSyntheticFoundation(unittest.TestCase):
    def test_seed_reproducibility(self):
        pd.testing.assert_frame_equal(generate_customers(20, 5), generate_customers(20, 5))
        self.assertFalse(generate_customers(20, 5).equals(generate_customers(20, 6)))

    def test_spending_and_unique_ids(self):
        profiles = generate_customers(100)
        self.assertTrue(profiles.customer_id.is_unique)
        self.assertTrue((profiles[[f'{c}_spending' for c in CATEGORIES]].sum(axis=1) <= profiles.monthly_spending).all())

    def test_interactions(self):
        customers = generate_customers(30)
        cards = pd.DataFrame({'card_id': ['A', 'B'], 'annual_fee': [0, 500], 'minimum_income': [20000, 40000], 'minimum_credit_score': [650, 700], 'reward_type': ['cashback', 'travel']})
        result = generate_interactions(customers, cards)
        pd.testing.assert_frame_equal(result, generate_interactions(customers, cards))
        self.assertEqual(len(result), 60)
        self.assertFalse(result.duplicated(['customer_id', 'card_id']).any())
        self.assertTrue(result.interaction.isin([0, 1]).all())
        self.assertTrue(result.preference_score.between(0, 1).all())

    def test_income_batch_singleton_parity(self):
        incomes = pd.Series([0, 25000, 50000, 100000, 1000000])
        batch = normalize_income(incomes)
        for i, value in enumerate(incomes):
            self.assertEqual(batch.iloc[i], normalize_income(pd.Series([value])).iloc[0])
        self.assertTrue(batch.is_monotonic_increasing)
        self.assertTrue(batch.between(0, 1).all())
        self.assertEqual(batch.iloc[2], .5)
