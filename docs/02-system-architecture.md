# 02 · System architecture

## A. Deployed runtime (actual)
```mermaid
flowchart TB
    subgraph Browser["Customer browser"]
      F["Spending form"]
      P["Shortlist and two-card comparison"]
      B["Browse cards / search / filter"]
      X["Saved directory JSON"]
      X --> B
    end
    subgraph Render["Render free web service · single Docker container"]
      UI["React static assets"]
      API["FastAPI · api_v2.py"]
      V["Pydantic input validation"]
      C["Five conditional calculators"]
      G["Shortlist gates and stable ordering"]
      D["Directory parser and one-hour process cache"]
      S["Issuer source monitor and cache"]
      J["Five fictional examples"]
      API --> V --> C --> G
      API --> D
      API --> S
      API --> J
      UI --> API
    end
    F -->|"POST /api/v2/compare"| API
    G -->|JSON| P
    B -->|"GET /api/v2/catalog"| API
    D -->|Discovered links| B
    D -->|Fixed public HTTPS URLs| BANK["Issuer listing pages"]
    S -->|Fixed public HTTPS URLs| TERMS["Issuer product pages"]
```
The browser and backend use the same origin. The active runtime does not call the legacy Java gateway, SQL database, RAG or trained ranking model. There is no persisted visitor-profile database. Render may retain request metadata. Docker builds React in a Node stage and serves the compiled assets from a Python stage as UID 10001 on port 8080.

## B. Customer request sequence
```mermaid
sequenceDiagram
    actor U as Visitor
    participant R as React
    participant A as FastAPI
    participant C as Comparison engine
    U->>R: Enter shopping and assumptions
    R->>A: POST /api/v2/compare
    A->>A: Strict schema and ranges
    alt Invalid inputs
        A-->>R: 422 generic error
    else Valid inputs
        A->>C: CompareInput
        C->>C: Date, repayment and qualification gates
        alt Unsafe or unsupported
            C-->>A: Status and empty card array
        else Supported assumptions
            C->>C: Compute 2 scenarios per card
            C->>C: Screen shortlist by known criteria and budget
            C->>C: Sort positive minimum incremental values
            C-->>A: Conditional estimates and reasons
        end
        A-->>R: JSON, Cache-Control no-store
        R-->>U: Savings, shortlist, breakdown, source links
    end
```

## C. Offline research architecture (implemented; not serving)
```mermaid
flowchart LR
    CSV["Historical CSV"] --> BR["Bronze · raw bytes/hash"]
    BR --> SI["Silver · quarantine"]
    SI --> AD["Admission checks"]
    EV["Source bytes + reviewer attestations"] --> AD
    AD --> GO["Gold policy contract"]
    FX["Fictional policies and profiles"] --> EL["Three-state eligibility"]
    GO -. "No approved real snapshot" .-> EL
    EL --> UT["Robust utility champion"]
    SY["Synthetic preference generator"] --> SPL["Grouped split"]
    SPL --> FIT["Train logistic / HGB"]
    FIT --> CAL["Calibration"]
    CAL --> VAL["Validation selection"]
    VAL --> TEST["Locked test"]
    UT --> CH["Bounded challenger"]
    TEST --> CH
    CH --> SC["Regret, safety, calibration and bootstrap"]
    SC --> BL["Promotion blocked · synthetic only"]
```
The offline domain uses policy contracts and explicit costs for each scenario. The public calculator is a **separate narrower implementation** with manually transcribed product rules. The diagram does not imply that Gold data or ML artifacts feed the live service.

## D. Component mapping
| Responsibility | File |
| --- | --- |
| UI navigation and examples | frontend/src/CustomerDemo.js |
| Form, shortlist, pair comparison | frontend/src/UserCompare.js |
| Catalog merge and search | frontend/src/CardCatalog.js, catalogSnapshot.json |
| API and static serving | ml-service/src/cardfit/api_v2.py |
| Live numeric calculations | ml-service/src/cardfit/product_compare.py |
| Directory and source capture | ml-service/src/cardfit/card_directory.py, live_sources.py |
| Offline contracts/admission | catalog.py, ingestion.py, admission.py |
| Offline decision core | decision.py |
| Preference experiments | experiment.py, challenger.py |
| Scientific checks | validation.py |
| Runtime image | Dockerfile, render.yaml |
| CI | .github/workflows/ |

## E. Design tradeoffs
Use deterministic math instead of LLM-generated numbers; bounded fetching instead of arbitrary scraping; in-process caching instead of paid infrastructure; server calculations instead of exposing an untrusted client as the decision authority. A single container keeps deployment cheap and understandable. Tradeoffs: cold starts, no durable refresh history in the running process, no cross-worker cache, no production SLO. The architecture is domain-oriented but not a claim of fully implemented hexagonal ports for every deployed calculator.
