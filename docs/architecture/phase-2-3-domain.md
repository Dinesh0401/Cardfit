# V2 catalog and decision core: Phase 2–3
Status: offline engineering implementation; no issuer verification or production release.

## Design review
Five role-based perspectives: research (incremental utility over preference scores), data (versioned reviewed terms), algorithms (integer paise and explicit scenarios), validation (fail/unknown and abstention), systems (pure domain, no API/DB/LLM dependencies). No independent human signoff.

## Data flow
Bronze: original CSV bytes and SHA-256; Silver: quarantined rows with original source metadata; Gold: canonical content-addressed snapshots of explicitly reviewed structured policies. A reviewer must validate all terms against the original document, record its hash, verification/effective/expiration dates, and coverage flags. The code checks contract shape and dates; it does not authenticate a reviewer, download/verify source documents or prove their claims. Fixture policies are blocked by default. Historical catalog rows (20) are not approved; no live Gold catalog has been published.

Run from root:
```sh
PYTHONPATH=ml-service/src python -m cardfit.ingestion ml-service/data/raw/credit_cards.csv /tmp/cardfit-catalog
python -m unittest discover -s tests -p 'test_cardfit_*.py' -v
```

## Decision flow
1. Evaluate verified, fresh, encoded public eligibility predicates: PASS/FAIL/UNKNOWN.
2. Require explicit safe repayment assumption and complete supported utility terms and costs for every scenario.
3. For each of twelve months, compute cashback in integer paise, floor fractional paise, apply category cap then shared cap. Sum rewards, subtract joining (first year), recurring annual fee, scenario tax/interest/other charges. Subtract explicit no-new-card/current-card alternative.
4. Rank positive worst-case incremental values; ties by stable card ID. Abstain otherwise. Return all reasons, evidence reference and scenario breakdown. No ML/RAG influence; no approval claim.

Supported subset: disjoint cashback categories, monthly caps, explicit fixed fees. Unsupported milestone, waiver, merchant-specific, redemption, transaction-level rounding, billing-cycle, revolving-interest and tax rules require manual scenario modeling or utility_complete=False. The caller must supply consistent category mapping, cost assumptions and alternative; they are not validated issuer facts or probability forecasts. Worst-case is relative to enumerated scenarios, not a universal guarantee.

## Acceptance and remaining work
Tests cover snapshot roundtrip and tampering, duplicate/overlap rejection, freshness, fixture gating, quarantine, invalid contracts, eligibility precedence, arithmetic, missing costs, repayment risk, abstention, alternative, deterministic ordering and non-bypass. CI must pass before acceptance. Next: independent issuer document review with field-level provenance and actual verified policies; stronger policy/version access controls, point-in-time dataset manifests, audited independent oracle cases, conditional comparison UI and API integration. Existing legacy API is unchanged; new core is not serving users.
