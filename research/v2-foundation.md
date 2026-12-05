# V2 research foundation
Status: draft for review, 2026-12-04. Baseline: ea80b57f85de8ba4cd0d232942652726def09bac.

## Problem and first principles
Indian consumers comparing credit cards face conditional reward rules, fees, incomplete public eligibility criteria and uncertain spending/repayment. A preference score is not a measure of monetary benefit; public eligibility is not issuer approval. Target first/second-card consumers, with no-card/current-card as explicit alternatives. No credit issuance, loan underwriting, approval prediction, automated application, scraping of private information, or guaranteed savings. Start with manually verified public issuer terms. User need and novelty are unvalidated.

Counterexamples: a 5% reward capped at INR 600/month yields INR 7200/year even on INR 100000 eligible monthly spend; a no-fee 2% card yields INR 24000 under the same simplified assumptions. Interest can reverse both rankings. An undisclosed issuer condition cannot be turned into a pass. A stale policy cannot be used for a definitive recommendation. Missing employment or credit history is unknown, not zero. Existing-card benefits can dominate a new card.

## Related work and competitive baseline
- Paisabazaar comparison and eligibility guidance: https://www.paisabazaar.com/credit-card/compare-credit-cards/ and https://www.paisabazaar.com/credit-card/eligibility/ .
- Card Maven already computes rewards, caps, milestones, fees and forex markup: https://cardmaven.in/credit-card-rewards-calculator/ . A calculator alone is not novel.
- Joachims et al., Unbiased Learning-to-Rank with Biased Feedback: https://ijcai.org/proceedings/2018/738 . Clicks are exposure/position-biased; they are not suitability labels.
- Geifman and El-Yaniv, SelectiveNet: https://proceedings.mlr.press/v97/geifman19a.html . Risk/coverage motivates reject-option evaluation; no assumption its results transfer here.
- RBI commercial bank card directions: https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13155 . Issuer decision-making and public terms constrain scope; obtain qualified regulatory review before deployment.
- YC essential startup advice: https://www.ycombinator.com/library/4D-yc-s-essential-startup-advice . Interview users before scaling.
- Google Rules of ML: https://developers.google.com/machine-learning/guides/rules-of-ml/ . Maintain training-serving parity.
- Hexagonal architecture: https://alistair.cockburn.us/hexagonal-architecture/ . Domain ports isolate business rules.

Candidate research gap (not a proven literature gap): joint evaluation of evidence freshness, policy screening, robust consumer utility, and selective recommendations versus deterministic utility on independent scenarios. Conduct broader systematic search with inclusion/exclusion criteria and record search strings and dates before novelty claims. Avoid claiming state of the art.

## Formal specification
For customer profile u, card c and as-of time t, use three-valued predicates on versioned evidence: FAIL if a verified required predicate fails; UNKNOWN if no fail but any required predicate/evidence is missing, stale or ambiguous; PASS only for explicitly encoded, verified public criteria. Private issuer approval remains unknown regardless. Unknown candidates can be displayed conditionally, never as unconditional passes. Policy validity and freshness are distinct, with policy-specific TTLs; never infer undisclosed thresholds.

For a 12-month scenario s, V(u,c,s) = redeemable rewards + realizable benefits - fees - tax - interest - other charges. Include joining vs recurring costs, refunds, thresholds, exclusions, caps, redemption valuation and payment timing; use integer paise/Decimal and explicit rounding. Avoid double counting, bonus-driven overspending, assuming fee waiver, or counting unavailable benefits. Calculate incremental value relative to no-card/current-card alternative under identical spend and repayment assumptions. Unknown critical terms yield incomplete estimates, not zero costs. Default scenario analysis uses explicit plausible bounds, not invented probabilities. Conservative decision score is min over declared plausible scenarios of incremental utility; report scenario range, not statistical confidence interval. If defensible scenario probabilities become available, compare mean minus risk penalty as an ablation. Recommend only verified passes with positive conservative incremental value, absent unresolved material evidence or affordability flags. Return conditional comparison or abstention otherwise. Ties use stable IDs. Keep preference learning separate from monetary score; it may reorder only within a validated utility tolerance and cannot bypass policy gates. RAG never changes ranking; render material claims from structured facts with sources and as-of dates.

## Hypotheses and experiments
H1: encoded policy violation rate lower than unconstrained ranker.
H2: deterministic net-value baseline reduces independently adjudicated regret vs preference-only baseline.
H3: reject option improves unsuitable-output risk at matched coverage relative to naive confidence thresholds.
H4: versioned evidence reduces unsupported/outdated material claims versus unversioned catalog.
H5: learned preference ranking improves blinded user preference at bounded incremental utility regret vs deterministic baseline. Null results are acceptable; no ML promotion if no added value.

Baselines: popularity, existing heuristic, deterministic utility, logistic classifier, GBDT, group-aware ranking. Compare candidate sets consistently and report full pipeline and eligible-only metrics separately. Build a locked oracle suite using independent worked examples; synthetic simulator is stress testing only. Group split by participant, temporal holdout for policy changes, fit preprocessors on training only, validation for selection/calibration, final test once. Pre-register seeds, data hashes, target, metrics, thresholds and sample size rationale. Bootstrap paired differences by participant (95% intervals); report subgroup denominators and coverage, no-positive users separately; no unobserved clicks-as-negatives. Logged propensity correction only with credible exposure probabilities and support. No actual user labels or approval outcomes exist yet.

## Proposed gates (not achieved)
Zero encoded policy violations and unsupported critical claims in a defined audited suite; 100% reference arithmetic cases; exact feature parity and deterministic replay; report risk-coverage curves including conditional and abstain states; compare regret over all cases with a pre-specified abstention cost and matched coverage; paired bootstrap lower bound above zero for primary improvement before challenger promotion, with safety non-regression; measure subgroup coverage/regret with uncertainty, no claims for undersized groups. Initial pilot comprehension target 85%, p95 structured inference under 500ms on documented hardware/load; these provisional thresholds must be frozen before final evaluation. No bank approval or regulatory compliance guarantees.

## Customer discovery
Recruit 20-30 consenting adults considering a first/second card; ask about last comparison, actual surprises, time, alternatives, and understanding of fees and exclusions. Do not collect account identifiers, credit reports, credentials or real transaction logs in MVP. Test blinded fictional tasks against current tools, randomize order, measure correct choices, time, comprehension and trust calibration. Independent adjudicators resolve ambiguous labels. Interviews and pilots remain pending, not simulated.

## Architecture direction
Lightweight versioned bronze/silver/gold data; DAG training; hexagonal online domain; two-stage policy then utility/ranking; evidence and audit ports; deterministic champion and shadow challenger. Adopt infrastructure only as needed. Preserve React, Spring Boot and FastAPI contracts incrementally. Reviewers must reject unsupported claims and any change bypassing hard constraints.
