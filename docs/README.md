# CardFit AI — Engineering documentation

Start here. These documents describe the deployed multi-card release at commit [af14598](https://github.com/Dinesh0401/two-stage-credit-card-recommendation/commit/af14598d4f69cb41594f7927e67fd7ed31667d13), verified CI and the user-provided live interaction on 5 December 2026. Earlier phase documents are retained as historical research records; their pending-state statements describe their original phase, not today's deployment.

| Read in order | Document | Purpose |
| --- | --- | --- |
| 01 | [Project walkthrough](01-project-walkthrough.md) | Problem, development chronology, implementation and worked example |
| 02 | [System architecture](02-system-architecture.md) | Runtime and research diagrams, module responsibilities, request flows |
| 03 | [Data and decision modeling](03-data-and-decision-modeling.md) | Source pipeline, catalog, reward rules, safety gates, ranking |
| 04 | [ML experiments and validation](04-ml-and-validation.md) | Training, splits, metrics, ablations, tests and evidence |
| 05 | [Engineering review](05-engineering-review.md) | Five simulated role reviews, risks, priority roadmap |
| 06 | [Interview guide](06-interview-guide.md) | 60-second pitch, five-minute demo, technical Q&A |
| 07 | [Operations](architecture/hosting.md) | Local run, deployment, troubleshooting |

Original research: [hypotheses](../research/v2-foundation.md), [offline core](architecture/phase-2-3-domain.md), [preference protocol](research/phase-4-preference-experiment.md), [validation protocol](research/phase-5-validation.md), [interactive product](research/interactive-product-review.md), [catalog expansion](research/catalog-expansion.md), [baseline audit](audit/phase-1-validation.md). 

**Terminology:** "conditional comparison" means a calculation from user assumptions, not issuer approval. "Discovered link" means a candidate bank product page, not verified product availability. "ML result" means an offline synthetic experiment unless stated otherwise.
