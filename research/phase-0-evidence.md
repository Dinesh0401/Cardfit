# Phase 0 evidence review and decision record
Date: 2026-12-04. Status: research protocol accepted for engineering exploration; novelty and market need not established.

## Search protocol and evidence
Targeted web searches: "credit card recommendation personalized reward optimization consumer spending eligibility uncertainty research credit card recommender"; "credit card recommendation system consumer net benefit spending rewards research card selection"; "India personalized credit card recommendation calculator spending eligibility card insider technofino card comparison tools"; "selective prediction risk coverage Geifman El Yaniv recommendation biased feedback Joachims"; "Unbiased Learning to Rank with Biased Feedback Joachims Swaminathan Schnabel 2017"; "RBI credit card debit card issuance conduct directions commercial banks 2026 credit card".
Include directly relevant scholarly work, official central-bank sources and competitor feature descriptions; exclude unrelated credit default prediction and generic promotional claims. This is a targeted scoping review, not exhaustive systematic review or a novelty proof. No competitor black-box tests performed.

| Evidence | Implication |
|---|---|
| RBA, Consumer Credit Card Choice: Costs, Benefits and Behavioural Biases (2018), https://www.rba.gov.au/publications/rdp/2018/2018-11/full.html | Net monetary utility and behavioral misestimation are established research, not novel. Australian evidence cannot establish Indian outcomes. |
| Agarwal et al., Who Pays for Your Rewards? (2023), https://www.imf.org/en/publications/wp/issues/2023/03/10/who-pays-for-your-rewards-redistribution-of-the-credit-card-market-530801 | Reward incentives may increase spending and unpaid balances; hold spending fixed for comparisons and stress test repayment. |
| Joachims et al. (2017), https://doi.org/10.1145/3018661.3018699 | Click feedback is biased by presentation; no suitability label inference from clicks. |
| El-Yaniv and Wiener (2010), https://jmlr.csail.mit.edu/papers/v11/el-yaniv10a.html | Risk/coverage is a known evaluation framework. |
| Geifman and El-Yaniv (2019), https://proceedings.mlr.press/v97/geifman19a.html | Reject-option methods are known; compare calibrated score threshold with robust scenario abstention, without claiming transfer of guarantees. |
| RBI commercial-bank directions, https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13155 | Distinguish public screening from issuer decisions; not a legal compliance certification. |

## Competitor overlap (public feature descriptions)
- Card Maven https://cardmaven.in/credit-card-rewards-calculator/ : spend-based rewards, caps, milestones, fees and forex.
- CardAdvisor https://cardadvisor.in/ : personalized ranking, eligibility, annual rupee estimates, explanations, change tracking.
- CardMetric https://cardmetric.in/ : sourced terms and verification dates, caps, exclusions and explicit assumptions.
- CredoNomics https://www.credonomics.in/tools/credit-card-finder : scenario comparisons including caps, waivers and spending patterns.
The existence of these features rules out claiming novelty for calculators, source citations, eligibility or basic personalization alone. Absence of advertised abstention is not proof a competitor lacks it.

## Narrow contribution and falsification
Research question: under controlled shifts in public issuer terms and missing profile data, does version-aware robust utility plus explicit abstention improve unsafe-output risk at matched coverage relative to transparent deterministic and selective-score baselines?
Factorial ablation: policy gate on/off; freshness on/off; scenario robust score vs point estimate; abstention vs always rank. Freeze independent oracle cases before evaluation and include no-card/current-card. Report paired regret, coverage, unsafe outputs and subgroup denominators. Compare risk at matched coverage, not by suppressing difficult cases. Define unsafe output as unconditional recommendation with failed/unknown required evidence or negative incremental utility under adjudicated scenario. Count unavailable oracle cases separately. Do not assume worst-case bounds represent real probabilities. Keep scenario set and abstention loss explicit. Preference ML is secondary and must beat the deterministic baseline on independent labels at bounded regret; null results accepted.

Phase 0 disposition: scope, hypotheses, math and scoping evidence documented; systematic novelty search, real user interviews, independent oracle labels and external review remain open. Proceed with engineering foundation only; no claim of research novelty or product-market fit.
