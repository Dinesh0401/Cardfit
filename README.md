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


<img width="1624" height="921" alt="Screenshot 2026-08-31 132536" src="https://github.com/user-attachments/assets/7fd7541d-5083-4074-b478-e91027779dd1" />
<img width="1398" height="1000" alt="Screenshot 2026-08-31 141053" src="https://github.com/user-attachments/assets/299e2c7d-85b4-44cc-ac82-15e35ce7d8b1" />
<img width="1353" height="692" alt="Screenshot 2026-08-31 141041" src="https://github.com/user-attachments/assets/373d221f-cc14-46d4-bdbb-4be7b67945ad" />
<img width="1395" height="716" alt="Screenshot 2026-08-31 141029" src="https://github.com/user-attachments/assets/a5c8636a-c344-4e25-99d6-aff035d200d4" />
<img width="1528" height="926" alt="Screenshot 2026-08-31 141016" src="https://github.com/user-attachments/assets/5ce6bcbc-2a38-4d29-b1a2-e397be147b02" />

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


## 📜 License & Disclaimers

This project is licensed under the MIT License.
**Disclaimer**: This is an educational project created for machine learning and recommendation systems portfolio demonstration. It does not provide real financial or credit advice.
