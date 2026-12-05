# Customer discovery rehearsal — 2026-12-05
Five fictional personas, zero recruited human customers. These are assumed needs and scripted usability walkthroughs, not interviews, observed user behavior or independent customer validation. No real card terms, customer data or approval predictions.

| Journey | Simulated feedback | Implemented change | Expected result |
|---|---|---|---|
| First-time applicant, INR 25k income, unknown credit score | Why is missing score treated like rejection? | Plain-language unknown criteria and next steps, no rank | ABSTAIN; missing score is not a rejection |
| Salaried customer, INR 60k income, INR 40k monthly qualifying grocery spend | Show actual savings, not advertised rates | Per-scenario reward, fee, tax and net breakdown | Fictional 2% card INR 9600/year; fictional capped 5% card INR 6020/year |
| Repayment risk | Why recommend rewards if interest may cost more? | Explicit repayment explanation, no rank | ABSTAIN |
| Existing cardholder | Is another card worth it? | Alternative net value and incremental comparison | ABSTAIN with INR 8000/year alternative in this fictional case |
| Variable spend | What if spending falls or costs are missing? | Scenario range and explicit uncalculated scenario list | 2% card INR 720–2400 scenario range; 5% card unranked due to missing cost |

The customer-facing view delegates entirely to the existing decision core; it cannot independently promote cards or override abstention. The view is an offline presentation contract, not yet wired to FastAPI/React. Monetary values are integer INR paise. Fixture mode is explicit and all demonstration cards are fictional.

## Run
From repository root:
```sh
python -m unittest discover -s tests -p 'test_cardfit_customer_journeys.py' -v
PYTHONPATH=ml-service/src python -m cardfit.customer_journeys --output /tmp/cardfit-customer-journeys/report.json
```
CI executes the journeys and uploads a JSON report. Do not report tests as passed until CI completes.

## Actual customer validation protocol
Recruit consenting adults with distinct needs. Before showing the prototype, ask what happened in their last card comparison, what they found confusing, how they assessed fees/rewards, and whether they considered keeping their current card. Give each a fictional comparison task and ask them to explain their choice and uncertainty in their own words. Record completion, misunderstanding, time and voluntary feedback, with anonymized participant IDs; no PAN, credentials, credit report or actual account details. Keep observed feedback separate from assumptions. Revise based on observed failures and repeat with fresh participants. Five interviews would be discovery only, not proof of product-market fit or statistically generalizable efficacy.

External customer validation remains pending. Previous CI: Python foundation passed; Java and PostgreSQL passed; React npm ci failed due to lockfile missing yaml@2.9.1. Do not bypass npm ci; regenerate lockfile with the supported package manager and verify a clean install before frontend integration.
