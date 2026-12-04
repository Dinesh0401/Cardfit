import sys
import unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from data_pipeline import generate_customers
from feature_engineering import compute_customer_features


class TestActualFeatureParity(unittest.TestCase):
    def test_customer_features_batch_vs_singleton(self):
        profiles = generate_customers(12, seed=17)
        batch = compute_customer_features(profiles)
        for i in range(len(profiles)):
            single = compute_customer_features(profiles.iloc[[i]])
            pd.testing.assert_series_equal(batch.iloc[i], single.iloc[0])
