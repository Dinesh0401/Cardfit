"""Customer-readable decision view. No new recommendations or model scoring."""
from .decision import recommend

REASONS = {
    "PUBLIC_CRITERIA_FAIL": ("Public requirements not met", "Check the stated requirement; this is not an issuer rejection."),
    "PUBLIC_CRITERIA_UNKNOWN": ("Eligibility not established", "Check the missing information or issuer evidence before deciding."),
    "REPAYMENT_RISK_OR_UNKNOWN": ("Repayment needs review", "Do not rely on rewards to offset uncertain repayment costs."),
    "COST_OR_UTILITY_UNKNOWN": ("Total cost cannot be established", "Confirm all charges and supported reward terms for every scenario."),
    "NONPOSITIVE_CONSERVATIVE_VALUE": ("No positive conservative benefit", "Compare keeping your current card or not opening another card."),
    "POSITIVE_CONSERVATIVE_VALUE": ("Positive estimated benefit in supplied scenarios", "Review the assumptions and official terms; issuer approval is separate."),
}
DETAILS = {
    "INCOME_UNKNOWN": "Monthly income required by this policy is unknown.",
    "CREDIT_SCORE_UNKNOWN": "Credit score required by this policy is unknown; this is not a rejection.",
    "AGE_UNKNOWN": "Age required by this policy is unknown.",
    "EMPLOYMENT_UNKNOWN": "Employment category required by this policy is unknown.",
    "EVIDENCE_UNUSABLE": "Policy evidence is unavailable, expired, not yet effective or a disallowed fixture.",
    "PUBLIC_RULES_INCOMPLETE": "Published eligibility requirements are incomplete.",
    "ENCODED_PUBLIC_RULES_PASSED_NOT_APPROVAL": "The encoded public requirements pass; the issuer still decides.",
    "EMPLOYMENT_NOT_LISTED": "Employment category does not match the encoded published list.",
}


def _detail(code):
    if code in DETAILS:
        return DETAILS[code]
    if code.endswith("_BELOW_PUBLISHED_MINIMUM"):
        return code.removesuffix("_BELOW_PUBLISHED_MINIMUM").replace("_", " ").capitalize() + " is below the encoded public minimum."
    return "Additional policy information needs review."


def customer_view(profile, policies, scenarios, as_of, *, first_year, allow_fixture=False):
    """Derive only from trusted internal domain inputs, not a submitted result."""
    scenarios = tuple(scenarios)
    decision = recommend(profile, policies, scenarios, as_of,
                         first_year=first_year, allow_fixture=allow_fixture)
    alternatives = {s.name: s.alternative_net_paise for s in scenarios}
    ranked = {card: i+1 for i, card in enumerate(decision["recommended_card_ids"])}
    cards = []
    for row in decision["evaluation"]:
        heading, action = REASONS[row["decision_reason"]]
        breakdowns = []
        for item in row["scenarios"]:
            u = item["utility"]
            breakdowns.append({"scenario": item["name"], **u,
                               "alternative_net_paise": alternatives[item["name"]]})
        missing = [s.name for s in scenarios if s.name not in {b["scenario"] for b in breakdowns}]
        cards.append({"card_id": row["card_id"], "rank": ranked.get(row["card_id"]),
                      "eligibility": row["eligibility"], "heading": heading, "next_step": action,
                      "details": [_detail(c) for c in row["eligibility_reasons"]],
                      "worst_incremental_paise": row["worst_incremental_paise"],
                      "best_incremental_paise": row["best_incremental_paise"],
                      "breakdowns": breakdowns, "not_calculated_scenarios": missing,
                      "evidence": row["evidence"], "policy_version": row["policy_version"]})
    cards.sort(key=lambda c: (c["rank"] is None, c["rank"] or 0, c["card_id"]))
    return {"status": decision["status"], "recommended_card_ids": decision["recommended_card_ids"],
            "summary": ("Compare the estimated benefits and assumptions below."
                        if ranked else "No new card recommendation under the supplied assumptions."),
            "alternatives": [{"scenario": s.name, "net_paise": s.alternative_net_paise} for s in scenarios],
            "cards": cards, "as_of": decision["as_of"], "catalog_sha256": decision["catalog_sha256"],
            "first_year": first_year, "fixture_mode": allow_fixture,
            "notice": "Fictional demonstration; no real issuer recommendation." if allow_fixture else
                      "Estimates depend on supplied assumptions and reviewed terms; no issuer approval guarantee.",
            "currency": "INR", "money_unit": "paise"}
