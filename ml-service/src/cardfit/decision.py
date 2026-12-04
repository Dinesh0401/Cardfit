"""Pure decision core. No I/O, external model, or issuer approval prediction."""
from dataclasses import dataclass
from datetime import date
from enum import Enum
from .catalog import CardPolicy, nonnegative, snapshot


class Eligibility(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Profile:
    income_paise: int | None
    credit_score: int | None
    age: int | None
    employment_type: str | None
    repayment_safe: bool | None

    def __post_init__(self):
        for name in ("income_paise", "credit_score", "age"):
            if getattr(self, name) is not None:
                nonnegative(getattr(self, name), name)
        if self.credit_score is not None and not 300 <= self.credit_score <= 900:
            raise ValueError("invalid credit score")
        if self.age is not None and not 18 <= self.age <= 100:
            raise ValueError("invalid age")
        if self.repayment_safe is not None and type(self.repayment_safe) is not bool:
            raise ValueError("repayment safety must be explicit boolean or unknown")
        if self.employment_type is not None and not self.employment_type.strip():
            raise ValueError("blank employment type")


def eligibility(profile: Profile, policy: CardPolicy, as_of: date, allow_fixture=False):
    if not policy.evidence.usable(as_of, allow_fixture):
        return Eligibility.UNKNOWN, ("EVIDENCE_UNUSABLE",)
    failed, unknown = [], []
    for value, minimum, name in (
        (profile.income_paise, policy.minimum_income_paise, "INCOME"),
        (profile.credit_score, policy.minimum_credit_score, "CREDIT_SCORE"),
        (profile.age, policy.minimum_age, "AGE"),
    ):
        if minimum is not None:
            if value is None:
                unknown.append(name + "_UNKNOWN")
            elif value < minimum:
                failed.append(name + "_BELOW_PUBLISHED_MINIMUM")
    if policy.employment_types:
        if profile.employment_type is None:
            unknown.append("EMPLOYMENT_UNKNOWN")
        elif profile.employment_type not in policy.employment_types:
            failed.append("EMPLOYMENT_NOT_LISTED")
    if not policy.rules_complete:
        unknown.append("PUBLIC_RULES_INCOMPLETE")
    if failed:
        return Eligibility.FAIL, tuple(failed + unknown)
    if unknown:
        return Eligibility.UNKNOWN, tuple(unknown)
    return Eligibility.PASS, ("ENCODED_PUBLIC_RULES_PASSED_NOT_APPROVAL",)


@dataclass(frozen=True)
class Month:
    """Disjoint, eligible-category spend. Unknown/unmodeled spend earns zero."""
    spending: tuple[tuple[str, int], ...]

    def __post_init__(self):
        if type(self.spending) is not tuple or any(type(x) is not tuple or len(x) != 2 for x in self.spending):
            raise ValueError("immutable spending pairs required")
        if len({k for k, _ in self.spending}) != len(self.spending):
            raise ValueError("duplicate spending categories")
        for key, amount in self.spending:
            if not key.strip():
                raise ValueError("category required")
            nonnegative(amount, "spending")


@dataclass(frozen=True)
class CardCosts:
    card_id: str
    interest_paise: int
    other_cost_paise: int
    tax_paise: int

    def __post_init__(self):
        if not self.card_id.strip():
            raise ValueError("card id required")
        for field in ("interest_paise", "other_cost_paise", "tax_paise"):
            nonnegative(getattr(self, field), field)


@dataclass(frozen=True)
class Scenario:
    name: str
    months: tuple[Month, ...]
    costs: tuple[CardCosts, ...]
    alternative_net_paise: int

    def __post_init__(self):
        if not self.name.strip() or type(self.months) is not tuple or len(self.months) != 12:
            raise ValueError("scenario requires name and 12 months")
        if not all(isinstance(x, Month) for x in self.months):
            raise ValueError("Month instances required")
        if type(self.costs) is not tuple or not all(isinstance(x, CardCosts) for x in self.costs):
            raise ValueError("immutable card-specific costs required")
        if len({c.card_id for c in self.costs}) != len(self.costs):
            raise ValueError("duplicate card costs")
        if type(self.alternative_net_paise) is not int:
            raise ValueError("explicit alternative value required")


@dataclass(frozen=True)
class Utility:
    rewards_paise: int
    fees_paise: int
    interest_paise: int
    other_cost_paise: int
    tax_paise: int
    net_paise: int
    incremental_paise: int


def utility(policy: CardPolicy, scenario: Scenario, first_year: bool):
    """Conservative monthly aggregate cashback; round down to whole paise.

    Supports explicit fixed fees, mutually exclusive categories and shared caps.
    Unsupported issuer conditions require utility_complete=False and abstention.
    Interest, taxes and other charges are explicit scenario inputs, not predictions.
    """
    if type(first_year) is not bool:
        raise ValueError("first_year must be explicit")
    if not policy.utility_complete:
        return None
    costs = next((x for x in scenario.costs if x.card_id == policy.card_id), None)
    if costs is None:
        return None
    rewards = 0
    for month in scenario.months:
        spend = dict(month.spending)
        subtotal = sum(min(spend.get(r.category, 0) * r.rate_bps // 10000,
                           r.monthly_cap_paise) for r in policy.reward_rules)
        rewards += min(subtotal, policy.shared_monthly_cap_paise)
    fees = policy.annual_fee_paise + (policy.joining_fee_paise if first_year else 0)
    net = rewards - fees - costs.interest_paise - costs.other_cost_paise - costs.tax_paise
    return Utility(rewards, fees, costs.interest_paise, costs.other_cost_paise,
                   costs.tax_paise, net, net - scenario.alternative_net_paise)


def recommend(profile, policies, scenarios, as_of, *, first_year, allow_fixture=False):
    """Rank verified passes by worst-case incremental value; no ML override."""
    policies, scenarios = tuple(policies), tuple(scenarios)
    if type(as_of) is not date or type(first_year) is not bool or type(allow_fixture) is not bool:
        raise ValueError("explicit as_of and first_year required")
    if not scenarios or len({s.name for s in scenarios}) != len(scenarios):
        raise ValueError("distinct named scenarios required")
    catalog_hash, _ = snapshot(policies)
    evaluated = []
    for p in sorted(policies, key=lambda x: x.card_id):
        state, reasons = eligibility(profile, p, as_of, allow_fixture)
        values = [utility(p, s, first_year) for s in scenarios] if state is Eligibility.PASS and profile.repayment_safe is True else []
        complete = bool(values) and all(v is not None for v in values)
        worst = min(v.incremental_paise for v in values) if complete else None
        best = max(v.incremental_paise for v in values) if complete else None
        reason = (
            "PUBLIC_CRITERIA_FAIL" if state is Eligibility.FAIL else
            "PUBLIC_CRITERIA_UNKNOWN" if state is Eligibility.UNKNOWN else
            "REPAYMENT_RISK_OR_UNKNOWN" if profile.repayment_safe is not True else
            "COST_OR_UTILITY_UNKNOWN" if not complete else
            "NONPOSITIVE_CONSERVATIVE_VALUE" if worst <= 0 else
            "POSITIVE_CONSERVATIVE_VALUE"
        )
        # Source provenance is metadata, not a statement of bank approval.
        evaluated.append({
            "card_id": p.card_id, "policy_version": p.version,
            "eligibility": state.value, "eligibility_reasons": list(reasons),
            "decision_reason": reason, "worst_incremental_paise": worst,
            "best_incremental_paise": best,
            "scenarios": [{"name": s.name, "utility": vars(v)} for s, v in zip(scenarios, values) if v is not None],
            "evidence": {"source_url": p.evidence.source_url,
                         "document_sha256": p.evidence.document_sha256,
                         "verified_on": p.evidence.verified_on.isoformat(),
                         "fixture": p.evidence.fixture},
        })
    ranked = sorted((r for r in evaluated if r["decision_reason"] == "POSITIVE_CONSERVATIVE_VALUE"),
                    key=lambda r: (-r["worst_incremental_paise"], r["card_id"]))
    return {"status": "RECOMMEND" if ranked else "ABSTAIN",
            "recommended_card_ids": [r["card_id"] for r in ranked],
            "alternative": "NO_NEW_CARD_OR_CURRENT_CARD",
            "as_of": as_of.isoformat(), "catalog_sha256": catalog_hash,
            "evaluation": evaluated, "fixture_mode": allow_fixture,
            "disclaimer": "Public criteria only; no issuer approval guarantee. Scenario estimates are not probability forecasts."}
