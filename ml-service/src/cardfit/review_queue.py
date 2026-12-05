"""Generate a review worklist, not an approval mechanism."""
import argparse
import json
from pathlib import Path
from .catalog import canonical_bytes
from .ingestion import ingest_legacy_csv

REQUIRED_CHECKS = (
    "current_product_availability", "official_issuer_document_and_hash",
    "effective_and_expiry_dates", "public_eligibility_and_unknowns",
    "joining_and_recurring_fees_and_taxes", "reward_rates_categories_caps_exclusions",
    "waivers_milestones_redemption_and_rounding", "interest_and_other_charges",
    "independent_reference_calculation", "independent_reviewer_signoff"
)


def build_queue(raw):
    bronze, silver = ingest_legacy_csv(raw)
    rows = json.loads(silver)["rows"]
    return {"schema": "issuer-review-queue-v1", "bronze": bronze,
            "approval_count": 0,
            "items": [{"card_id": r["card_id"], "issuer": r["raw"]["issuer"],
                       "historical_source_url": r["raw"]["source_url"],
                       "historical_verification_date": r["raw"]["last_verified"],
                       "status": "UNVERIFIED", "checks": {k: "PENDING" for k in REQUIRED_CHECKS}}
                      for r in rows]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    queue = build_queue(args.source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as f:
        f.write(canonical_bytes(queue))
    print(f"Review queue: {len(queue['items'])} unverified rows; 0 approved")


if __name__ == "__main__":
    main()
