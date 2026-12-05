"""Unit tests for ranking metrics."""

import sys
import os
import unittest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml-service", "src"))
from evaluation import precision_at_k, recall_at_k, hit_rate_at_k, ndcg_at_k, map_at_k


class TestRankingAndMetrics(unittest.TestCase):
    """Test ranking metric calculations."""

    def test_ranking_metrics_calculation(self):
        """Test basic metric computation."""
        actual = ["CC_001", "CC_003", "CC_005"]
        predicted = ["CC_001", "CC_002", "CC_003"]

        # Precision@3: 2 relevant / 3 = 0.6667
        p = precision_at_k(actual, predicted, 3)
        self.assertAlmostEqual(p, 2/3, places=3)

        # Recall@3: 2 found / 3 relevant = 0.6667
        r = recall_at_k(actual, predicted, 3)
        self.assertAlmostEqual(r, 2/3, places=3)

        # Hit@3: At least one relevant → 1.0
        h = hit_rate_at_k(actual, predicted, 3)
        self.assertEqual(h, 1.0)

        # NDCG@3: Should be > 0
        n = ndcg_at_k(actual, predicted, 3)
        self.assertGreater(n, 0.0)
        self.assertLessEqual(n, 1.0)

        # MAP@3: Should be > 0
        m = map_at_k(actual, predicted, 3)
        self.assertGreater(m, 0.0)
        self.assertLessEqual(m, 1.0)

    def test_gradient_boosting_ranker_fit(self):
        """Test that GradientBoosting ranker can fit and predict."""
        from sklearn.ensemble import HistGradientBoostingClassifier

        rng = np.random.RandomState(42)
        X = rng.rand(100, 5)
        y = (X[:, 0] + X[:, 1] > 1.0).astype(int)

        model = HistGradientBoostingClassifier(
            max_depth=3, max_iter=50, random_state=42
        )
        model.fit(X, y)

        proba = model.predict_proba(X[:5])
        self.assertEqual(proba.shape, (5, 2))
        self.assertTrue(np.all(proba >= 0))
        self.assertTrue(np.all(proba <= 1))


if __name__ == "__main__":
    unittest.main()
