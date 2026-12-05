# 04 · ML experiments and validation

## Research question
Can version-aware constraints, robust incremental utility and a selective ML challenger improve preference ordering without bypassing policy gates or sacrificing too much financial utility? This is a candidate research question, not a proven novelty claim.

## Reproducible baseline
The original ranking artifacts were incomplete. A seeded synthetic replacement creates 100 fictional participants × 20 cards = 2,000 pairs, with group-based 60/20/20 train/validation/test splits. Compare heuristic, logistic regression, random forest and gradient boosting. Fit preprocessing on training only; select using validation NDCG@3. Logistic validation NDCG@3 0.6617, locked test 0.6087. [Baseline run 47346282377](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47346282377). These values are not historical model reproduction, classification accuracy or customer outcomes.

## Preference challenger (offline)
- Four fictional cards; 160 simulated participants per seed, 640 candidate rows; each participant stays in one partition.
- Group split: 80 train / 24 calibration / 24 validation / 32 locked test.
- Features: category_match, digital_access_match, familiarity, annual_fee_inr. Exclude identifiers, computed utility, credit score, income, hidden label probability.
- Train logistic (StandardScaler and logistic regression) and histogram gradient boosting; calibrate via held-out sigmoid; select lowest validation calibrated Brier.
- Champion: deterministic highest worst-case utility. Challenger: reorder only already-positive eligible candidates within a ₹100 band of champion. Cannot override abstention. Report paired top-1 positive rate and regret, not bank approval.
- Persist trusted local model artifacts and manifests with dataset/catalog/group hashes, seed, features, versions and artifact SHA-256. No automatic promotion or model serving. Never deserialize untrusted joblib artifacts.

```mermaid
flowchart LR
    A["Synthetic labels + eligible candidates"] --> G["Group split"]
    G --> T["Train · 80"]
    G --> C["Calibration · 24"]
    G --> V["Validation · 24"]
    G --> E["Locked test · 32"]
    T --> M["Logistic / HistGBDT"]
    M --> C
    C --> V
    V -->|"Lowest calibrated Brier"| E
    E --> R["Bounded challenger + metrics"]
    R --> P["Promotion blocked"]
```

## Verified results
Current release CI [47515566880](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47515566880) reran the experiments. Values below are fictional top-1 positive-label rates, 32 held-out groups per seed.

| Seed | Champion | Challenger | Paired delta | Raw Brier | Calibrated Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| 42 | 59.375% | 81.250% | +21.875 pp | .211007 | .211655 |
| 43 | 56.250% | 84.375% | +28.125 pp | .223157 | .227466 |
| 44 | 81.250% | 59.375% | -21.875 pp | .249378 | .244530 |

Mean paired improvement across three seeds: +9.375 percentage points. One seed was negative. All three observed maximum regret ₹100, zero encoded constraint violations. Calibration worsened Brier in two of three original seeds and all three fresh seeds. At ₹100 tolerance, fresh seed 45 delta +21.875 pp (95% paired bootstrap +3.125 to +40.625 pp); seed 46 +28.125 pp (+6.25 to +50 pp); seed 47 +6.25 pp (-15.625 to +28.125 pp). These are exploratory synthetic, not confirmatory human results. Zero tolerance produces no observed preference change on these fresh seeds. No serving-model promotion: BLOCKED_SYNTHETIC_ONLY.

## Counterexample and ablation checks (offline core)
20 hand-authored fictional reference cases; no independent oracle. Full system selects four cases; unsafe output count zero. Controls intentionally disable one safeguard.

| Method | Selected / 20 | Unsafe selected | Conditional risk |
| --- | ---: | ---: | ---: |
| Full | 4 | 0 | 0% |
| No freshness check | 6 | 2 | 33.3% |
| No public screening | 9 | 5 | 55.6% |
| Point estimate only | 5 | 1 | 20% |

At common 4/20 coverage, observed risk is 0%, 50%, 75%, 25% respectively. This demonstrates internal counterexamples only; not a real-world harm rate or fairness result.

## Release verification
Tested release: [af14598](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/commit/af14598d4f69cb41594f7927e67fd7ed31667d13). All five workflows passed on both consolidated branches.

| Check | Verified result |
| --- | --- |
| [ML foundation](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47515566880) | 42 cardfit domain/experiment tests; other legacy tests, seeded experiments, 20-case oracle and five fixtures |
| [Cross-stack](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47515566926) | 11 API/product/directory tests, clean React build, mobile Chromium acceptance, Java and disposable SQL checks |
| [Container](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47515566870) | Non-root startup, health/journeys and bundled frontend |
| [Portable build](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47515566893) | Relative path, static examples, no external browser requests |
| [Live directory](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47515566907) | Actual public page capture, 48 filtered links |

Browser tests mock issuer transport and exercise form, five examples, catalog/filter and card pair selection. This is not a human usability test. User-provided live output shows successful five-card calculation; no independent external endpoint measurement is asserted.

## Reproduce
From repository root, Python 3.11:
```bash
python -m pip install numpy==1.26.4 pandas==2.2.3 scikit-learn==1.5.2 joblib==1.4.2
python -m pip install -r ml-service/requirements-v2.txt
python -m unittest discover -s tests -p 'test_cardfit_*.py' -v
python -m unittest discover -s tests -p 'test_v2*.py' -v
PYTHONPATH=ml-service/src python -m cardfit.experiment --customers 160 --seeds 42 43 44 --output /tmp/cardfit-exp
PYTHONPATH=ml-service/src python -m cardfit.validation --customers 160 --seeds 45 46 47 --output /tmp/cardfit-validation/report.json
```
Use fresh output paths for exclusive-write artifacts. See workflow for dependencies and exact commands. Real preference labels, temporal issuer holdout, independently reviewed rules, calibrated real-data results, performance/SLO and fairness remain unestablished.
