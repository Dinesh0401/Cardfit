import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.validation import paired_interval, reliability_bins, validate_oracles, validate_seed


class TestScientificValidation(unittest.TestCase):
    def test_bootstrap_reproducible_and_paired(self):
        result = paired_interval([0, 1, -1, 0], 42)
        self.assertEqual(result, paired_interval([0, 1, -1, 0], 42))
        self.assertEqual(result["mean"], 0)
        self.assertLessEqual(result["lower"], 0)
        self.assertGreaterEqual(result["upper"], 0)
        self.assertEqual(paired_interval([1, 1, 1])["lower"], 1)
        with self.assertRaises(ValueError):
            paired_interval([float("nan"), 0])

    def test_reliability_includes_endpoints(self):
        result = reliability_bins([0, 1, 1], [0, .2, 1])
        self.assertEqual(sum(x["count"] for x in result), 3)
        self.assertEqual(result[-1]["observed_rate"], 1)
        self.assertIsNone(result[2]["observed_rate"])

    def test_reference_oracles_and_ablation(self):
        report = validate_oracles()
        self.assertEqual(report["cases"], 20)
        full = report["ablation"]["full"]
        self.assertEqual(full["selected"], 4)
        self.assertEqual(full["unsafe"], 0)
        for name in ("no_freshness", "point_estimate", "no_public_screen"):
            candidate = report["ablation"][name]
            self.assertGreater(candidate["unsafe"], 0)
            self.assertEqual(candidate["matched_coverage"]["coverage"], full["matched_coverage"]["coverage"])

    def test_fresh_seed_and_zero_tolerance(self):
        report = validate_seed(45, 80)
        self.assertEqual(report["test_groups"], 16)
        self.assertEqual(report["promotion_status"], "BLOCKED_SYNTHETIC_ONLY")
        zero = report["tolerance_ablation"]["0"]
        self.assertEqual(zero["max_regret_paise"], 0)
        self.assertLessEqual(report["tolerance_ablation"]["10000"]["max_regret_paise"], 10000)
