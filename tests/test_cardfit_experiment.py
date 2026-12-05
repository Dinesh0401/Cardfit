import sys
import unittest
import tempfile
from hashlib import sha256
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.experiment import FEATURES, synthetic_data, split_groups, run, register_experiment, TOLERANCE_PAISE


class TestPreferenceExperiment(unittest.TestCase):
    def test_synthetic_reproducibility_and_feature_allowlist(self):
        a, _ = synthetic_data(40, 7)
        b, _ = synthetic_data(40, 7)
        pd.testing.assert_frame_equal(a, b)
        self.assertEqual(set(a.columns), {"group_id", "card_id", "label", *FEATURES})
        self.assertNotIn("credit_score", FEATURES)
        self.assertNotIn("label", FEATURES)
        self.assertNotIn("group_id", FEATURES)

    def test_disjoint_groups(self):
        frame, _ = synthetic_data(80, 42)
        parts = split_groups(frame, 43)
        groups = [set(p.group_id) for p in parts.values()]
        self.assertEqual(sum(map(len, groups)), len(set.union(*groups)))
        self.assertEqual([len(g) for g in groups], [40,12,12,16])

    def test_full_experiment_and_registry(self):
        report, candidate = run(42, 80)
        self.assertEqual(report["promotion_status"], "BLOCKED_SYNTHETIC_ONLY")
        self.assertEqual(report["label_source"], "synthetic")
        self.assertIn(report["selected"], report["validation"])
        self.assertEqual(report["test"]["policy"]["groups"], 16)
        self.assertEqual(report["test"]["policy"]["constraint_violations"], 0)
        self.assertLessEqual(report["test"]["policy"]["max_utility_regret_paise"], TOLERANCE_PAISE)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "experiment"
            result = register_experiment(out, report, candidate)
            self.assertEqual(result["artifact_sha256"], sha256((out/"experimental_challenger.joblib").read_bytes()).hexdigest())
            with self.assertRaises(FileExistsError):
                register_experiment(out, report, candidate)
