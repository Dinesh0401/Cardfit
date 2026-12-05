"""Five scripted fictional customer journeys. Not human feedback or a real-user pilot."""
from dataclasses import replace
from datetime import date
from .catalog import CardPolicy, Evidence, RewardRule
from .decision import Profile, Month, CardCosts, Scenario
from .customer_view import customer_view

AS_OF = date(2026, 12, 5)


def journeys():
    ev = Evidence("https://example.invalid/customer-demo", "c"*64, "fictional",
                  AS_OF, AS_OF, date(2026, 12, 31))
    a = CardPolicy("DEMO-2PCT", "v1", "Fictional issuer", ev, True, True,
                   2000000, 650, 18, (), 0, 0, (RewardRule("grocery", 200, 100000),), 100000)
    b = replace(a, card_id="DEMO-5PCT", annual_fee_paise=100000,
                reward_rules=(RewardRule("grocery", 500, 60000),), shared_monthly_cap_paise=60000)
    policies = (a, b)
    def scenario(name, spend, alt=0, missing=False):
        months = (Month((("grocery", spend),)),)*12
        costs = (CardCosts(a.card_id, 0, 0, 0),) if missing else (
            CardCosts(a.card_id, 0, 0, 0), CardCosts(b.card_id, 0, 0, 18000))
        return Scenario(name, months, costs, alt)
    cases = [
        ("first_card", Profile(2500000, None, 21, "salaried", True),
         (scenario("base", 500000),), "ABSTAIN", ()),
        ("cashback_caps", Profile(6000000, 750, 28, "salaried", True),
         (scenario("base", 4000000),), "RECOMMEND", (a.card_id, b.card_id)),
        ("repayment_risk", Profile(4000000, 700, 32, "salaried", False),
         (scenario("base", 1000000),), "ABSTAIN", ()),
        ("existing_card", Profile(8500000, 780, 35, "salaried", True),
         (scenario("base", 1000000, 800000),), "ABSTAIN", ()),
        ("variable_spend", Profile(5000000, 720, 30, "self-employed", True),
         (scenario("normal", 1000000), scenario("low", 300000, missing=True)),
         "RECOMMEND", (a.card_id,)),
    ]
    for name, profile, scenarios, expected_status, expected_ids in cases:
        view = customer_view(profile, policies, scenarios, AS_OF, first_year=True, allow_fixture=True)
        view["fictional_inputs"] = {
            "income_paise": profile.income_paise, "credit_score": profile.credit_score,
            "age": profile.age, "employment": profile.employment_type,
            "repayment_safe": profile.repayment_safe,
            "spending_scenarios": [{"name": s.name, "annual_qualifying_spend_paise":
                sum(amount for m in s.months for _, amount in m.spending)} for s in scenarios],
        }
        yield name, view, expected_status, expected_ids


def report():
    rows = []
    for name, view, status, ids in journeys():
        if view["status"] != status or tuple(view["recommended_card_ids"]) != ids:
            raise AssertionError(f"journey expectation failed: {name}")
        rows.append({"journey": name, "view": view, "expected_status": status,
                     "expected_ids": list(ids)})
    return {"schema": "fictional-customer-journeys-v1", "actual_human_participants": 0,
            "source": "scripted_scenarios_not_customer_feedback", "journeys": rows}


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    from .catalog import canonical_bytes
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as f:
        f.write(canonical_bytes(result))
    print(f"{len(result['journeys'])} fictional journeys passed; 0 human participants")
