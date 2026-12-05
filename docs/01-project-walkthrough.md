# 01 · Project walkthrough

## Problem and motivation
Advertised cashback rates do not reveal actual financial value. A capped 5% card can earn less than an uncapped 2% card. Fees, redemption restrictions, existing-card rewards and spending changes can reverse the apparent ranking. A bank's publicly listed requirements do not establish approval. CardFit targets Indian consumers comparing cards without requesting identity, card numbers or bank access.

## How the project evolved
| Phase | What was built | Why |
| --- | --- | --- |
| V1 | React, Java gateway, Python ranking and RAG prototype, historical CSV | Explore a two-stage recommendation idea |
| Foundation | Audit missing artifacts, seeded dataset, stable feature transforms, grouped splits, reference metrics | Make the ML experiments reproducible and remove batch-dependent scaling |
| Data and domain | Bronze/Silver/Gold contracts, evidence timestamps, integer-paise calculations, explicit UNKNOWN, PASS and FAIL | Prevent missing/stale data becoming confident decisions |
| ML research | Deterministic champion, bounded learned challenger, calibrated logistic and histogram GBDT candidates | Test whether learning adds preference value without exceeding utility regret |
| Validation | Internal reference cases, ablations, grouped bootstrap, locked seeds | Expose failure modes, including negative results |
| Deployment | FastAPI runtime, React examples, public source monitor, Docker, Render | Turn the offline work into a usable hosted service |
| Customer workflow | User-entered spending, actual card-specific calculators, fees, repayment and existing-card comparison | Replace fixed fictional examples with individual calculations |
| Catalog expansion | Five supported products, searchable saved/live catalog, shortlist, any-two calculated-card comparison | Expand discovery while keeping unmodeled terms out of ranking |
| Repository consolidation | Complete main branch, aligned develop, automated tests | Make source accessible and preserve deployment compatibility |

## Actual current product
Live application: https://cardfit-ai.onrender.com. The customer submits monthly eligible shopping in six non-overlapping categories; age/residency and fee budget are optional. Prime status, invitation, full repayment, alternative-card savings and lower-spend percentage affect the result. The API computes five modeled cards, and the UI shows up to three shortlisted options, a pair comparison and detailed breakdowns. Browse cards is separate: 51 initial distinct URLs after combining the normalized saved list and five modeled products. Additional links may appear after live refresh; a URL count is not an authoritative market count.

## Worked example from the user-provided deployed output
The original spending inputs are not included in the copied page, so only the visible output arithmetic can be reconciled. It is not a new independent issuer verification.

| Card | Gross yearly rewards | Fee incl. estimated tax | Normal net | Lower-spend net |
| --- | ---: | ---: | ---: | ---: |
| CASHBACK SBI Card | ₹7,800 | ₹1,178.82 | ₹6,621.18 | ₹4,281.18 |
| Axis Bank Cashback | ₹5,700 | ₹1,180 | ₹4,520 | ₹2,270 |
| Axis Bank ACE | ₹3,780 | ₹588.82 | ₹3,191.18 | ₹2,057.18 |
| Amazon Pay ICICI | ₹2,760 | ₹0 | ₹2,760 | ₹1,932 |
| Flipkart Axis Bank | ₹2,520 | ₹590 | ₹1,930 | ₹1,174 |

SBI fee = 999 + 179.82; normal net = 7800 - 1178.82 = 6621.18. Lower spend = 70% in the displayed scenario; gross 5460 minus fixed fee = 4281.18. The existing alternative is zero in the displayed output. Axis Cashback's progressive tiers mean the 70% result cannot be obtained by simply scaling its normal net. For shortlist ordering, SBI and ACE have positive conservative values and pass the implemented shortlist gates. Amazon invitation is not established; Flipkart and Axis Cashback need age/residency. These results are conditional, not bank-approved eligibility. 

## Why not just rank by a trained classifier?
A label predicting preference is not a monetary payoff. Rule-based calculations are inspectable and deterministic; a model should be promoted only after evidence that it improves actual preferences without bypassing constraints. The research challenger remained offline. This is a deliberate engineering decision, not a claim that the deployed service runs a trained model.

## Scope and limitations
Five card-specific models cover qualifying retail purchases; other products are browse-only. No live structured-policy feed, complete India-wide catalog, private underwriting, credit report, automated application, real preference labels, human interviews, or production financial validation. See [review](05-engineering-review.md) for priorities.
