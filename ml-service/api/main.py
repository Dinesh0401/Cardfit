"""
FastAPI ML Service — Credit Card Recommendation API
=====================================================

Endpoints:
    POST /recommend - Get personalized credit card recommendations
    GET  /health    - Service health check

WHY FASTAPI:
    FastAPI provides automatic OpenAPI documentation, Pydantic
    validation, async support, and type-safe request/response models.
    It's the standard for ML model serving in Python.

Author: Dinesh
"""

import os
import sys
import warnings

# Suppress known non-fatal platform warnings for clean demo logs
warnings.filterwarnings("ignore", message=".*physical cores.*")
warnings.filterwarnings("ignore", message=".*google.generativeai.*")
warnings.filterwarnings("ignore", message=".*PydanticDeprecatedSince20.*")
warnings.filterwarnings("ignore", message=".*on_event is deprecated.*")

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
os.environ["LOKY_MAX_CPU_COUNT"] = str(os.cpu_count() or 4)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
from pydantic import BaseModel, Field
from typing import List, Optional
import traceback


# ============================================================
# Pydantic Models
# ============================================================

class CustomerProfileRequest(BaseModel):
    """Input schema for customer profile."""
    age: int = Field(..., ge=18, le=100, description="Customer age")
    monthly_income: int = Field(..., gt=0, description="Monthly income in INR")
    employment_type: str = Field(
        default="salaried",
        description="Employment type"
    )
    credit_score: int = Field(..., ge=300, le=900, description="Credit score")
    monthly_spending: int = Field(..., ge=0, description="Total monthly spending")
    grocery_spending: int = Field(default=0, ge=0)
    travel_spending: int = Field(default=0, ge=0)
    dining_spending: int = Field(default=0, ge=0)
    fuel_spending: int = Field(default=0, ge=0)
    online_spending: int = Field(default=0, ge=0)
    existing_loans: int = Field(default=0, ge=0)
    preferred_reward_type: str = Field(
        default="cashback",
        description="Preferred reward type"
    )
    annual_fee_preference: str = Field(
        default="low",
        description="Annual fee preference"
    )
    top_k: int = Field(default=3, ge=1, le=10)

    class Config:
        json_schema_extra = {
            "example": {
                "age": 25,
                "monthly_income": 60000,
                "employment_type": "salaried",
                "credit_score": 750,
                "monthly_spending": 30000,
                "grocery_spending": 5000,
                "travel_spending": 8000,
                "dining_spending": 5000,
                "fuel_spending": 3000,
                "online_spending": 7000,
                "existing_loans": 5000,
                "preferred_reward_type": "travel",
                "annual_fee_preference": "low",
                "top_k": 3
            }
        }


class CardRecommendation(BaseModel):
    """Output schema for a single card recommendation."""
    card_name: str
    card_id: str = ""
    issuer: str = ""
    annual_fee: int = 0
    reward_type: str = ""
    eligibility: str = ""
    ml_score: float = 0.0
    preference_match: float = 0.0
    benefit_match: float = 0.0
    ranking_score: float = 0.0
    rag_score: float = 0.0
    reasons: List[str] = []
    matched_preferences: List[str] = []
    retrieved_facts: List[str] = []
    tradeoffs: List[str] = []
    explanation: str = ""
    explanation_method: str = ""
    confidence: float = 0.0
    shap_values: dict = {}
    disclaimer: str = ""


class RecommendationResponse(BaseModel):
    """Output schema for recommendation API."""
    status: str
    eligible_count: int = 0
    total_cards: int = 0
    top_k: int = 3
    scoring_formula: str = ""
    recommendations: List[CardRecommendation] = []
    rejection_reasons: Optional[List[dict]] = None
    message: Optional[str] = None
    disclaimer: str = ""


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    model_loaded: bool
    cards_loaded: int
    retriever_available: bool


# ============================================================
# Application
# ============================================================

app = FastAPI(
    title="Credit Card Recommendation API",
    description=(
        "AI-powered credit card recommendation service using a "
        "two-stage architecture: rule-based eligibility filtering "
        "followed by ML ranking. This is an educational system "
        "using synthetic data — NOT financial advice."
    ),
    version="1.0.0"
)

# CORS - allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global recommender instance (loaded once at startup)
recommender = None


@app.on_event("startup")
async def startup_event():
    """Initialize the recommendation engine on startup."""
    global recommender

    try:
        from recommender import TwoStageRecommender
        recommender = TwoStageRecommender()
        print("Recommendation engine initialized successfully")
    except Exception as e:
        print(f"WARNING: Failed to initialize recommender: {e}")
        traceback.print_exc()
        recommender = None


@app.get("/")
async def root():
    """Root endpoint providing service status and links to documentation."""
    return {
        "service": "Personalized Credit Card Recommendation ML Service",
        "status": "running",
        "version": "1.0.0",
        "docs_url": "/docs",
        "endpoints": {
            "health": "GET /health",
            "recommend": "POST /recommend",
            "docs": "GET /docs"
        },
        "disclaimer": "Educational system using synthetic data - not financial advice."
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Service health check."""
    if recommender is None:
        return HealthResponse(
            status="degraded",
            model_loaded=False,
            cards_loaded=0,
            retriever_available=False
        )

    return HealthResponse(
        status="healthy",
        model_loaded=recommender.model is not None,
        cards_loaded=len(recommender.cards),
        retriever_available=recommender._retriever is not None
    )


@app.post("/recommend", response_model=RecommendationResponse)
async def recommend(request: CustomerProfileRequest):
    """
    Get personalized credit card recommendations.

    Accepts a customer profile and returns Top-K ranked
    credit card recommendations with explanations.
    """
    if recommender is None:
        raise HTTPException(
            status_code=503,
            detail="Recommendation engine not available. "
                   "Please check server logs."
        )

    try:
        # Convert Pydantic model to dict
        customer_profile = request.model_dump(exclude={"top_k"})

        # Get recommendations
        result = recommender.recommend(
            customer_profile=customer_profile,
            top_k=request.top_k,
            include_explanation=True,
            include_rag=True
        )

        return RecommendationResponse(**result)

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Recommendation failed: {str(e)}"
        )


# ============================================================
# Run Server
# ============================================================

if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("ML_SERVICE_PORT", 8000))
    host = os.environ.get("ML_SERVICE_HOST", "0.0.0.0")

    print(f"Starting ML service on {host}:{port}")
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
