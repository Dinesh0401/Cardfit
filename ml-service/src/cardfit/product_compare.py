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

class CompareInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    amazon_monthly_inr: int = Field(ge=0, le=1000000)
    other_online_monthly_inr: int = Field(ge=0, le=1000000)
    offline_monthly_inr: int = Field(ge=0, le=1000000)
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
        if self.amazon_monthly_inr+self.other_online_monthly_inr+self.offline_monthly_inr > 1000000:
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
              "assumptions": ["First year only; 12 equal statement cycles in each scenario.",
                  "Only qualifying domestic non-EMI retail purchases; excludes unmodeled or special categories.",
                  "Full payment on time; no cash advances, interest, foreign transactions or other charges in this model.",
                  "SBI fee INR 999 plus assumed 18% tax; no fee waiver counted in first year.",
                  "Amazon balance value discounted by your stated usable percentage; no new Prime subscription cost assumed.",
                  "Unknown Prime status uses the non-Prime rate; additional issuer exclusions and transaction rounding can change results.",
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
    ):
        rows = []
        for label, pct, alternative in (("base", 100, data.current_card_base_inr),
                                        ("lower_spend", data.low_spend_percent, data.current_card_low_inr)):
            a, online, offline = (v*100*pct//100 for v in
                (data.amazon_monthly_inr, data.other_online_monthly_inr, data.offline_monthly_inr))
            if card_id == "amazon-pay-icici":
                # Ordinary qualifying physical Amazon purchases only, other ordinary retail at 1%.
                gross = 12*(_reward(a, 500 if data.prime == "yes" else 300)+_reward(online+offline, 100))
                rewards = gross*data.amazon_balance_use_percent//100
            else:
                # April 1 2026 notice: separate 2000/cycle caps, 4000 aggregate.
                gross = 12*(min(_reward(a+online, 500), 200000)+min(_reward(offline, 100), 200000))
                rewards = gross
            net = rewards-fee-tax
            rows.append({"scenario": label, "gross_rewards_paise": gross, "usable_rewards_paise": rewards,
                         "fees_paise": fee, "tax_paise": tax, "net_paise": net,
                         "alternative_net_paise": alternative*100, "incremental_paise": net-alternative*100})
        result["cards"].append({"card_id":card_id,"name":name,"eligibility":eligibility,
            "scenarios":rows,"worst_incremental_paise":min(r["incremental_paise"] for r in rows),
            "best_incremental_paise":max(r["incremental_paise"] for r in rows),"sources":sources})
    # Do not present an unavailable invitation as a recommendation. No issuer is approved.
    comparable = [c for c in result["cards"] if c["worst_incremental_paise"] > 0 and
                  (c["card_id"] != "amazon-pay-icici" or data.amazon_invite == "yes")]
    if comparable:
        result["highest_modeled_value_card_id"] = max(comparable, key=lambda c:(c["worst_incremental_paise"],c["card_id"]))["card_id"]
    return result
