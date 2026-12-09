import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from fastapi.testclient import TestClient
from cardfit.api_v2 import create_app
from cardfit.live_sources import SourceCache, capture

class TestV2API(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app(SourceCache(lambda: capture(lambda s: s.marker.encode()))))

    def test_runtime_journeys(self):
        health = self.client.get("/api/v2/health")
        self.assertFalse(health.json()["real_card_recommendations"])
        r = self.client.get("/api/v2/journeys")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["cache-control"], "no-store")
        self.assertEqual(len(r.json()["journeys"]), 5)
        self.assertEqual(r.json()["actual_human_participants"], 0)

    def test_source_monitor_does_not_approve(self):
        r = self.client.get("/api/v2/sources")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()["sources"]), 4)
        self.assertEqual(r.json()["approved_policy_count"], 0)
        self.assertTrue(all(not s["eligible_for_recommendation"] for s in r.json()["sources"]))
        self.assertEqual(self.client.post("/api/v2/sources", json={"url": "https://example.invalid"}).status_code, 405)

    def test_health_discloses_serving_boundaries(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"RENDER_GIT_COMMIT":"a"*40}):
            r=self.client.get("/api/v2/health")
        body=r.json()
        self.assertEqual(r.headers["cache-control"],"no-store")
        self.assertEqual(body["calculation_mode"],"deterministic_two_stage")
        self.assertIs(body["ml_serving"],False)
        self.assertEqual(body["release_revision"],"a"*40)
        self.assertEqual(body["review_by"],"2027-01-04")
        with patch.dict("os.environ", {"RENDER_GIT_COMMIT":"untrusted string"}):
            self.assertIsNone(self.client.get("/api/v2/health").json()["release_revision"])
