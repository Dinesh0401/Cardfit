# CardFit AI

**Credit card comparison powered by financial decision modeling and applied ML research.**

CardFit AI compares credit-card value using customer spending, reward caps, fees and repayment assumptions. It combines a deployed deterministic comparison engine with separate reproducible ML ranking research.

[**Try the live application →**](https://cardfit-ai.onrender.com)

![Python](https://img.shields.io/badge/Python-3.11-3776AB)
![React](https://img.shields.io/badge/React-18-149ECA)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)
![Docker](https://img.shields.io/badge/Docker-Container-2496ED)
[![ML checks](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/workflows/ml-foundation.yml/badge.svg?branch=main)](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/workflows/ml-foundation.yml)
[![Runtime checks](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/workflows/v2-container.yml/badge.svg?branch=main)](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/workflows/v2-container.yml)

| Live release | Coverage | Research |
| --- | --- | --- |
| React + FastAPI on Render | 51 initial card listings · 5 modeled products | Reproducible offline ML · no serving-model promotion |

**Start here:** [Engineering documentation](docs/README.md) · [Interview walkthrough](docs/06-interview-guide.md)

## Problem

Higher advertised cashback does not necessarily mean greater savings. Spending categories, reward caps, annual fees and repayment uncertainty can change the outcome.

## Solution

- Personalized spending-based comparison of five supported cashback cards, with a searchable issuer directory and saved listings for outage resilience.
- Annual savings after fees and estimated tax.
- Lower-spending and existing-card comparisons.
- Live product-link discovery from seven issuer websites, plus four individual issuer page checks.
- Uncertainty-aware decision safeguards and offline ML evaluation.

## Architecture

```mermaid
flowchart LR
    U[Customer] --> R[React UI]
    R --> A[FastAPI]
    A --> C[Five card calculators]
    C --> G[Shortlist gates and robust ordering]
    G --> R
    A --> S[Public issuer directory and monitor]
    S --> I[Official issuer pages]
    S --> R
    B[Saved directory] --> R
    D[Versioned policy contracts] --> E[Eligibility and robust utility research]
    E --> M[Offline ML challenger]
    M --> V[Scientific validation]
```

See [runtime and research architecture diagrams](docs/02-system-architecture.md). The deployed comparison calculator uses dated, manually transcribed issuer terms. The separate experimental two-stage pipeline studies constraint-aware candidate screening and ML ranking; its synthetic models are not promoted to the public runtime.

## Engineering & evaluation

| Area | Implementation |
| --- | --- |
| Runtime | React + FastAPI, non-root Docker container |
| Data engineering | Source monitoring, versioned catalog contracts, provenance and quarantine |
| ML research | Grouped splits, ranking baselines, calibration and bounded challenger |
| Reliability | Missing-information handling, robust scenarios and abstention |
| Validation | Unit, API, mobile browser, container and SQL tests |

Synthetic ranking benchmark: selected logistic regression achieved **0.6087 test NDCG@3** (100 fictional participants, seed 42). [Reproduction evidence](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47346282377).

All five release workflows passed at [af14598](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/commit/af14598d4f69cb41594f7927e67fd7ed31667d13). Verified 42 domain/experiment tests, 11 API tests, mobile browser acceptance, container and portable builds, and a 48-link filtered live capture. [Full evaluation and CI evidence](docs/04-ml-and-validation.md). Three synthetic preference seeds yielded a mean +9.375 pp top-1 delta, one negative seed, and maximum observed regret ₹100; promotion remains blocked.

## Repository structure

```text
frontend/             Customer interface
ml-service/           FastAPI, decision domain, ML and data pipeline
backend/              Legacy Spring Boot gateway
sql/                  Prototype database and tests
tests/                Automated validation
research/             Research specification
docs/                 Architecture and evaluation
.github/workflows/    CI/CD
Dockerfile            Runtime container
render.yaml           Hosting configuration
```

## Quick start

```bash
git clone -b main https://github.com/Dinesh0401/two-stage-credit-card-recommendation.git
cd two-stage-credit-card-recommendation
docker build -t cardfit-ai .
docker run --rm -p 8080:8080 cardfit-ai
```

Visit **http://localhost:8080**. No paid AI API key required.

## Scope

Conditional estimates only; bank eligibility and approval are not guaranteed. The live source monitor does not automatically approve issuer policies. Five real-card calculators are supported, and the ML benchmarks use synthetic data. Human studies are excluded from this portfolio release.

[Project walkthrough](docs/01-project-walkthrough.md) · [Architecture](docs/02-system-architecture.md) · [Data and modeling](docs/03-data-and-decision-modeling.md) · [ML validation](docs/04-ml-and-validation.md) · [Engineering review](docs/05-engineering-review.md) · [Interview guide](docs/06-interview-guide.md) · [Hosting](docs/architecture/hosting.md)

The earlier research records remain available as historical phase snapshots. No LICENSE file is tracked; licensing remains to be confirmed.
