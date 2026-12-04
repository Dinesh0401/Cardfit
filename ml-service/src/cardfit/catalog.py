"""Versioned, explicitly reviewed policy contracts. Money is integer INR paise."""
from dataclasses import asdict, dataclass
from datetime import date
from hashlib import sha256
import json
import re
from urllib.parse import urlsplit


def nonnegative(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


@dataclass(frozen=True)
class Evidence:
    source_url: str
    document_sha256: str
    reviewer: str
    verified_on: date
    effective_from: date
    expires_on: date
    fixture: bool = True

    def __post_init__(self):
        url = urlsplit(self.source_url)
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("HTTPS source without credentials required")
        if not re.fullmatch(r"[a-f0-9]{64}", self.document_sha256):
            raise ValueError("document SHA-256 required")
        if not self.reviewer.strip() or type(self.fixture) is not bool:
            raise ValueError("reviewer and fixture flag required")
        if not all(type(d) is date for d in (self.verified_on, self.effective_from, self.expires_on)):
            raise ValueError("dates required")
        if self.expires_on < max(self.verified_on, self.effective_from):
            raise ValueError("invalid evidence dates")

    def usable(self, as_of, allow_fixture=False):
        if type(as_of) is not date or type(allow_fixture) is not bool:
            raise ValueError("explicit date and boolean fixture flag required")
        return ((allow_fixture or not self.fixture)
                and max(self.effective_from, self.verified_on) <= as_of <= self.expires_on)


@dataclass(frozen=True)
class RewardRule:
    category: str
    rate_bps: int
    monthly_cap_paise: int

    def __post_init__(self):
        if not self.category.strip():
            raise ValueError("category required")
        nonnegative(self.rate_bps, "rate_bps")
        nonnegative(self.monthly_cap_paise, "monthly cap")
        if self.rate_bps > 10000:
            raise ValueError("rate cannot exceed 100%")


@dataclass(frozen=True)
class CardPolicy:
    card_id: str
    version: str
    issuer: str
    evidence: Evidence
    rules_complete: bool
    utility_complete: bool
    minimum_income_paise: int | None
    minimum_credit_score: int | None
    minimum_age: int | None
    employment_types: tuple[str, ...]
    joining_fee_paise: int
    annual_fee_paise: int
    reward_rules: tuple[RewardRule, ...]
    shared_monthly_cap_paise: int

    def __post_init__(self):
        if not all(x.strip() for x in (self.card_id, self.version, self.issuer)):
            raise ValueError("identity required")
        if type(self.rules_complete) is not bool or type(self.utility_complete) is not bool:
            raise ValueError("coverage flags must be boolean")
        for name in ("joining_fee_paise", "annual_fee_paise", "shared_monthly_cap_paise"):
            nonnegative(getattr(self, name), name)
        for name in ("minimum_income_paise", "minimum_credit_score", "minimum_age"):
            value = getattr(self, name)
            if value is not None:
                nonnegative(value, name)
        if self.minimum_credit_score is not None and not 300 <= self.minimum_credit_score <= 900:
            raise ValueError("invalid minimum credit score")
        if self.minimum_age is not None and not 18 <= self.minimum_age <= 100:
            raise ValueError("invalid minimum age")
        if type(self.employment_types) is not tuple or any(not x.strip() for x in self.employment_types):
            raise ValueError("employment types must be immutable nonempty strings")
        if type(self.reward_rules) is not tuple or not all(isinstance(x, RewardRule) for x in self.reward_rules):
            raise ValueError("immutable reward rules required")
        if len({x.category for x in self.reward_rules}) != len(self.reward_rules):
            raise ValueError("overlapping reward categories not supported")

    def record(self):
        result = asdict(self)
        for key in ("verified_on", "effective_from", "expires_on"):
            result["evidence"][key] = result["evidence"][key].isoformat()
        return result

    @classmethod
    def from_record(cls, raw):
        data = dict(raw)
        ev = dict(data.pop("evidence"))
        for key in ("verified_on", "effective_from", "expires_on"):
            ev[key] = date.fromisoformat(ev[key])
        data["employment_types"] = tuple(data["employment_types"])
        data["reward_rules"] = tuple(RewardRule(**r) for r in data["reward_rules"])
        return cls(evidence=Evidence(**ev), **data)


def snapshot(policies):
    """Immutable-by-content payload; one policy version per card per snapshot."""
    records = sorted((p.record() for p in policies), key=lambda r: r["card_id"])
    if len({r["card_id"] for r in records}) != len(records):
        raise ValueError("duplicate card in snapshot")
    payload = canonical_bytes({"schema": "cardfit-policy-v1", "policies": records})
    return sha256(payload).hexdigest(), payload


def load_snapshot(payload, expected_hash):
    if sha256(payload).hexdigest() != expected_hash:
        raise ValueError("snapshot hash mismatch")
    data = json.loads(payload)
    if data["schema"] != "cardfit-policy-v1":
        raise ValueError("unsupported schema")
    policies = tuple(CardPolicy.from_record(r) for r in data["policies"])
    if snapshot(policies)[1] != payload:
        raise ValueError("noncanonical snapshot")
    return policies
