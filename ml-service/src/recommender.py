"""
Recommender — Two-Stage Recommendation Engine
================================================

Orchestrates the complete recommendation pipeline:

    Customer Profile
           ↓
    Stage 1: Candidate Generation (Hard Eligibility)
           ↓
    Stage 2: ML Ranking (Feature Construction → Scoring)
           ↓
    RAG Evidence Retrieval
           ↓
    Hybrid Scoring
           ↓
    LLM Explanation + Guardrails
           ↓
    Top-K Recommendations

HYBRID SCORING FORMULA:
    final_score = 0.50 × ML_score
                + 0.25 × preference_match
                + 0.15 × benefit_match
                + 0.10 × RAG_relevance

    Subject to hard eligibility constraints (Stage 1).

    This formula is documented and transparent. Each weight was
    chosen to prioritize ML-based financial suitability while
    incorporating preference alignment and evidence signals.

    Weight rationale:
    - 0.50 ML: Financial suitability is the primary signal
    - 0.25 Preference: Customer's stated preferences matter
    - 0.15 Benefits: Card-specific benefit alignment
    - 0.10 RAG: Semantic evidence relevance (secondary signal)

Author: Dinesh
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import joblib
from typing import Dict, List, Optional

sys.path.insert(0, os.path.dirname(__file__))

from candidate_generation import filter_eligible_cards
from feature_scaling import FEATURE_SCHEMA_VERSION
from feature_engineering import (
    compute_customer_features, compute_interaction_features,
    FEATURE_COLUMNS
)
from guardrails import (
    validate_explanation, build_card_catalog_dict,
    apply_guardrails_to_recommendations, DISCLAIMER
)
from llm_explainer import (
    generate_llm_explanation, generate_tradeoffs
)


class TwoStageRecommender:
    """
    Two-stage credit card recommendation engine.

    Stage 1: Rule-based candidate generation (eligibility filtering)
    Stage 2: ML-based ranking with hybrid scoring
    """

    # Hybrid scoring weights
    W_ML = 0.50
    W_PREFERENCE = 0.25
    W_BENEFIT = 0.15
    W_RAG = 0.10

    def __init__(
        self,
        model_path: str = None,
        cards_path: str = None
    ):
        """
        Initialize the recommender.

        Args:
            model_path: Path to the serialized ML model (.pkl)
            cards_path: Path to credit_cards.csv
        """
        base_dir = os.path.join(os.path.dirname(__file__), "..")

        # Load ML model
        if model_path is None:
            model_path = os.path.join(base_dir, "models", "best_ranking_model.pkl")

        self.model = None
        self.model_metadata = {}
        meta_path = os.path.join(os.path.dirname(model_path), "model_metadata.json")
        if os.path.exists(model_path) and os.path.exists(meta_path):
            with open(meta_path, encoding="utf-8") as f:
                metadata = json.load(f)
            if (metadata.get("feature_schema_version") == FEATURE_SCHEMA_VERSION
                    and metadata.get("feature_columns") == FEATURE_COLUMNS):
                # Only load trusted local artifacts; never deserialize user uploads.
                self.model = joblib.load(model_path)
                self.model_metadata = metadata
                print(f"Loaded model from {model_path}")
            else:
                print("WARNING: incompatible feature schema; using heuristic fallback.")
        else:
            print("WARNING: missing model or metadata; using heuristic fallback.")

        # Load card catalog
        if cards_path is None:
            cards_path = os.path.join(base_dir, "data", "raw", "credit_cards.csv")

        if os.path.exists(cards_path):
            self.cards = pd.read_csv(cards_path)
            self.card_catalog = build_card_catalog_dict(self.cards)
            print(f"Loaded {len(self.cards)} cards from catalog")
        else:
            self.cards = pd.DataFrame()
            self.card_catalog = {}
            print(f"WARNING: Cards not found at {cards_path}.")

        # Initialize retriever (lazy)
        self._retriever = None

    def _get_retriever(self):
        """Lazy-initialize and index the retriever."""
        if self._retriever is None:
            try:
                from retriever import get_retriever, SimpleKeywordRetriever
                self._retriever = get_retriever()
                if len(self.cards) > 0:
                    try:
                        self._retriever.index_cards(self.cards)
                    except Exception as e:
                        print(f"INFO: Vector indexing failed ({e}). Switching to lightweight TF-IDF retriever.")
                        self._retriever = SimpleKeywordRetriever()
                        self._retriever.index_cards(self.cards)
            except Exception as e:
                print(f"WARNING: Retriever initialization failed: {e}")
                from retriever import SimpleKeywordRetriever
                self._retriever = SimpleKeywordRetriever()
                if len(self.cards) > 0:
                    self._retriever.index_cards(self.cards)
        return self._retriever

    def recommend(
        self,
        customer_profile: dict,
        top_k: int = 3,
        include_explanation: bool = True,
        include_rag: bool = True
    ) -> Dict:
        """
        Generate Top-K credit card recommendations.

        Pipeline:
        1. Eligibility filtering (Stage 1)
        2. Feature construction
        3. ML scoring (Stage 2)
        4. RAG evidence retrieval
        5. Hybrid scoring
        6. Explanation + guardrails
        7. Return Top-K

        Args:
            customer_profile: Customer profile dictionary
            top_k: Number of recommendations to return
            include_explanation: Whether to generate LLM explanations
            include_rag: Whether to include RAG evidence

        Returns:
            Dict with recommendations, eligibility summary, and metadata
        """
        if len(self.cards) == 0:
            return {
                "status": "ERROR",
                "message": "Card catalog not loaded.",
                "recommendations": [],
            }

        # ── Stage 1: Candidate Generation ──
        eligible_cards, rejection_reasons = filter_eligible_cards(
            customer_profile, self.cards
        )

        if len(eligible_cards) == 0:
            return {
                "status": "NO_ELIGIBLE_CARDS",
                "message": "No credit cards match your eligibility criteria.",
                "eligible_count": 0,
                "total_cards": len(self.cards),
                "rejection_reasons": rejection_reasons,
                "recommendations": [],
                "disclaimer": DISCLAIMER,
            }

        # ── Stage 2: Feature Construction & ML Ranking ──
        customer_dict = dict(customer_profile)
        if "customer_id" not in customer_dict:
            customer_dict["customer_id"] = "QUERY"
        customer_df = pd.DataFrame([customer_dict])
        customer_enriched = compute_customer_features(customer_df)

        # Create pseudo-interactions for scoring
        scored_cards = []
        for _, card in eligible_cards.iterrows():
            pseudo_interaction = pd.DataFrame([{
                "customer_id": customer_dict["customer_id"],
                "card_id": card["card_id"],
                "interaction": 0,
                "preference_score": 0,
            }])

            features_df = compute_interaction_features(
                customer_enriched, pd.DataFrame([card]), pseudo_interaction
            )

            # Get ML score
            if self.model is not None:
                feature_input = features_df[FEATURE_COLUMNS]
                try:
                    proba = self.model.predict_proba(feature_input)
                    ml_score = float(proba[0][1]) if proba.ndim == 2 else float(proba[0])
                except Exception:
                    ml_score = float(features_df["overall_card_affinity"].iloc[0])
            else:
                ml_score = float(features_df["overall_card_affinity"].iloc[0])

            # Get component scores for hybrid formula
            preference_match = float(features_df["reward_match_score"].iloc[0])
            benefit_match = float(features_df["benefit_match_score"].iloc[0])

            scored_cards.append({
                "card": card.to_dict(),
                "ml_score": ml_score,
                "preference_match": preference_match,
                "benefit_match": benefit_match,
                "features": features_df[FEATURE_COLUMNS].iloc[0].to_dict(),
            })

        # ── RAG Evidence Retrieval ──
        rag_scores = {}
        rag_evidence = {}

        if include_rag:
            retriever = self._get_retriever()
            if retriever is not None:
                try:
                    results = retriever.search_for_customer(
                        customer_profile, top_k=len(eligible_cards)
                    )
                    for r in results:
                        rag_scores[r["card_id"]] = r["similarity_score"]
                        rag_evidence[r["card_id"]] = r["document"]
                except Exception as e:
                    print(f"RAG retrieval failed: {e}")

        # ── Hybrid Scoring ──
        for card_info in scored_cards:
            card_id = card_info["card"]["card_id"]
            rag_score = rag_scores.get(card_id, 0.0)

            # Apply hybrid formula
            ranking_score = (
                self.W_ML * card_info["ml_score"] +
                self.W_PREFERENCE * card_info["preference_match"] +
                self.W_BENEFIT * card_info["benefit_match"] +
                self.W_RAG * rag_score
            )

            card_info["rag_score"] = rag_score
            card_info["ranking_score"] = round(ranking_score, 4)

        # Sort by ranking score
        scored_cards.sort(key=lambda x: x["ranking_score"], reverse=True)

        # ── Build Top-K Recommendations ──
        recommendations = []

        for card_info in scored_cards[:top_k]:
            card = card_info["card"]
            card_id = card["card_id"]
            card_facts = self.card_catalog.get(card_id, card)

            # Generate reasons (model signals + eligibility)
            reasons = self._generate_reasons(customer_profile, card_info)
            matched_preferences = self._get_matched_preferences(
                customer_profile, card
            )
            tradeoffs = generate_tradeoffs(customer_profile, card_facts)
            retrieved_facts = self._format_retrieved_facts(card_facts)

            # Generate explanation
            explanation_text = ""
            explanation_method = "none"

            if include_explanation:
                ml_signals = {
                    "ml_score": card_info["ml_score"],
                    "ranking_score": card_info["ranking_score"],
                    "top_features": reasons[:3],
                }

                evidence_texts = []
                if card_id in rag_evidence:
                    evidence_texts.append(rag_evidence[card_id])

                explanation_result = generate_llm_explanation(
                    customer_profile, card_facts,
                    ml_signals, evidence_texts
                )
                explanation_text = explanation_result["explanation"]
                explanation_method = explanation_result["method"]

                # Apply guardrails
                validation = validate_explanation(
                    explanation_text, card_facts, self.card_catalog
                )
                explanation_text = validation["validated_explanation"]

            # Compute SHAP-based feature importance for UI visualization
            shap_values = {}
            if self.model_metadata and "permutation_importances" in self.model_metadata:
                for imp in self.model_metadata["permutation_importances"][:7]:
                    feat = imp["feature"]
                    # Approximate local contribution by scaling global importance
                    val = card_info["features"].get(feat, 0.0)
                    if isinstance(val, (int, float)):
                        shap_values[feat] = round(float(imp["importance_mean"]) * max(0.1, abs(val)), 4)
                    else:
                        shap_values[feat] = round(float(imp["importance_mean"]), 4)
            
            # Normalize shap values to sum to 100 for easy plotting
            total_shap = sum(shap_values.values()) if shap_values else 1.0
            if total_shap > 0:
                shap_values = {k: round((v / total_shap) * 100, 2) for k, v in shap_values.items()}

            rec = {
                "card_name": card.get("card_name", "Unknown"),
                "card_id": card_id,
                "issuer": card.get("issuer", "Unknown"),
                "annual_fee": card.get("annual_fee", 0),
                "reward_type": card.get("reward_type", ""),
                "eligibility": "ELIGIBLE",
                "ml_score": round(card_info["ml_score"], 4),
                "preference_match": round(card_info["preference_match"], 4),
                "benefit_match": round(card_info["benefit_match"], 4),
                "ranking_score": card_info["ranking_score"],
                "rag_score": round(card_info.get("rag_score", 0), 4),
                "reasons": reasons,
                "matched_preferences": matched_preferences,
                "retrieved_facts": retrieved_facts,
                "tradeoffs": tradeoffs,
                "explanation": explanation_text,
                "explanation_method": explanation_method,
                "confidence": round(card_info["ml_score"], 2),
                "shap_values": shap_values,
                "disclaimer": DISCLAIMER,
            }

            recommendations.append(rec)

        return {
            "status": "SUCCESS",
            "eligible_count": len(eligible_cards),
            "total_cards": len(self.cards),
            "top_k": top_k,
            "scoring_formula": (
                f"final_score = {self.W_ML}×ML + {self.W_PREFERENCE}×Pref "
                f"+ {self.W_BENEFIT}×Benefit + {self.W_RAG}×RAG"
            ),
            "recommendations": recommendations,
            "disclaimer": DISCLAIMER,
        }

    def _generate_reasons(self, customer: dict, card_info: dict) -> List[str]:
        """Generate human-readable reasons for the recommendation."""
        reasons = []
        card = card_info["card"]
        features = card_info["features"]

        # Reward match
        if features.get("reward_match_score", 0) > 0.5:
            reasons.append(
                f"Matches your {customer.get('preferred_reward_type', '')} "
                f"reward preference"
            )

        # Income eligibility
        income_margin = features.get("income_eligibility", 0)
        if income_margin > 0.8:
            reasons.append("Strong income eligibility margin")

        # Credit score eligibility
        cs_margin = features.get("credit_score_eligibility", 0)
        if cs_margin > 0.8:
            reasons.append("Strong credit score eligibility")

        # Spending alignment
        if features.get("travel_match", 0) > 0.3:
            reasons.append("Aligns with your travel spending pattern")
        if features.get("dining_match", 0) > 0.3:
            reasons.append("Aligns with your dining spending pattern")
        if features.get("fuel_match", 0) > 0.3:
            reasons.append("Aligns with your fuel spending pattern")
        if features.get("shopping_match", 0) > 0.3:
            reasons.append("Aligns with your online shopping pattern")

        # Fee affordability
        if features.get("fee_affordability", 0) > 0.8:
            reasons.append("Annual fee within your preference range")

        # Overall
        if card_info["ml_score"] > 0.7:
            reasons.append("High ML suitability score")

        return reasons if reasons else ["General profile match"]

    def _get_matched_preferences(self, customer: dict, card: dict) -> List[str]:
        """List preferences that match between customer and card."""
        matches = []

        if customer.get("preferred_reward_type") == card.get("reward_type"):
            matches.append(f"Reward type: {card.get('reward_type')}")

        fee_pref = customer.get("annual_fee_preference", "low")
        fee_thresholds = {"zero_fee": 0, "low": 1000, "medium": 3000, "high": 10000}
        threshold = fee_thresholds.get(fee_pref, 1000)
        if card.get("annual_fee", 0) <= threshold:
            matches.append(f"Fee within {fee_pref} preference")

        if card.get("lounge_access", "none") != "none":
            if customer.get("travel_spending", 0) > 5000:
                matches.append("Lounge access for travel")

        return matches

    def _format_retrieved_facts(self, card_facts: dict) -> List[str]:
        """Format card facts as readable strings."""
        facts = []

        facts.append(f"Annual fee: Rs {card_facts.get('annual_fee', 'N/A')}")
        facts.append(f"Cashback rate: {card_facts.get('cashback_rate', 'N/A')}%")
        facts.append(f"Reward type: {card_facts.get('reward_type', 'N/A')}")

        if card_facts.get("travel_benefits", "none") != "none":
            facts.append(f"Travel: {card_facts['travel_benefits']}")
        if card_facts.get("dining_benefits", "none") != "none":
            facts.append(f"Dining: {card_facts['dining_benefits']}")
        if card_facts.get("fuel_benefits", "none") != "none":
            facts.append(f"Fuel: {card_facts['fuel_benefits']}")
        if card_facts.get("lounge_access", "none") != "none":
            facts.append(f"Lounge: {card_facts['lounge_access']}")
        if card_facts.get("welcome_bonus"):
            facts.append(f"Welcome bonus: {card_facts['welcome_bonus']}")

        return facts
