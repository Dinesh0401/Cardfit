import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.live_sources import SOURCES, observe, capture, SourceCache, MAX_BYTES

class TestLiveSources(unittest.TestCase):
    def test_unreviewed_observation(self):
        row = observe(SOURCES[0], lambda _: b"<html>Millennia Annual fee: Rs. 1,000<script>Annual fee: Rs. 999</script></html>")
        self.assertEqual(row["status"], "FETCHED_UNREVIEWED")
        self.assertEqual(row["annual_fee_observations_inr"], [1000])
        self.assertFalse(row["eligible_for_recommendation"])
        self.assertEqual(len(row["document_sha256"]), 64)

    def test_wrong_product_and_errors(self):
        self.assertEqual(observe(SOURCES[0], lambda _: b"access denied")["status"], "PRODUCT_NOT_CONFIRMED")
        self.assertEqual(observe(SOURCES[0], lambda _: b"x"*(MAX_BYTES+1))["status"], "UNAVAILABLE")
        def fail(_):
            raise OSError("network")
        self.assertEqual(observe(SOURCES[0], fail)["status"], "UNAVAILABLE")

    def test_cache_and_no_promotion(self):
        times, calls = [0], []
        def loader():
            calls.append(1)
            return capture(lambda s: s.marker.encode())
        c = SourceCache(loader, ttl=10, clock=lambda: times[0])
        first = c.get()
        self.assertEqual(first["approved_policy_count"], 0)
        self.assertEqual(len(first["sources"]), 4)
        self.assertIs(first, c.get())
        times[0] = 10
        self.assertIsNot(first, c.get())
        self.assertEqual(len(calls), 2)
