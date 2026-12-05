"""Offline Gold admission. Trust boundary: reviewer identities and source bytes
must come from an authorized human-controlled process, never a public API.
Integrity and completeness checks are not authentication or semantic verification.
"""
from dataclasses import dataclass
from datetime import date
from hashlib import sha256

from .catalog import CardPolicy, canonical_bytes, snapshot

REQUIRED_FIELDS = frozenset({
    "identity_and_availability", "eligibility", "reward_rules", "reward_caps",
    "fees", "tax_interest_other_charges", "redemption_exclusions_rounding",
    "effective_dates", "reference_calculation",
})


@dataclass(frozen=True)
class FieldEvidence:
    field: str
    document_sha256: str
    locator: str


@dataclass(frozen=True)
class Review:
    reviewer_id: str
    policy_sha256: str
    reviewed_on: date
    field_evidence_sha256: str
    decision: str


def policy_hash(policy):
    return sha256(canonical_bytes(policy.record())).hexdigest()


def evidence_hash(evidence):
    rows = sorted((vars(e) for e in evidence), key=lambda row: row["field"])
    return sha256(canonical_bytes(rows)).hexdigest()


def publish_reviewed_gold(entries, documents, as_of, trusted_reviewers):
    """Each entry is (policy, field evidence, two separate review attestations).

    documents maps digest to actual archived bytes. trusted_reviewers is set by
    the operator, not by a request. Review attestations are not cryptographically
    signed; the operator must authenticate authors and official source provenance.
    """
    if type(as_of) is not date:
        raise ValueError("as_of must be a date")
    entries = tuple(entries)
    if not entries:
        raise ValueError("empty reviewed publication")
    policies = []
    for policy, references, reviews in entries:
        if not isinstance(policy, CardPolicy) or policy.evidence.fixture:
            raise ValueError("only non-fixture policy allowed")
        if not policy.evidence.usable(as_of) or not policy.rules_complete or not policy.utility_complete:
            raise ValueError("incomplete or stale policy")
        references, reviews = tuple(references), tuple(reviews)
        if {e.field for e in references} != REQUIRED_FIELDS or len(references) != len(REQUIRED_FIELDS):
            raise ValueError("complete unique field references required")
        for digest in {e.document_sha256 for e in references} | {policy.evidence.document_sha256}:
            raw = documents.get(digest)
            if type(raw) is not bytes or not raw or sha256(raw).hexdigest() != digest:
                raise ValueError("missing or mismatched source bytes")
        if any(not e.locator.strip() for e in references):
            raise ValueError("document locator required")
        digest, reference_digest = policy_hash(policy), evidence_hash(references)
        if len(reviews) != 2 or len({r.reviewer_id for r in reviews}) != 2:
            raise ValueError("two distinct review attestations required")
        if policy.evidence.reviewer not in {r.reviewer_id for r in reviews}:
            raise ValueError("policy reviewer must participate")
        for review in reviews:
            if (review.reviewer_id not in trusted_reviewers
                    or review.policy_sha256 != digest
                    or review.field_evidence_sha256 != reference_digest
                    or review.decision != "APPROVE"
                    or type(review.reviewed_on) is not date
                    or not max(policy.evidence.verified_on, policy.evidence.effective_from) <= review.reviewed_on <= as_of):
                raise ValueError("review not valid for this policy and evidence")
        policies.append(policy)
    return snapshot(policies)
