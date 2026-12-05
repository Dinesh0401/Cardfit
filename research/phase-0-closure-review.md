# Phase 0 applied-ML closure review — 2026-12-05
Status: engineering research specification frozen for the next external study; novelty, independent labels and product-market fit remain unestablished.

## Updated related-work evidence
Targeted search on 2026-12-05: "credit card choice consumer costs benefits behavioural biases RBA 2018 credit card recommendation robust optimization selective prediction recommender abstention"; "robust recommendation systems uncertainty selective recommendation abstention risk coverage recommender systems literature". Included issuer pages and scholarly articles directly related to recommendation reliability or consumer value. This supplements the prior scoping search, not a systematic database review.
- RBA 2018, Consumer Credit Card Choice: Costs, Benefits and Behavioural Biases, https://www.rba.gov.au/publications/rdp/2018/2018-11/full.html : prior work explicitly models net financial benefit and repayment misestimation.
- Angelopoulos et al. 2023, Recommendation Systems with Distribution-Free Reliability Guarantees, https://proceedings.mlr.press/v204/angelopoulos23a.html : calibrated multi-objective recommendation reliability is existing work. Our enumerated worst-case utility rule does not inherit their guarantees.
- Robust Recommender System: A Survey and Future Directions, https://arxiv.org/abs/2309.02057 : robustness, privacy, fairness and accuracy interact; robustness by itself is not novel.
- Prior credit-card comparison tools already offer personalized reward calculations and sourced terms; see phase-0-evidence.md.

## Frozen primary question for next independent study
For a fixed comparison set and identical spending scenarios, does evidence-aware screening and selective robust utility reduce unsuitable unconditional outputs at matched recommendation coverage relative to point-estimate utility with public screening? Preference learning is secondary. We claim an applied comparative investigation, not a novel algorithm, bank approval, safety guarantee or patentability.

Primary endpoint: difference in unsafe unconditional output rate among equally many recommendations; report unconditional unsafe count / all cases and coverage separately. Unsafe is a failed/unknown mandatory published criterion, unsupported material term, or nonpositive independently adjudicated incremental value. Unknown oracle labels are excluded with counts and reasons, not treated as safe. Use participant-level pairs; if comparing thresholds, select on validation only and lock before test; report exact counts and CIs. Secondary endpoints: realized preference on blinded fictional cases, monetary regret against the adjudicated best supported alternative, comprehension, latency. Predeclare abstention costs and utility tolerances before data collection. Multiple secondary comparisons exploratory. Keep the policy-shift and participant holdout disjoint from development.

## External study package
Recruit 20–30 adults for discovery (not a statistically powered efficacy study). Ask about the last card comparison, unexpected fee/condition, alternative, comparison time, and how they interpret uncertainty. No account identifiers, PAN, real credit reports or transaction logs. Record only consented, anonymized notes. For the efficacy study, independently adjudicate fictional scenarios with two reviewers and resolve disagreements before freezing labels; use a pilot to estimate discordant pairs, choose meaningful effect and power, then set sample size before final test. Publish null results and missing data. No participant labels or reviewer approvals have been collected.

## Phase exit
Engineering specification, mathematical assumptions, preliminary related-work and evaluation protocol documented. Systematic search and independent study remain external blockers, so Phase 0 is not scientifically closed. No novelty claim. The five review roles are simulated; no independent human approval.
