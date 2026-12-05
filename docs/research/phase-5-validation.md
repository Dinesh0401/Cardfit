# Phase 5 scientific validation protocol
Status: engineering validation only; no independent human reviewer or production approval.

## Observed Phase 4 evidence (CI run 47349982190)
All configured tests passed (23 V2 domain and experiment tests in the domain step). Three seed runs selected logistic regression. Locked test groups: 32 per seed.
| Seed | Champion top-1 positive rate | Challenger | Paired delta | Raw Brier | Calibrated Brier |
|---|---:|---:|---:|---:|---:|
| 42 | .59375 | .81250 | .21875 | .211007 | .211655 |
| 43 | .56250 | .84375 | .28125 | .223157 | .227466 |
| 44 | .81250 | .59375 | -.21875 | .249378 | .244530 |
Mean paired improvement 9.375 percentage points; one seed negative. All three observed max regret 10000 paise, zero violations. Calibration worsens Brier in two of three runs. These simulated outcomes do not justify promotion. Do not tune against these held-out results.

## Phase 5 protocol
Freeze Phase 4 training and selection. Fresh fictional seeds 45–47, 160 groups each, 32 locked test participants per seed. Report paired participant bootstrap 95% percentile intervals (5000 resamples), not independent row-level CIs. Compare raw and calibrated Brier with constant training prevalence and report group-level calibration Brier deltas. Report calibration bin counts, mean score, observed rate; empty bins explicit. Tolerance sensitivity 0/5000/10000 paise, not a validation-selected deployment threshold. These are exploratory repeated synthetic tests, not confirmatory external results. No pooled significance or claims of independent human preference. All synthetic preference participants have positive eligible candidates; no coverage inference from them.

Separately run 20 manually authored fictional reference scenarios with expected decision and exact worst-case paise. Includes caps, fees, unknown profiles, stale/future evidence, changing thresholds/fees, unknown cost, stress interest, unsafe repayment, better/equal alternative. These engineering oracles are internal and not independent issuer tests. Compare full method to isolated no-freshness, no-public-screen, and point-estimate controls. Controls are intentionally unsafe offline only; measure unsafe recommendations, coverage, conditional risk, and matched coverage at common selected count with ranking by worst-case utility. This artificial test composition cannot estimate prevalence or real-world risk. Failure slices are diagnostic; no demographic fairness conclusion. Full method must match all authored expected outcomes.

## External validation still required
- Generate issuer review queue from original CSV; every row remains unverified. Independent reviewer must retrieve official terms, hash actual documents, validate dates, each supported rule, cost and arithmetic. Unsupported structures remain unapproved; do not invent caps or eligibility. Queue is not an approval certificate.
- Preregister independent reference cases and collect consented human preference labels; use grouped/time-aware heldout data with adequate sample size. Do not collect PAN, credentials or real card/account identifiers.
- Evaluate matched-coverage risk, utility regret, user comprehension and calibration using independently adjudicated labels and real policy shifts. Investigate coverage and error slices with denominators; avoid fairness claims without adequate group data.
- Promotion blocked until all scientific gates and external evidence are met; deterministic champion remains an offline core, not a production service. No approval prediction.
- Phase 6 API/Java/React integration and security gates still pending. Reviewer roles simulated; no human independent review has occurred.
