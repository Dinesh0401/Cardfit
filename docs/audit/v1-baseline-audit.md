# V1 baseline audit and repair backlog
Baseline commit: ea80b57f85de8ba4cd0d232942652726def09bac (develop).
Method: remote tree inventory and targeted source inspection. No runtime test execution or complete line-by-line review. Severity is provisional.

| ID | Severity | Evidence | Repair / acceptance test | Owner |
|---|---|---|---|---|
| A01 | P0 | ranking_model.py imports data_pipeline; module absent from tracked tree | Restore reproducible generator with seed and manifest; do not claim reproduction of old generator without recovery | 03 |
| A02 | P0 | ranking_model.py and tests/test_ranking.py import evaluation; absent from tree | Implement reference ranking metrics with edge cases, independent oracle tests | 04/06 |
| A03 | P0 | recommender.py expects models/best_ranking_model.pkl; absent from tree | Train from documented pipeline or explicitly serve deterministic mode; hash and verify artifact before load | 04 |
| A04 | P0 | feature_engineering.py computes income min/max within input batch (lines 143-144) | Train-only fitted transformation; test batch vs singleton parity and out-of-range values | 03/06 |
| A05 | P0 | README NDCG@3 .8799 vs model_metadata.json .6832; other metrics differ | Recover provenance or mark both unverified historical results; regenerate from locked test | 07 |
| A06 | P0 | candidate_generation.py checks income and credit thresholds only; no unknown state | Verified versioned rules; fail/unknown handling incl NaN, missing, stale, undisclosed requirements | 05/08 |
| A07 | P1 | ranking_model.py evaluate_all_models skips no-positive users and select_best_model uses resulting metrics | Separate validation/test; include coverage and no-positive counts; define metric denominators | 07 |
| A08 | P1 | recommender.py ranking_score includes RAG similarity and emits ML score as confidence | Remove RAG ranking input; typed score semantics; no approval probabilities | 05 |
| A09 | P1 | guardrails.py uses regex and fixed confidence 0.95 | Structured claims only, no invented confidence, adversarial unsupported-claim tests | 08 |
| A10 | P1 | credit_cards.csv source_url/last_verified exist but runtime freshness gate not demonstrated | Field-level evidence, verified policy TTL and as-of replay; unknown on stale terms | 03/05 |
| A11 | P1 | api/main.py allows wildcard CORS with credentials | Explicit allowlist, input invariants, privacy review and negative tests | 09 |
| A12 | P1 | README references run_demo.py, docker/, architecture/ and notebooks absent from tracked tree | Clean checkout smoke command; accurate README; CI build/test gates | 10 |
| A13 | P1 | feature_engineering.py uses existing_loans / income as DTI proxy | Confirm units; use monthly debt payments / monthly income only if known; no risk label claim | 03 |
| A14 | P1 | recommender.py deserializes joblib artifact and falls back on missing model | Trusted artifacts only, explicit mode and readiness, fault-injection tests | 09/10 |

## Remaining inspection scope
Full source review required for retriever, llm_explainer, remaining API/DTO contracts, Java gateway/client/error handling, frontend rendering and request validation, SQL DDL/seed/queries, all tests and dependency versions. Inventory does not establish correctness. Review branch contains documentation only. Do not report tests as passed.

## Phase 1 exit criteria
Clean checkout reproducibly installs, imports and runs unit/integration tests; legacy benchmarks either recover exact provenance or are replaced by a newly documented experiment; train-only fitted feature parity; explicit deterministic fallback; reproducible commands and automated checks. No fabricated results. Keep develop unchanged until review.
