# Phase 1 validation record
Baseline review branch commit: 221abccb2acaa094c9c6b23aed7b7586cd015d2f.
CI: https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47346282377 ; job 145086718888 completed successfully. Verified via job logs and step conclusions. Configured checks: compilation, reference metrics (6 tests), synthetic foundation (4), customer feature parity (1 configured case, step succeeded), existing features (4), ranking (2), training smoke. This is not the full original suite.

## Actual synthetic smoke results
Seed 42, 100 customers, 20 catalog entries, 2000 pairs; 60/20/20 customers; 1200/400/400 pairs. Validation NDCG@3: heuristic .6056; logistic regression .6617; random forest .6148; gradient boosting .6265. Validation-selected logistic regression locked-test precision@3 .6167, recall@3 .3030, hit rate .9500, NDCG .6087, MAP .5222, AUC .7366. These are new fixture results, not historical benchmark reproduction or production approval. Original generator absent at baseline, exact historical data/seed provenance unresolved. Previous README NDCG .8799 and model metadata .6832 are historical unverified results.

## Expanded audit
| Scope | Finding / follow-up |
|---|---|
| retriever.py | TF-IDF metadata_filter ignored; filter test swallowed assertion errors. Fix equality filtering and strict regression tests. Similarity floor and vector index freshness remain V2 work. |
| llm_explainer.py | Prompt sends income, credit score, age and spend to external provider; simulated path marks invented text grounded. Remove external calls from default MVP, consent/minimization and structured explanation in Phase 3. |
| API | wildcard CORS credentials and synchronous inference inside async route; validate cross-field spending and sanitize errors in integration phase. |
| Java client/controller/DTO/service | timeout configured (3s connect, 8s read), @Valid at boundary. Contract tests, upstream error semantics and score fields still need validation. |
| frontend App.js | timer-based simulated stage progress does not measure backend execution; UI grounding and score semantics require redesign. |
| SQL schema/seed/queries | check constraints exist; no demonstrated versioned evidence store, migrations or integration tests; defer to Phase 2. |
| tests | existing guardrail assertion rejects phrase also present in mandatory disclaimer; restrict assertion to body. Retrieval test swallowed failures; make deterministic offline test. |
| requirements / build | broad Python version bounds; pinned foundation CI is limited; Java and frontend runtime build remain unverified. |
| gitignore | nested experimental model output needs ignore rule to prevent accidental commit. |
| docs | historical claims, missing files and outdated run steps must be corrected in README. |

Scope: targeted inspection of core and remaining functional modules, DTOs, SQL and test files; not a line-by-line complete review of all source and generated files. Full production audit, security review and cross-service validation are open. Phase 1 foundation checks can be green without production readiness.
