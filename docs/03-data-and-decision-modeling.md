# 03 · Data and decision modeling

## Three distinct data paths
| Path | Input | Output | Use |
| --- | --- | --- | --- |
| Directory discovery | Seven fixed official listing URLs | Candidate product URLs with issuer and status | Browse/search only |
| Product observation | Four individual issuer pages | Raw annual-fee text matches, capture date, SHA-256 | Monitoring only |
| Decision terms | Five manually transcribed, dated rule sets | Card-specific formula and documented assumptions | Conditional savings |

The historical CSV contains 20 records; none is independently admitted as a verified real Gold policy. Offline admission checks require source bytes and field-level evidence hashes plus two distinct allowlisted reviewer attestations. This is an integrity contract, not authentication of the reviewers.

## Live discovery implementation
```mermaid
flowchart LR
    L["Allowlisted issuer URLs"] --> H["Parallel HTTP fetch · 7 threads"]
    H --> P["HTMLParser · same-host product links"]
    P --> Q["Normalize paths, exclude nonproducts, deduplicate"]
    Q --> C["Timestamp + source SHA-256 + status"]
    C --> M["Process-local cache · TTL 3600 s"]
    M --> B["React merges saved and live URLs"]
    B --> S["Search and bank filter"]
    C --> A["Scheduled CI capture artifact"]
```
Limits: HTTPS, no redirects, eight-second transport timeout, max 2 MB HTML per page, same-host URL checks, no credentials, max 100 links per issuer. Candidate link extraction is heuristic and cannot prove a product is active. Current snapshot timestamp is 5 Dec 2026. Initial capture: 52 raw links, four removed as non-product pages; 48 retained. Two of five modeled products overlap by canonical URL, giving 51 startup listings. Latest post-merge capture returned 48 links (Axis 13, ICICI 25, HSBC 7, Amex 3); HDFC unavailable, SBI and YES no extracted links. See [run 47515566907](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47515566907). Saved list is bundled, not automatically replaced by scheduled artifacts; new live links merge during browsing. Failed refresh does not hide saved listings. A manual catalog refresh release is needed to update the bundled snapshot.

## Input contract and policy boundaries
Whole rupees per month, non-overlapping categories: Amazon physical shopping, other online, offline, Flipkart, Myntra, Swiggy/Zomato. Strict types, bounds, total <= ₹10 lakh monthly, unknown/optional age and residency, fee limit. Repayment must be full; qualifying spend must be confirmed; unsupported categories are excluded. The calculator refuses after the review window (2026-12-05 to 2027-01-04 UTC inclusive). No automatic update or independent review is claimed. Current model assumes domestic retail, 12 equal statement cycles, full payment and no unmodeled interest/charges. The lower-spend scenario is a user-selected fraction of each category, not a forecast.

## Formula
For card c and scenario s:
```text
gross reward = sum of eligible period rewards, applying each card's caps
usable reward = gross reward × realizable redemption fraction (where relevant)
net = usable reward − first-year fee − estimated tax
incremental = net − existing-card annual net benefit in the same scenario
score = min(incremental_normal, incremental_lower)
```
The live implementation stores intermediate money in integer paise and floors fractional paise. The calculation has no floating-point currency drift, but statement/transaction-level bank rounding may differ. The lower-case score describes two scenarios only, not guaranteed savings. Offline robust utility also supports explicit interest and other costs; these are not modeled as positive revenue in the live calculator.

| Product | Encoded rule (conditional subset) | Fee before tax |
| --- | --- | ---: |
| Amazon Pay ICICI | 5% Prime / 3% non-Prime on modeled Amazon purchases, 1% other; balance usability factor | ₹0 |
| CASHBACK SBI Card | 5% online, 1% offline, separate ₹2,000 statement-cycle caps | ₹999 |
| Axis ACE | 4% eligible food delivery capped ₹500 per month; 1.5% modeled ordinary retail | ₹499 |
| Flipkart Axis Bank | 5% Flipkart and 7.5% Myntra, ₹4,000 per merchant per quarter; 1% modeled ordinary retail | ₹500 |
| Axis Cashback | Progressive online brackets 2%, 5%, 7%; ₹4,000 online cap; 0.75% offline | ₹1,000 |

18% tax on modeled fees. No fee waivers, welcome vouchers, special partner benefits, fuel, utilities, travel, points redemptions or incremental spending incentives. For the exact source URLs and scope see [catalog expansion](research/catalog-expansion.md). These formulas were transcribed during development; they are not independently adjudicated.

## Stage 1 and Stage 2 — precise runtime semantics
1. Request gates: strict schema, valid review window, explicit full repayment and confirmed spend.
2. Calculate all five conditional products to support comparison even when eligibility is unknown.
3. Per-card shortlist gates: residency conflict, age 18–70 where encoded, invitation for Amazon, fee budget. CHECK_BANK is an unknown eligibility state and may appear in the conditional shortlist; it is **not PASS**. No income, credit score, actual underwriting or issuer approval model is in the public path.
4. Only positive minimum incremental savings enter the shortlist. Sort descending; stable tie-break by card ID. The UI displays top three and all calculated cards separately. Browse-only products have no computed score.

This is conceptually a two-stage constrained selection pipeline, not a learned two-stage production model. The offline core is stricter and permits ranked recommendations only on encoded PASS. Keeping the two behaviors explicit prevents overclaiming.
