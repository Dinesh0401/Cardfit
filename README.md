# CardFit AI — Credit Card Comparison

A user-facing credit card value comparison application. Compare estimated annual savings based on your shopping habits, fees, repayment and existing-card benefits.

**Live application:** [cardfit-ai.onrender.com](https://cardfit-ai.onrender.com)

## Features

- Personal spending comparison for Amazon Pay ICICI and CASHBACK SBI Card, using dated public issuer terms.
- First-year savings after fees and estimated tax, including lower-spending scenarios and comparison with an existing card.
- Repayment and missing-information safeguards.
- Public issuer page monitoring for four cards; page observations do not automatically become approved policies.
- Reproducible offline ML ranking experiments, policy screening, evidence admission and robustness validation.

This is an educational decision-support application. The real-card calculators are conditional estimates, not bank approval or personalized financial advice. The two product models cover a limited set of eligible retail purchases; terms must be re-reviewed by their expiry date. ML experiments use synthetic labels and are not promoted into customer recommendations.

## Run locally

Requires Docker.

```bash
git clone -b main https://github.com/Dinesh0401/two-stage-credit-card-recommendation.git
cd two-stage-credit-card-recommendation
docker build -t cardfit-ai .
docker run --rm -p 8080:8080 cardfit-ai
```

Open http://localhost:8080. No paid AI API key is needed.

For development without Docker, build the frontend with Python 3.11 and Node 22 available:

```bash
cd frontend
npm ci
npm run build
cd ..
python -m pip install -r ml-service/requirements-v2.txt
```

On Linux/macOS, from the repository root:

```bash
CARDFIT_STATIC_DIR="$PWD/frontend/build" PYTHONPATH=ml-service/src python -m uvicorn cardfit.api_v2:app --host 127.0.0.1 --port 8080
```

On PowerShell:

```powershell
$env:CARDFIT_STATIC_DIR = "$PWD/frontend/build"
$env:PYTHONPATH = "$PWD/ml-service/src"
python -m uvicorn cardfit.api_v2:app --host 127.0.0.1 --port 8080
```

## Repository structure

```text
frontend/                    React customer interface
  src/UserCompare.js          Visitor-driven comparison form and results
  src/CustomerDemo.js         Navigation and example comparisons
ml-service/
  src/cardfit/
    api_v2.py                 Current FastAPI runtime
    product_compare.py        Real-card conditional value calculators
    decision.py               Eligibility and robust utility domain
    catalog.py                Versioned policy contracts
    admission.py              Evidence and policy admission
    live_sources.py           Public issuer source monitoring
    ingestion.py              Catalog ingestion and quarantine
    experiment.py             Offline ML experiments
    challenger.py             Bounded ranking challenger
    validation.py             Robustness and counterexample checks
  data/raw/                   Historical unverified catalog
  api/                        Legacy ML adapter (not deployed in V2)
  models/                     Historical model metadata
backend/                      Legacy Spring Boot gateway
sql/                          Prototype relational schema and fixture tests
tests/                        Domain, ML, API and browser tests
research/                     Research design and evidence
docs/                         Architecture, audits and experiment reports
.github/workflows/            Automated CI and release checks
Dockerfile                    Production container
render.yaml                   Existing Render service configuration
```

The active runtime is React + FastAPI in a single non-root Docker container. The legacy Java gateway, ranking and RAG modules are preserved for reproducibility, not used by the public V2 service.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /api/v2/health | Service health |
| POST | /api/v2/compare | User-driven conditional comparison |
| GET | /api/v2/journeys | Five illustrative examples |
| GET | /api/v2/sources | Timestamped public issuer page observations |

## Research and evaluation

- [Research question and hypotheses](research/v2-foundation.md)
- [Data and decision architecture](docs/architecture/phase-2-3-domain.md)
- [ML experiment protocol](docs/research/phase-4-preference-experiment.md)
- [Scientific validation](docs/research/phase-5-validation.md)
- [Interactive product model and limitations](docs/research/interactive-product-review.md)
- [Baseline reproducibility audit](docs/audit/phase-1-validation.md)

Verified synthetic baseline (100 fictional participants, seed 42): logistic regression validation NDCG@3 0.6617; selected-model held-out NDCG@3 0.6087. See [CI run](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47346282377). These results are not real-world preference performance. Real customer interviews are excluded from the portfolio release. Independently approved issuer policies and production model validation remain out of scope.

## Testing

The latest customer-facing release passed [ML foundation](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47511901170), [cross-stack and mobile browser checks](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47511901143), [Docker runtime](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47511901177) and [portable browser release](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47511901154).

For API tests:

```bash
python -m pip install -r ml-service/requirements-v2.txt
python -m unittest discover -s tests -p 'test_v2*.py' -v
```

For full experiment and regression commands, see [.github/workflows/ml-foundation.yml](.github/workflows/ml-foundation.yml). SQL tests use a disposable database only.

## Branches and deployment

`main` contains the complete current source and is the intended canonical release branch. The original README-only main history and all development commits are preserved by a history-joining merge. `develop` is retained for the existing Render Blueprint, which still tracks it. Both branches are synchronized at consolidation; no branches were deleted. Future work should use feature branches and merge into main; synchronize develop until the Render service is switched to main. See [hosting runbook](docs/architecture/hosting.md). The repository owner must select main as GitHub's default branch in Settings if it is still develop. Render's free service may sleep; its deployed commit may differ from the latest GitHub commit until manually deployed.

## License

No LICENSE file is tracked; licensing remains to be confirmed by the owner.
