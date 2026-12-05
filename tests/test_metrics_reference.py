import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service" / "src"))
from evaluation import precision_at_k, recall_at_k, hit_rate_at_k, ndcg_at_k, map_at_k


class TestReferenceMetrics(unittest.TestCase):
    metrics = (precision_at_k, recall_at_k, hit_rate_at_k, ndcg_at_k, map_at_k)

    def test_worked_example(self):
        actual, predicted = ['a', 'b', 'c'], ['a', 'x', 'b']
        self.assertAlmostEqual(precision_at_k(actual, predicted, 3), 2/3)
        self.assertAlmostEqual(recall_at_k(actual, predicted, 3), 2/3)
        self.assertEqual(hit_rate_at_k(actual, predicted, 3), 1)
        self.assertAlmostEqual(ndcg_at_k(actual, predicted, 3), 1.5 / (1 + 1/math.log2(3) + .5))
        self.assertAlmostEqual(map_at_k(actual, predicted, 3), (1 + 2/3)/3)

    def test_empty_and_no_match(self):
        for metric in self.metrics:
            self.assertEqual(metric([], ['a'], 3), 0)
            self.assertEqual(metric(['a'], [], 3), 0)
            self.assertEqual(metric(['a'], ['b'], 3), 0)

    def test_duplicate_predictions_and_labels(self):
        self.assertEqual(precision_at_k(['a', 'a'], ['a', 'a'], 2), .5)
        self.assertEqual(recall_at_k(['a', 'a'], ['a', 'a'], 2), 1)
        self.assertEqual(map_at_k(['a', 'a'], ['a', 'a'], 2), 1)
        self.assertEqual(ndcg_at_k(['a', 'a'], ['a', 'a'], 2), 1)

    def test_short_list(self):
        self.assertEqual(precision_at_k(['a'], ['a'], 3), 1/3)
        self.assertEqual(recall_at_k(['a'], ['a'], 3), 1)

    def test_invalid_k(self):
        for metric in self.metrics:
            for k in (0, -1, 1.5, True):
                with self.assertRaises(ValueError):
                    metric(['a'], ['a'], k)

    def test_perfect_ranking(self):
        for metric in self.metrics:
            self.assertEqual(metric(['a', 'b'], ['b', 'a'], 2), 1)
