import sys
import unittest
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ml-service/src"))
from cardfit.admission import FieldEvidence, Review, REQUIRED_FIELDS, evidence_hash, policy_hash, publish_reviewed_gold
from cardfit.ingestion import publish_gold
from cardfit.catalog import load_snapshot
from test_cardfit_catalog import fixture_policy, TODAY


class TestGoldAdmission(unittest.TestCase):
    def setUp(self):
        # Test-only bytes/identities; never real issuer approvals.
        self.raw = b"fictional source bytes for unit test"
        self.digest = sha256(self.raw).hexdigest()
        p = fixture_policy()
        self.p = replace(p, evidence=replace(p.evidence, fixture=False, reviewer="test-a", document_sha256=self.digest))
        self.refs = tuple(FieldEvidence(f, self.digest, "test section") for f in sorted(REQUIRED_FIELDS))
        self.reviews = tuple(Review(r, policy_hash(self.p), TODAY, evidence_hash(self.refs), "APPROVE")
                             for r in ("test-a", "test-b"))
        self.docs = {self.digest: self.raw}
        self.trusted = {"test-a", "test-b"}

    def publish(self, p=None, refs=None, reviews=None, docs=None, trusted=None):
        return publish_reviewed_gold([(self.p if p is None else p, self.refs if refs is None else refs,
                                      self.reviews if reviews is None else reviews)],
                                     self.docs if docs is None else docs, TODAY,
                                     self.trusted if trusted is None else trusted)

    def test_roundtrip_and_legacy_bypass(self):
        digest, raw = self.publish()
        self.assertEqual(load_snapshot(raw, digest), (self.p,))
        with self.assertRaises(ValueError):
            publish_gold([self.p], TODAY)

    def test_missing_or_modified_document(self):
        for docs in ({}, {self.digest: self.raw + b"changed"}):
            with self.assertRaises(ValueError):
                self.publish(docs=docs)

    def test_missing_or_changed_field_evidence(self):
        for refs in (self.refs[:-1], (replace(self.refs[0], locator="changed"), *self.refs[1:])):
            with self.assertRaises(ValueError):
                self.publish(refs=refs)

    def test_untrusted_duplicate_or_rejected_review(self):
        for reviews in ((self.reviews[0],)*2, (self.reviews[0], replace(self.reviews[1], decision="REJECT"))):
            with self.assertRaises(ValueError):
                self.publish(reviews=reviews)
        with self.assertRaises(ValueError):
            self.publish(trusted={"test-a"})

    def test_changed_policy_requires_new_approval(self):
        with self.assertRaises(ValueError):
            self.publish(p=replace(self.p, annual_fee_paise=999))

    def test_fixture_and_empty_rejected(self):
        with self.assertRaises(ValueError):
            self.publish(p=fixture_policy())
        with self.assertRaises(ValueError):
            publish_reviewed_gold([], self.docs, TODAY, self.trusted)
