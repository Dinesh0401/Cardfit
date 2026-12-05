import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.review_queue import build_queue, REQUIRED_CHECKS


class TestIssuerReviewQueue(unittest.TestCase):
    def test_real_historical_catalog_is_never_automatically_approved(self):
        path = Path(__file__).resolve().parents[1] / "ml-service/data/raw/credit_cards.csv"
        raw = path.read_bytes()
        queue = build_queue(raw)
        self.assertEqual(queue, build_queue(raw))
        self.assertGreater(len(queue["items"]), 0)
        self.assertEqual(queue["approval_count"], 0)
        for item in queue["items"]:
            self.assertEqual(item["status"], "UNVERIFIED")
            self.assertEqual(item["checks"], dict.fromkeys(REQUIRED_CHECKS, "PENDING"))
