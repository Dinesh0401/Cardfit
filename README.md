# CardFit AI

**Credit card comparison powered by financial decision modeling and applied ML research.**

Compare real credit cards using monthly spending, cashback limits, fees, and repayment behavior. CardFit estimates first-year savings and evaluates whether a new card adds value over an existing one.

[**Try the live application →**](https://cardfit-ai.onrender.com)

![Python](https://img.shields.io/badge/Python-3.11-3776AB)
![React](https://img.shields.io/badge/React-18-149ECA)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)
![Docker](https://img.shields.io/badge/Docker-Container-2496ED)
[![ML checks](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/workflows/ml-foundation.yml/badge.svg?branch=main)](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/workflows/ml-foundation.yml)
[![Runtime checks](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/workflows/v2-container.yml/badge.svg?branch=main)](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/workflows/v2-container.yml)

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
    A --> C[Conditional value calculator]
    A --> S[Public issuer monitor]
    S --> I[Official issuer pages]
    C --> R
    D[Versioned policy contracts] --> E[Eligibility and robust utility research]
    E --> M[Offline ML challenger]
    M --> V[Scientific validation]
```

The deployed comparison calculator uses dated, manually transcribed issuer terms. The separate experimental two-stage pipeline studies constraint-aware candidate screening and ML ranking; its synthetic models are not promoted to the public runtime.

## Engineering & evaluation

| Area | Implementation |
| --- | --- |
| Runtime | React + FastAPI, non-root Docker container |
| Data engineering | Source monitoring, versioned catalog contracts, provenance and quarantine |
| ML research | Grouped splits, ranking baselines, calibration and bounded challenger |
| Reliability | Missing-information handling, robust scenarios and abstention |
| Validation | Unit, API, mobile browser, container and SQL tests |

Synthetic ranking benchmark: selected logistic regression achieved **0.6087 test NDCG@3** (100 fictional participants, seed 42). [Reproduction evidence](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions/runs/47346282377).

[All CI workflows](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/actions) passed on the consolidated main/develop revision. See [research documentation](research/v2-foundation.md) and [technical validation](docs/research/phase-5-validation.md) for methodology and limitations.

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

[Architecture](docs/architecture/phase-2-3-domain.md) · [Product model](docs/research/interactive-product-review.md) · [Hosting](docs/architecture/hosting.md) · [Branch management](docs/architecture/branch-consolidation.md)
