# Personalized Credit Card Recommendation Platform

> **Two-Stage AI Recommendation Architecture with Rule-Based Underwriting, Gradient Boosted Ranking, RAG Fact Grounding, Spring Boot REST API & React UI**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Java 17](https://img.shields.io/badge/Java-17%20LTS-orange.svg)](https://www.oracle.com/java/)
[![Spring Boot 3.2](https://img.shields.io/badge/Spring%20Boot-3.2.0-brightgreen.svg)](https://spring.io/projects/spring-boot)
[![React 18](https://img.shields.io/badge/React-18.2.0-61dafb.svg)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Store-red.svg)](https://www.trychroma.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📌 Executive Summary

The **Personalized Credit Card Recommendation Platform** is a full-stack, interview-defensible recommendation platform built for retail banking. It demonstrates how modern financial institutions balance strict regulatory underwriting compliance with personalized consumer utility optimization.

### Key Innovations:
1. **Decoupled Two-Stage Architecture**: Decouples non-negotiable risk underwriting rules (Stage 1) from Gradient Boosted Decision Tree ranking (Stage 2), ensuring 100% compliance without sacrificing personalized ranking accuracy.
2. **RAG Fact Grounding & Guardrails**: Indexes verified credit card fact sheets into a ChromaDB vector store using Sentence Transformers (`all-MiniLM-L6-v2`) and intercepts LLM hallucinations on card fees, cashback percentages, and approval guarantees.
3. **Enterprise Full-Stack Integration**: An end-to-end distributed system with a Java 17 Spring Boot REST API gateway, a reactive React single-page dashboard, and a high-performance Python FastAPI ML microservice.

> **IMPORTANT DISCLAIMER**: This project demonstrates recommendation-system engineering using a two-stage architecture. Model metrics do not represent real-world banking performance. Never present recommendations as financial advice.
> 
> **Data Note**: Customer profiles are synthetically generated for educational purposes. Credit-card attributes are based on publicly available product information and should be independently verified before making any financial decision. Because card fees, offers, and eligibility criteria can change, the knowledge base should also store a source URL and last-verified date in a real production system.

---

## 🏗 System Architecture

```
                    React Frontend (SPA)
                         │
                         │ REST API (JSON / HTTP)
                         ▼
              Java Spring Boot Backend
            (Validation & Gateway Layer)
                         │
                         │ Internal HTTP REST
                         ▼
              Python ML & RAG Microservice
                         │
             ┌───────────┴───────────┐
             ▼                       ▼
   Stage 1: Candidate Gen        RAG Layer
  (Hard Underwriting Rules)    (ChromaDB Store)
             │                       │
             ▼                       │
   Stage 2: ML Ranking               │
 (Gradient Boosted Trees)            │
             │                       │
             ▼                       │
      Hybrid Scoring  ◄──────────────┘
 (0.50 ML + 0.25 Pref + 0.15 Perk + 0.10 RAG)
             │
             ▼
   Grounded Explainer & Guardrails
             │
             ▼
    Top-K Verified Recommendations
```

---

## 📊 Empirical Model Benchmark & Selection

Evaluated on **4,000 holdout test interaction pairs across 200 unseen customers** (using an 80/20 customer-level split to prevent data leakage):

| Model Architecture | Precision@3 | Recall@3 | Hit Rate@3 | NDCG@3 | MAP@3 | ROC-AUC | Training Time |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Heuristic Popularity Baseline** | 0.6467 | 0.3609 | 0.7800 | 0.7789 | 0.6896 | 0.7872 | 0.002s |
| **Logistic Regression (Ridge)** | 0.6700 | 0.3636 | 0.7700 | 0.8288 | 0.7036 | 0.9320 | 0.182s |
| **Random Forest Ranker (200 trees)** | 0.6867 | 0.3811 | 0.7750 | 0.8694 | 0.7331 | 0.9441 | 6.930s |
| **Gradient Boosting Ranker (Selected)** | **0.7000** | **0.3971** | **0.7800** | **0.8799** | **0.7508** | **0.9528** | 11.097s |

### Top Permutation Feature Importances:
1. `credit_score_eligibility_margin`: **51.37%**
2. `income_eligibility_margin`: **39.88%**
3. `overall_card_affinity`: **6.98%**
4. `reward_match_score`: **0.65%**
5. `debt_burden_proxy` (DTI): **0.55%**

---

## 📂 Repository Structure

```
TwoStage/
├── frontend/                     # React Single Page Application
│   ├── public/index.html
│   ├── src/
│   │   ├── App.js, App.css, index.js
│   │   └── package.json
├── backend/                      # Java Spring Boot 3.2 REST Gateway
│   ├── pom.xml
│   └── src/main/java/com/recommender/backend/
│       ├── BackendApplication.java
│       ├── controller/RecommendationController.java
│       ├── service/RecommendationService.java
│       ├── client/MlServiceClient.java
│       ├── dto/CustomerProfileRequest.java, RecommendationResponse.java, CardRecommendation.java
│       ├── exception/GlobalExceptionHandler.java, MlServiceUnavailableException.java
│       └── config/CorsConfig.java
├── ml-service/                   # Python Machine Learning & RAG Service
│   ├── api/main.py               # FastAPI REST Microservice
│   ├── requirements.txt
│   ├── notebooks/                # 22-section Jupyter walkthrough notebook
│   └── src/
│       ├── data_pipeline.py      # Probabilistic synthetic data generator & quality audit
│       ├── feature_engineering.py# 21 domain financial & interaction features
│       ├── candidate_generation.py# Stage 1 rule-based underwriting filter
│       ├── ranking_model.py      # Benchmark trainer (Heuristic, Logistic, RF, GBDT)
│       ├── retriever.py          # Vector store & semantic search
│       ├── guardrails.py         # Factual verification & hallucination interceptor
│       ├── llm_explainer.py      # Grounded LLM explainer & deterministic fallback
│       ├── evaluation.py         # Ranking metrics (Precision@K, NDCG@K, MAP@K)
│       └── recommender.py        # Two-stage coordinator & hybrid ranker
├── sql/
│   ├── schema.sql                # PostgreSQL DDL with indices and constraints
│   ├── seed.sql                  # Seed data for 20 cards and sample customers
│   └── analytical_queries.sql    # Analytical SQL queries (cohorts, DTI, reach)
├── tests/                        # 14 Unit & Integration Tests (100% Pass)
│   ├── test_features.py
│   ├── test_eligibility.py
│   ├── test_ranking.py
│   ├── test_retrieval.py
│   └── test_guardrails.py
├── docker/                       # Dockerfiles & docker-compose.yml
├── architecture/architecture.md  # Comprehensive architecture & production scaling
└── run_demo.py                   # Automated end-to-end terminal demo
```

---

## 🚀 How to Run the Platform

### Option 1: Automated End-to-End Terminal Demo
Run the complete pipeline (data generation, feature engineering, model training, evaluation, and 3-persona recommendation) in a single script:
```bash
python run_demo.py
```

### Option 2: Run Unit & Integration Test Suite
```bash
python -m unittest discover tests -v
```

### Option 3: Full-Stack Multi-Tier Execution

#### Step 1: Start Python ML Microservice
```bash
cd ml-service
pip install -r requirements.txt
# (Optional: set GEMINI_API_KEY for GenAI explanations)
python api/main.py
```
*Runs on `http://localhost:8000` (Swagger docs at `http://localhost:8000/docs`)*

#### Step 2: Start Java Spring Boot Backend Gateway
```bash
cd backend
mvn spring-boot:run
```
*Runs on `http://localhost:8080`*

#### Step 3: Start React Frontend Application
```bash
cd frontend
npm install
npm start
```
*Runs on `http://localhost:3000`*

---

## 🎓 Technical Interview Defense Package

### A. Resume Project Title
**Personalized Credit Card Recommendation Platform | Python, ML, RAG, Java Spring Boot, React**

### B. 3 High-Impact Resume Bullets
- Architected a two-stage recommendation platform decoupling rule-based underwriting (100% eligibility compliance) from a Gradient Boosted Decision Tree ranking model (NDCG@3: 0.8799, ROC-AUC: 0.9528) across 21 engineered financial and affinity features.
- Engineered a RAG factual grounding layer indexing 20 card fact sheets into a vector document store with automated guardrails preventing LLM hallucinations on annual fees, cashback percentages, and approval guarantees.
- Built an enterprise full-stack architecture with a Java 17 Spring Boot REST API featuring Bean Validation and timeout resilience, integrated with a reactive React frontend and PostgreSQL analytical schema.

### C. 60-Second Elevator Pitch
> *"I built a two-stage credit card recommendation platform. In commercial banking, you cannot rely purely on an unconstrained ML model because financial institutions enforce strict underwriting rules on income and credit score. My system implements Stage 1 rule-based candidate filtering to guarantee 100% compliance, followed by Stage 2 Gradient Boosted ranking across 21 engineered financial features. To explain recommendations, I integrated a RAG vector retrieval layer with automated guardrails that prevent LLM hallucinations on card fees and terms. The entire platform is built with a Java Spring Boot REST backend, a reactive React dashboard, and a PostgreSQL analytical schema."*

### D. Top 15 Technical Interview Questions & Answers

1. **Why use a Two-Stage architecture instead of a single end-to-end ML model?**
   *Answer*: Recommending an ineligible product is a critical risk and compliance failure. A statistical ML model optimizes global utility and can make probabilistic errors on boundary cases. Stage 1 enforces hard underwriting criteria (income, credit score, age), while Stage 2 optimizes personalized ranking utility over eligible candidates.

2. **Why is the task framed as Ranking instead of Classification?**
   *Answer*: Classification only predicts whether an applicant will click or apply ($P(\text{click}) \in [0,1]$), but users view a list of Top-3 cards ordered by relative preference. Ranking metrics like NDCG@K and MAP@K measure ordered utility and reward placing the highest-affinity cards at rank 1.

3. **Why are Precision@K and NDCG@K prioritized over ROC-AUC?**
   *Answer*: ROC-AUC evaluates discrimination across all candidate pairs in the catalog, but users only see the top 3 cards on screen. Precision@3 measures relevance among presented cards, and NDCG@3 penalizes suboptimal ordering within those top positions.

4. **How was the synthetic dataset generated without deterministic bias?**
   *Answer*: We implemented a multi-factor latent preference simulator modeling log-normal incomes, beta-distributed credit scores, Dirichlet spending allocations, DTI debt burdens, fee tolerance thresholds, and Gaussian noise ($\sigma=0.06$) followed by a Bernoulli outcome probability.

5. **How does RAG differ from recommendation?**
   *Answer*: RAG vector search measures semantic text relevance (e.g., matching keywords like "zero forex airport lounge"), whereas the ML model measures financial capacity and category suitability. The hybrid formula combines both ($0.50 \cdot \text{ML} + 0.25 \cdot \text{Pref} + 0.15 \cdot \text{Perks} + 0.10 \cdot \text{RAG}$).

6. **Why did Gradient Boosting outperform Random Forest and Logistic Regression?**
   *Answer*: Gradient Boosting minimizes residuals stage-wise with shallow trees (depth=4) and learning rate shrinkage (0.12), capturing non-linear interactions between income eligibility margins, DTI ratios, and reward category alignments without overfitting.

7. **What happens when an applicant is ineligible for all cards?**
   *Answer*: Stage 1 returns an empty candidate list (`NO_ELIGIBLE_CARDS`) with clear diagnostics (e.g., "Monthly income Rs 12,000 is below Rs 25,000 minimum threshold"), preventing the system from hallucinating an unsuitable card.

8. **How do Guardrails prevent LLM hallucinations?**
   *Answer*: The LLM prompt is injected only with retrieved verified fact sheets. A post-generation regex validator ensures cited fees and cashback rates match the product catalog, strips prohibited terms ("guaranteed approval"), and appends the mandatory educational disclaimer.

9. **Why separate the Python ML service from the Java Spring Boot backend?**
   *Answer*: Python is optimal for ML model training, vector operations, and feature transformations. Java Spring Boot is the enterprise standard for API gateway orchestration, strict typing, high-concurrency request validation, client security, and telemetry.

10. **How does spending_diversity add value as a feature?**
    *Answer*: Using Shannon entropy over normalized category spending, `spending_diversity` distinguishes between category specialists (users who spend 60% on travel) and generalists (balanced spending), steering generalists toward multi-category reward cards.

11. **How would this architecture scale to millions of users in production?**
    *Answer*: Spring Boot and FastAPI services are containerized on AWS ECS/EKS behind an ALB. Candidate card metadata and customer feature vectors are cached in Amazon ElastiCache (Redis) with a 15-minute TTL, while historical logs are persisted in Amazon RDS PostgreSQL.

12. **Where would Apache Spark be used in the enterprise pipeline?**
    *Answer*: Apache Spark runs daily batch jobs over transaction data lakes (S3/Delta Lake) to aggregate monthly category spends, compute rolling DTI metrics, and precompute offline recommendation candidate sets for mobile banking push notifications.

13. **How do you monitor for model drift in production?**
    *Answer*: By tracking Population Stability Index (PSI) on incoming income and credit score distributions ($\text{PSI} > 0.25$ triggers alerting) and Kolmogorov-Smirnov (KS) tests on predicted ranking score distributions.

14. **How are timeout failures between Spring Boot and Python handled?**
    *Answer*: Spring Boot's `RestTemplate` is configured with a 3-second connection timeout and 8-second read timeout. If the Python service is unreachable, `GlobalExceptionHandler` catches `ResourceAccessException` and returns an `HTTP 503 Service Unavailable` with clean diagnostic details.

15. **What are the primary ethical considerations in financial recommendation?**
    *Answer*: Excluding protected demographic attributes (gender, race, religion), auditing proxy variables, maintaining full explainability (model signals vs underwriting criteria vs trade-offs), and explicitly stating that recommendations are educational rather than financial advice.

---

## 🛡 10 Difficult Interviewer Grilling Questions & Defenses

1. *"Isn't your synthetic data just learning your own simulator formulas?"*
   - **Defense**: Synthetic data establishes a controlled experimental benchmark. We incorporated non-linear interaction terms, spending Dirichlet noise, and stochastic Bernoulli sampling. The focus is on the engineering architecture (two-stage decoupling, ranking metrics, RAG fact grounding, and full-stack integration) which mirrors real banking implementations.

2. *"Why not use a multi-arm bandit or reinforcement learning instead of static supervised learning?"*
   - **Defense**: In an offline batch setting with historical logs, supervised ranking (GBDT) provides stable, verifiable baselines. For online production, contextual bandits (e.g. LinUCB or Thompson Sampling) can sit on top of Stage 2 to balance exploration of newly launched credit cards with exploitation of high-converting cards.

3. *"What if an LLM is slow? Won't that increase P99 latency beyond 2 seconds?"*
   - **Defense**: The LLM is decoupled from the recommendation ranking score. If the LLM call times out or is disabled, our deterministic grounded template generator executes in under 2ms with 100% factual accuracy.

4. *"Why not compute embeddings for users and cards and just use cosine similarity for recommendation?"*
   - **Defense**: Cosine similarity in embedding space captures semantic topic similarity, but cannot enforce strict inequality underwriting constraints ($\text{Income} \ge 50k$) or economic optimization (fee vs rewards ROI). Embedding retrieval is suitable for candidate recall, but supervised GBDT is required for ranking precision.

5. *"How do you prevent data leakage in your train/test split?"*
   - **Defense**: We split the dataset by `customer_id` (80% train customers, 20% test customers) rather than randomly splitting interaction rows. This ensures the model is evaluated on completely unseen applicant profiles.

6. *"Why use a PostgreSQL relational database instead of NoSQL MongoDB?"*
   - **Defense**: Financial applications require ACID transactional guarantees, referential integrity between customers and card interactions, and complex multi-table analytical aggregations (e.g. DTI by cohort, conversion rates by tier).

7. *"What happens if an applicant enters zero monthly spending?"*
   - **Defense**: The feature engineering pipeline contains division-by-zero guards (`max(spending, 1.0)`) and sets category affinities to zero while preserving income and creditworthiness scores.

8. *"How do you test the Spring Boot layer without running the Python service?"*
   - **Defense**: Using Mockito unit tests to mock `MlServiceClient` responses and verify Spring Boot validation and business logic in complete isolation.

9. *"Why did you include trade-offs on the frontend?"*
   - **Defense**: In responsible financial UX, highlighting trade-offs (e.g., *"Annual fee Rs 1,200 exceeds your Rs 1,000 preference"*, *"No airport lounge access"*) builds consumer trust and lowers post-issuance churn.

10. *"What would be your Day-1 production deployment checklist?"*
    - **Defense**: 1) Containerize via Docker; 2) Setup CI/CD with automated test gates; 3) Deploy behind API gateway with rate limiting; 4) Configure Redis caching for card catalog; 5) Setup Prometheus/Grafana alerts on P95 latency and 5xx errors; 6) Enable MLflow experiment tracking.

---

## 📜 License & Disclaimers

This project is licensed under the MIT License.
**Disclaimer**: This is an educational project created for machine learning and recommendation systems portfolio demonstration. It does not provide real financial or credit advice.
