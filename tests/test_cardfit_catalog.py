import json
import sys
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.catalog import CardPolicy, Evidence, RewardRule, snapshot, load_snapshot
from cardfit.ingestion import ingest_legacy_csv, publish_gold

TODAY = date(2026, 12, 4)


def fixture_policy(**kwargs):
    base = CardPolicy("A", "v1", "Fictional issuer",
                      Evidence("https://example.invalid/terms", "a"*64, "fixture reviewer",
                               TODAY, TODAY, date(2026, 12, 31)),
                      True, True, 2000000, 650, 18, (), 0, 10000,
                      (RewardRule("grocery", 200, 50000),), 50000)
    return replace(base, **kwargs)


class TestCatalog(unittest.TestCase):
    def test_snapshot_order_roundtrip_and_tamper(self):
        a, b = fixture_policy(), fixture_policy(card_id="B")
        digest, payload = snapshot([a, b])
        self.assertEqual(snapshot([b, a]), (digest, payload))
        self.assertEqual(load_snapshot(payload, digest), (a, b))
        with self.assertRaises(ValueError):
            load_snapshot(payload + b" ", digest)

    def test_duplicate_and_overlap_rejected(self):
        with self.assertRaises(ValueError):
            snapshot([fixture_policy(), fixture_policy(version="v2")])
        with self.assertRaises(ValueError):
            fixture_policy(reward_rules=(RewardRule("x", 100, 10), RewardRule("x", 200, 20)))

    def test_freshness_and_fixture_gate(self):
        p = fixture_policy()
        self.assertFalse(p.evidence.usable(TODAY))
        with self.assertRaises(ValueError):
            publish_gold([p], TODAY)
        self.assertEqual(publish_gold([p], TODAY, allow_fixture=True), snapshot([p]))
        with self.assertRaises(ValueError):
            publish_gold([p], date(2027, 1, 1), allow_fixture=True)
        with self.assertRaises(ValueError):
            publish_gold([p], date(2026, 12, 3), allow_fixture=True)

    def test_incomplete_policy_rejected(self):
        with self.assertRaises(ValueError):
            publish_gold([fixture_policy(utility_complete=False)], TODAY, True)

    def test_legacy_quarantined(self):
        raw = b"card_id,issuer,source_url,last_verified\nX,bank,https://example.invalid,2026-12-01\n"
        bronze, silver = ingest_legacy_csv(raw)
        self.assertEqual(json.loads(silver)["bronze_sha256"], bronze["sha256"])
        self.assertEqual(json.loads(silver)["rows"][0]["status"], "QUARANTINED")
        self.assertEqual(ingest_legacy_csv(raw), (bronze, silver))
        with self.assertRaises(ValueError):
            ingest_legacy_csv(raw + b"X,bank,https://example.invalid,2026-12-01\n")

    def test_invalid_contracts(self):
        with self.assertRaises(ValueError):
            RewardRule("x", 10001, 100)
        with self.assertRaises(ValueError):
            fixture_policy(annual_fee_paise=-1)
        with self.assertRaises(ValueError):
            fixture_policy(minimum_credit_score=901)
