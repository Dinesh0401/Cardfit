"""Bounded real-product comparison from explicitly transcribed public terms.
Not an approved policy, underwriting model, live term feed, or recommendation.
Only qualifying domestic retail purchases; first year, full repayment.
"""
from datetime import date, datetime, timezone
from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Literal

REVIEWED_ON = date(2026, 12, 5)
REVIEW_BY = date(2027, 1, 4)
ICICI_URL = "https://www.icici.bank.in/personal-banking/cards/credit-card/amazon-pay-credit-card/faqs"
SBI_NOTICE = "https://www.sbicard.com/sbi-card-en/assets/docs/pdf/cashback-revised.pdf"
SBI_FEES = "https://www.sbicard.com/en/most-important-terms-and-conditions.page"
ACE_URL = "https://www.axis.bank.in/cards/credit-card/axis-bank-ace-credit-card"
FLIPKART_URL = "https://www.axis.bank.in/cards/credit-card/flipkart-axisbank-credit-card"
AXIS_CASHBACK_URL = "https://www.axis.bank.in/cards/credit-card/cashback-credit-card"

class CompareInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    amazon_monthly_inr: int = Field(ge=0, le=1000000)
    other_online_monthly_inr: int = Field(ge=0, le=1000000)
    offline_monthly_inr: int = Field(ge=0, le=1000000)
    flipkart_monthly_inr: int = Field(default=0, ge=0, le=1000000)
    myntra_monthly_inr: int = Field(default=0, ge=0, le=1000000)
    food_delivery_monthly_inr: int = Field(default=0, ge=0, le=1000000)
    age: int | None = Field(default=None, ge=18, le=100)
    resident_india: Literal["yes", "no", "unknown"] = "unknown"
    max_first_year_fee_inr: int | None = Field(default=None, ge=0, le=1000000)
    low_spend_percent: int = Field(ge=0, le=100)
    prime: Literal["yes", "no", "unknown"]
    amazon_invite: Literal["yes", "no", "unknown"]
    amazon_balance_use_percent: int = Field(ge=0, le=100)
    repayment: Literal["full", "not_full", "unknown"]
    current_card_base_inr: int = Field(ge=-1000000, le=1000000)
    current_card_low_inr: int = Field(ge=-1000000, le=1000000)
    qualifying_spend_confirmed: bool
    @model_validator(mode="after")
    def total_limit(self):
        if sum((self.amazon_monthly_inr,self.other_online_monthly_inr,self.offline_monthly_inr,self.flipkart_monthly_inr,self.myntra_monthly_inr,self.food_delivery_monthly_inr)) > 1000000:
            raise ValueError("combined monthly spending exceeds supported limit")
        return self

def _reward(spend, bps):
    return spend*bps//10000

def compare(data: CompareInput, as_of=None):
    today = as_of if as_of is not None else datetime.now(timezone.utc).date()
    result = {"schema": "conditional-product-comparison-v1", "terms_reviewed_on": REVIEWED_ON.isoformat(),
              "review_by": REVIEW_BY.isoformat(), "as_of": today.isoformat(),
              "status": "CONDITIONAL_COMPARISON", "real_card_recommendations": False,
              "currency": "INR", "money_unit": "paise", "cards": [], "highest_modeled_value_card_id": None,
              "modeled_card_count": 5, "shortlist": [],
              "assumptions": ["First year only; 12 equal statement cycles in each scenario.",
                  "Only qualifying domestic non-EMI retail purchases; excludes unmodeled or special categories.",
                  "Full payment on time; no cash advances, interest, foreign transactions or other charges in this model.",
                  "SBI fee INR 999 plus assumed 18% tax; no fee waiver counted in first year.",
                  "Amazon balance value discounted by your stated usable percentage; no new Prime subscription cost assumed.",
                  "Unknown Prime status uses the non-Prime rate; additional issuer exclusions and transaction rounding can change results.",
                  "Axis ACE: 1.5% ordinary retail and 4% eligible Swiggy/Zomato deliveries with the accelerated cashback cap; utilities not modeled.",
                  "Flipkart Axis: quarterly caps per merchant; 1% ordinary eligible retail; preferred merchant bonus, travel and welcome offers excluded.",
                  "Axis Cashback: progressive online tiers, INR 4000 monthly online cap, 0.75% offline; first-year joining fees charged in full.",
                  "Public terms manually transcribed on the review date, not automatically updated or independently approved."],
              "notice": "Conditional estimates only. No bank approval, personalized financial advice or guaranteed savings."}
    if not REVIEWED_ON <= today <= REVIEW_BY:
        result["status"] = "TERMS_REVIEW_REQUIRED"
        return result
    if data.repayment != "full":
        result["status"] = "REPAYMENT_UNCERTAIN"
        return result
    if not data.qualifying_spend_confirmed:
        result["status"] = "QUALIFYING_SPEND_UNKNOWN"
        return result
    for card_id, name, fee, tax, eligibility, sources in (
        ("amazon-pay-icici", "Amazon Pay ICICI", 0, 0,
         {"yes":"Invitation reported; issuer approval unknown", "no":"Invitation not available; comparison only", "unknown":"Invitation unknown; comparison only"}[data.amazon_invite],
         [ICICI_URL]),
        ("cashback-sbi", "CASHBACK SBI Card", 99900, 17982,
         "Issuer eligibility and approval unknown", [SBI_NOTICE, SBI_FEES]),
        ("axis-ace", "Axis Bank ACE", 49900, 8982, "Check bank eligibility", [ACE_URL]),
        ("axis-flipkart", "Flipkart Axis Bank", 50000, 9000, "Age 18–70 and Indian residency are indicative requirements", [FLIPKART_URL]),
        ("axis-cashback", "Axis Bank Cashback", 100000, 18000, "Age 18–70 and Indian residency are indicative requirements", [AXIS_CASHBACK_URL]),
    ):
        rows = []
        for label, pct, alternative in (("base", 100, data.current_card_base_inr),
                                        ("lower_spend", data.low_spend_percent, data.current_card_low_inr)):
            a, online, offline, flipkart, myntra, food = (v*100*pct//100 for v in
                (data.amazon_monthly_inr, data.other_online_monthly_inr, data.offline_monthly_inr,
                 data.flipkart_monthly_inr, data.myntra_monthly_inr, data.food_delivery_monthly_inr))
            web = a+online+flipkart+myntra+food
            if card_id == "amazon-pay-icici":
                # Ordinary qualifying physical Amazon purchases only, other ordinary retail at 1%.
                gross = 12*(_reward(a, 500 if data.prime == "yes" else 300)+_reward(online+offline+flipkart+myntra+food, 100))
                rewards = gross*data.amazon_balance_use_percent//100
            elif card_id == "cashback-sbi":
                # April 1 2026 notice: separate 2000/cycle caps, 4000 aggregate.
                gross = 12*(min(_reward(web, 500), 200000)+min(_reward(offline, 100), 200000))
                rewards = gross
            elif card_id == "axis-ace":
                gross = 12*(_reward(web-food+offline,150)+min(_reward(food,400),50000))
                rewards = gross
            elif card_id == "axis-flipkart":
                gross = 4*(min(_reward(flipkart*3,500),400000)+min(_reward(myntra*3,750),400000))
                gross += 12*_reward(a+online+food+offline,100)
                rewards = gross
            else:
                # Progressive brackets, not a retroactive rate on all spending.
                tier = (_reward(min(web,500000),200)+_reward(min(max(web-500000,0),3500000),500)
                        +_reward(max(web-4000000,0),700))
                gross = 12*(min(tier,400000)+_reward(offline,75))
                rewards = gross
            net = rewards-fee-tax
            rows.append({"scenario": label, "gross_rewards_paise": gross, "usable_rewards_paise": rewards,
                         "fees_paise": fee, "tax_paise": tax, "net_paise": net,
                         "alternative_net_paise": alternative*100, "incremental_paise": net-alternative*100})
        gate = "CHECK_BANK"
        if data.resident_india == "no":
            gate = "NOT_MATCH"
        if card_id == "amazon-pay-icici" and data.amazon_invite != "yes":
            gate = "CHECK_INVITATION"
        if card_id in ("axis-flipkart","axis-cashback"):
            if data.resident_india == "no" or (data.age is not None and data.age > 70):
                gate = "NOT_MATCH"
            elif data.age is not None and data.resident_india == "yes":
                gate = "PUBLISHED_CRITERIA_MATCH"
            else:
                gate = "CHECK_AGE_RESIDENCY"
        if data.resident_india == "no":
            gate = "NOT_MATCH"
        within_budget = data.max_first_year_fee_inr is None or fee+tax <= data.max_first_year_fee_inr*100
        worst = min(r["incremental_paise"] for r in rows)
        reasons = []
        if data.resident_india == "no":
            reasons.append("RESIDENCY_MISMATCH")
        if card_id == "amazon-pay-icici" and data.amazon_invite != "yes":
            reasons.append("INVITATION_UNCONFIRMED")
        if card_id in ("axis-flipkart", "axis-cashback"):
            if data.age is not None and data.age > 70:
                reasons.append("AGE_OUTSIDE_LISTED_RANGE")
            elif data.age is None or data.resident_india == "unknown":
                reasons.append("AGE_OR_RESIDENCY_UNCONFIRMED")
        if not within_budget:
            reasons.append("FEE_BUDGET_EXCEEDED")
        if worst <= 0:
            reasons.append("NO_POSITIVE_CONSERVATIVE_VALUE")
        result["cards"].append({"card_id":card_id,"name":name,"eligibility":eligibility,
            "shortlist_exclusion_reasons": reasons,
            "eligibility_status":gate,"within_fee_budget":within_budget,
            "scenarios":rows,"worst_incremental_paise":min(r["incremental_paise"] for r in rows),
            "best_incremental_paise":max(r["incremental_paise"] for r in rows),"sources":sources})
    # Do not present an unavailable invitation as a recommendation. No issuer is approved.
    comparable = [c for c in result["cards"] if c["worst_incremental_paise"] > 0 and
                  c["within_fee_budget"] and c["eligibility_status"] in ("CHECK_BANK","PUBLISHED_CRITERIA_MATCH")]
    comparable.sort(key=lambda c:(-c["worst_incremental_paise"],c["card_id"]))
    result["shortlist"] = [c["card_id"] for c in comparable]
    ranks = {card_id: i+1 for i, card_id in enumerate(result["shortlist"])}
    for c in result["cards"]:
        c["shortlist_rank"] = ranks.get(c["card_id"])
        if (c["shortlist_rank"] is not None) != (not c["shortlist_exclusion_reasons"]):
            raise AssertionError("shortlist explanation disagrees with ranking")
    if comparable:
        result["highest_modeled_value_card_id"] = comparable[0]["card_id"]
    return result
