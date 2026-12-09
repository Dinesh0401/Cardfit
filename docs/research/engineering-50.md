# Engineering 50 — release and evidence backlog

Status labels: **implemented** means source code exists on the sprint branch, not yet a test/deployment claim. **pending** requires further work or evidence. **blocked** requires outside data or permission. Do not inflate Git contribution counts with empty commits. Fifty boundary tests are a distinct deliverable, not fifty feature releases.

| ID | Workstream | Acceptance criterion | Status |
|---|---|---|---|
| 01 | Decision | Explicit residency exclusion | implemented |
| 02 | Decision | Invitation exclusion | implemented |
| 03 | Decision | Age-range exclusion | implemented |
| 04 | Decision | Unknown age/residency exclusion | implemented |
| 05 | Decision | Fee-budget exclusion | implemented |
| 06 | Decision | Nonpositive conservative-value exclusion | implemented |
| 07 | Decision | Server reports shortlist rank | implemented |
| 08 | Decision | Reason/rank consistency checked | implemented |
| 09 | Decision | Combined reason regression | implemented |
| 10 | Decision | Independent bank policy review | blocked |
| 11 | Frontend | Reject malformed comparison schema | implemented |
| 12 | Frontend | Reject incomplete card/scenario sets | implemented |
| 13 | Frontend | Reject invalid monetary fields and arithmetic | implemented |
| 14 | Frontend | Reject non-HTTPS or foreign issuer URLs | implemented |
| 15 | Frontend | Reject inconsistent shortlist | implemented |
| 16 | Frontend | Display exclusions in Card Studio | implemented |
| 17 | Frontend | Display exclusions in detailed cards | implemented |
| 18 | Frontend | Explain shortlist ordering | implemented |
| 19 | Frontend | Reset comparison and profile | implemented |
| 20 | Frontend | Bound comparison request duration | implemented |
| 21 | Frontend | Prevent submission while busy/offline | implemented |
| 22 | Frontend | Display policy review deadline | implemented |
| 23 | Frontend | Screen-reader review with human users | pending |
| 24 | Frontend | WebKit and Firefox engine matrix | passed in Linux CI (not physical Safari) |
| 25 | Frontend | Reduced bandwidth performance measurement | passed in controlled Chromium CI |
| 26 | Data | Reject empty catalog names | implemented |
| 27 | Data | Reject mismatched live issuer identity | implemented |
| 28 | Data | Never trust incoming calculable flags | implemented |
| 29 | Data | Reject invalid catalog timestamps | implemented |
| 30 | Data | Archive issuer responses with hashes | capture pipeline implemented; semantic review pending |
| 31 | Data | Independent field-level policy attestations | blocked |
| 32 | Data | Validate issuer discovery false positives | pending |
| 33 | Data | Review current issuer-link availability | pending |
| 34 | ML | Collect consented real preference labels | blocked |
| 35 | ML | Independent held-out preference test | blocked |
| 36 | ML | Compare calibrated vs uncalibrated models on real labels | blocked |
| 37 | ML | Assess subgroup performance | blocked |
| 38 | ML | Estimate utility regret on real profiles | blocked |
| 39 | ML | Define drift and promotion criteria | implemented, provisional offline screen |
| 40 | ML | Keep live ML promotion disabled until evidence | implemented |
| 41 | Testing | Fifty individually named financial boundary tests | implemented |
| 42 | Testing | Malformed-response browser regression | implemented |
| 43 | Testing | Reset and exclusion UI regression | implemented |
| 44 | Release | Health endpoint declares deterministic serving and ML status | implemented |
| 45 | Release | Report policy window in health endpoint | implemented |
| 46 | Release | Report optional valid deployment revision | implemented |
| 47 | Release | Verify Card Studio on actual public site | implemented probe |
| 48 | Release | Verify expected deployment revision on demand | implemented probe |
| 49 | Release | Deploy validated latest commit to Render | blocked (account access) |
| 50 | Release | Confirm post-deployment revision and browser audit | pending |

Deployment probe may report an older live release. A successful basic comparison does not prove newest code deployed. Policy estimates are conditional; no actual bank approval or personalized financial recommendation is asserted. All modeled financial calculations remain unchanged in this sprint. The existing synthetic ML challenger remains offline.
