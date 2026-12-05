# 05 · Emergency engineering review · 5 Dec 2026

Five simulated specialist perspectives reviewed the repository and the supplied deployed page output. This is one assistant's role-based analysis, not five independent engineers, external certification or human acceptance.

| Role | Review conclusion | Engineering decision |
| --- | --- | --- |
| Applied ML lead | Synthetic preference model works as an experiment, but negative seed and calibration failures prevent promotion. | Keep deterministic calculation online; preserve experimental artifacts and negative findings. |
| Ranking engineer | The public shortlist allows CHECK_BANK; age/residency/invitation checks are partial. Financial ranking is not eligibility prediction. | Call it conditional value comparison; never label it a verified suitable/approved card. |
| Data engineer | 48 filtered discovery links and 51 startup URLs are real evidence of link discovery, not comprehensive product coverage. Some bank pages are unavailable or not parseable. | Distinguish link inventory, source observation and modeled policy; keep saved fallback and review dates. |
| ML reliability engineer | Paise arithmetic and test gates pass. User output is arithmetically consistent. Fixed scenario assumptions, global expiry, possible issuer-rule drift and limited categories constrain correctness. | Require independent rule-by-rule reconciliation, boundary/expiry tests, and stronger data admission before expanding financial claims. |
| Product and systems engineer | Customer-first UI works; comparison has no credentials and supports any two calculated cards. Repeated details can still feel long, and the free service can cold start. | Keep simple default view, expand only on demand; avoid paid complexity until measured need. |

## Critical correctness gaps
| Priority | Issue | Recommended next step |
| --- | --- | --- |
| P0 | Manual rule sets are not independently verified and may be stale; current public source observations do not update them. | Verify full official terms and changes with field-level source bytes, hashes, rule version and effective date before any broader release. |
| P0 | Shortlist is conditional, not proven eligibility; no real income/credit history underwriting or verified approved policy. | Make unknown eligibility explicit; strict PASS-only eligibility recommendation would need complete public criteria and audited data. |
| P0 | Date review is global and ends 4 Jan 2027; calculations intentionally stop thereafter. | Implement per-product expiry, review queue, change detection and fail-closed per-card policy admission. |
| P1 | Merchant, spend-category and rounding assumptions simplify actual transactions. Fee waiver, milestones, exclusions and points/fuel/travel are incomplete. | Extend typed policy strategies and independently authored arithmetic cases; do not rank unsupported categories as zero benefit. |
| P1 | Source URLs are heuristically discovered, can be aliases, and saved data can be stale. CI artifacts do not publish automatically to the frontend. | Source-specific extraction, canonical IDs, duplicate audits, checked-at history, scheduled reviewed snapshot publication. |
| P1 | Process-local cache is lost on restart; no persistent catalog history or request latency benchmark. | Measure cold/warm latency; add durable snapshots when needed. |
| P1 | No independent real-world evaluation or regulatory review. | Outside this portfolio scope; complete before financial-product release or personalized advice claims. |
| P2 | Unmodeled products are browse-only; current pair widget only compares calculated cards. | Add card-model coverage iteratively, with product-specific tests and provenance. |

## Release verdict
Pass for a bounded educational/portfolio comparison app, as evidenced by CI and the provided live interaction. Not ready for comprehensive regulated card recommendations, approval prediction or full-market rankings. Human interviews were excluded by the project owner. Do not claim bank integration, transactional data, actual customer preference labels or production ML. Documentation review does not certify issuer accuracy. See [ML evidence](04-ml-and-validation.md).

## Decisions explicitly taken
Do not add new model training or change runtime financial formulas during this documentation sprint. Preserve earlier research records and source code. Update the current guide and README so historical pending milestones are not confused with the latest release. Keep develop synchronized for existing Render configuration; main is canonical. Default branch/Render branch migration requires owner settings if not already changed.
