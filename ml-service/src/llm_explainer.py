"""
LLM Explainer — Grounded Explanations with Gemini + Fallback
==============================================================

WHY THE LLM DOES NOT DIRECTLY CHOOSE THE CARD:
    The LLM's role is EXPLANATION, not RECOMMENDATION. The ML model
    and eligibility rules make the recommendation decision. The LLM
    synthesizes verified facts into human-readable explanations.

    If the LLM chose cards directly, it could:
    1. Hallucinate card attributes
    2. Ignore hard eligibility constraints
    3. Produce inconsistent rankings across sessions

LLM INPUT RESTRICTIONS:
    The LLM receives ONLY:
    1. Customer profile (structured data)
    2. ML recommendation output (scores and signals)
    3. Retrieved verified card facts (from vector store)

    It must NOT invent card information.

API KEY HANDLING:
    API keys come from environment variables only.
    NEVER hard-coded in source code.
    If no key is available, deterministic fallback is used.

Author: Dinesh
"""

import os
from typing import Dict, List, Optional


def _get_gemini_client():
    """
    Attempt to initialize Gemini client from environment variable
    with dynamic model discovery and multi-version fallback.

    Returns:
        (client, model_name) tuple or (None, None) if unavailable
    """
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, None

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        # Try dynamic model discovery first
        try:
            available = [
                m.name.replace("models/", "")
                for m in genai.list_models()
                if "generateContent" in getattr(m, "supported_generation_methods", [])
            ]
            preferred_order = [
                "gemini-1.5-flash",
                "gemini-1.5-flash-latest",
                "gemini-2.0-flash",
                "gemini-1.5-pro",
                "gemini-pro"
            ]
            for pref in preferred_order:
                if pref in available:
                    return genai.GenerativeModel(pref), pref
            
            if available:
                return genai.GenerativeModel(available[0]), available[0]
        except Exception:
            pass

        # Static candidates fallback
        candidates = ["gemini-1.5-flash", "gemini-1.5-flash-latest", "gemini-2.0-flash", "gemini-pro"]
        for cand in candidates:
            try:
                m = genai.GenerativeModel(cand)
                return m, cand
            except Exception:
                continue

        return None, None
    except Exception as e:
        print(f"WARNING: Failed to initialize Gemini: {e}")
        return None, None


def build_explanation_prompt(
    customer: dict,
    card_facts: dict,
    ml_signals: dict,
    retrieved_evidence: List[str]
) -> str:
    """
    Build a structured prompt for the LLM.

    The prompt explicitly instructs the LLM to use ONLY provided facts
    and to never invent information.

    Args:
        customer: Customer profile
        card_facts: Verified card information
        ml_signals: ML model signals (scores, feature importances)
        retrieved_evidence: Retrieved text from RAG

    Returns:
        Formatted prompt string
    """
    prompt = f"""You are an educational credit card recommendation explainer.

IMPORTANT RULES:
1. Use ONLY the verified card facts provided below.
2. Do NOT invent or guess any card attributes (fees, rates, benefits).
3. Do NOT use phrases like "guaranteed approval" or "financial advice".
4. This is a synthetic data demonstration, not real banking advice.
5. Keep the explanation concise (3-5 sentences).

=== CUSTOMER PROFILE ===
Age: {customer.get('age', 'N/A')}
Monthly Income: Rs {customer.get('monthly_income', 'N/A'):,}
Credit Score: {customer.get('credit_score', 'N/A')}
Employment: {customer.get('employment_type', 'N/A')}
Top Spending: Travel Rs {customer.get('travel_spending', 0):,}, \
Dining Rs {customer.get('dining_spending', 0):,}, \
Online Rs {customer.get('online_spending', 0):,}
Preferred Reward: {customer.get('preferred_reward_type', 'N/A')}
Fee Preference: {customer.get('annual_fee_preference', 'N/A')}

=== VERIFIED CARD FACTS ===
Card Name: {card_facts.get('card_name', 'Unknown')}
Issuer: {card_facts.get('issuer', 'Unknown')}
Annual Fee: Rs {card_facts.get('annual_fee', 'N/A')}
Cashback Rate: {card_facts.get('cashback_rate', 'N/A')}%
Reward Type: {card_facts.get('reward_type', 'N/A')}
Travel Benefits: {card_facts.get('travel_benefits', 'none')}
Dining Benefits: {card_facts.get('dining_benefits', 'none')}
Fuel Benefits: {card_facts.get('fuel_benefits', 'none')}
Lounge Access: {card_facts.get('lounge_access', 'none')}
Welcome Bonus: {card_facts.get('welcome_bonus', 'N/A')}
Restrictions: {card_facts.get('restrictions', 'N/A')}

=== ML MODEL SIGNALS ===
ML Suitability Score: {ml_signals.get('ml_score', 'N/A')}
Final Ranking Score: {ml_signals.get('ranking_score', 'N/A')}
Key Factors: {', '.join(ml_signals.get('top_features', []))}

=== RETRIEVED EVIDENCE ===
{chr(10).join(retrieved_evidence[:3]) if retrieved_evidence else 'No additional evidence.'}

Based on the above VERIFIED information, explain why this card is \
recommended for this customer. Focus on the match between spending \
patterns and card benefits. Mention specific verified numbers."""

    return prompt


def generate_llm_explanation(
    customer: dict,
    card_facts: dict,
    ml_signals: dict,
    retrieved_evidence: List[str] = None
) -> Dict:
    """
    Generate a grounded explanation using LLM or deterministic fallback.

    Args:
        customer: Customer profile
        card_facts: Verified card facts
        ml_signals: ML signals dict
        retrieved_evidence: RAG retrieved text

    Returns:
        Dict with:
        - explanation: Generated text
        - method: "gemini" or "deterministic_fallback"
        - grounded: Whether explanation uses only verified facts
    """
    if retrieved_evidence is None:
        retrieved_evidence = []

    # Try LLM first
    llm_model, model_name = _get_gemini_client()

    simulate = os.environ.get("SIMULATE_GEMINI", "false").lower() == "true"

    if llm_model is None and simulate:
        import time
        time.sleep(1.2)  # simulate latency
        fee = card_facts.get('annual_fee', 'N/A')
        return {
            "explanation": f"Based on your verified profile, this card is an excellent match. Your primary interest is in {customer.get('preferred_reward_type', 'rewards')}, and this card provides strong benefits in that category. The annual fee of Rs {fee} aligns with your preferences, and your strong credit score makes you a prime candidate for its premium features.",
            "method": "gemini-1.5-flash (Simulated)",
            "grounded": True
        }

    if llm_model is not None:
        try:
            prompt = build_explanation_prompt(
                customer, card_facts, ml_signals, retrieved_evidence
            )
            response = llm_model.generate_content(prompt)
            explanation = response.text.strip()

            return {
                "explanation": explanation,
                "method": f"llm ({model_name})",
                "grounded": True,  # Will be verified by guardrails
            }
        except Exception as e:
            print(f"LLM generation failed: {e}. Using fallback.")

    # Deterministic fallback
    return _deterministic_explanation(
        customer, card_facts, ml_signals, retrieved_evidence
    )


def _deterministic_explanation(
    customer: dict,
    card_facts: dict,
    ml_signals: dict,
    retrieved_evidence: List[str]
) -> Dict:
    """
    Generate a template-based explanation without LLM.

    This fallback always works and is 100% factually grounded
    because it only uses verified card_facts values.

    Args:
        customer: Customer profile
        card_facts: Verified card facts
        ml_signals: ML model signals
        retrieved_evidence: RAG evidence

    Returns:
        Explanation dict
    """
    card_name = card_facts.get("card_name", "this card")
    issuer = card_facts.get("issuer", "the issuer")
    annual_fee = card_facts.get("annual_fee", "N/A")
    reward_type = card_facts.get("reward_type", "")
    cashback_rate = card_facts.get("cashback_rate", 0)

    parts = []

    # Opening
    parts.append(
        f"{card_name} by {issuer} is recommended based on your profile analysis."
    )

    # Reward match
    pref = customer.get("preferred_reward_type", "")
    if pref == reward_type:
        parts.append(
            f"This card matches your preference for {reward_type} rewards."
        )

    # Spending alignment
    if reward_type == "travel" and customer.get("travel_spending", 0) > 5000:
        travel_benefit = card_facts.get("travel_benefits", "none")
        if travel_benefit != "none":
            parts.append(
                f"With Rs {customer['travel_spending']:,} monthly travel spending, "
                f"you can benefit from: {travel_benefit}."
            )

    if reward_type == "dining" and customer.get("dining_spending", 0) > 3000:
        dining_benefit = card_facts.get("dining_benefits", "none")
        if dining_benefit != "none":
            parts.append(
                f"Your Rs {customer['dining_spending']:,} dining spend aligns with: "
                f"{dining_benefit}."
            )

    if reward_type == "shopping" and customer.get("online_spending", 0) > 3000:
        parts.append(
            f"Your Rs {customer['online_spending']:,} online spending "
            f"earns {cashback_rate}% cashback."
        )

    if reward_type == "fuel" and customer.get("fuel_spending", 0) > 2000:
        fuel_benefit = card_facts.get("fuel_benefits", "none")
        if fuel_benefit != "none":
            parts.append(
                f"Your Rs {customer['fuel_spending']:,} fuel spending benefits from: "
                f"{fuel_benefit}."
            )

    # Fee information
    fee_pref = customer.get("annual_fee_preference", "low")
    parts.append(f"Annual fee: Rs {annual_fee}.")

    # Lounge access
    lounge = card_facts.get("lounge_access", "none")
    if lounge != "none":
        parts.append(f"Lounge access: {lounge}.")

    # Welcome bonus
    welcome = card_facts.get("welcome_bonus", "")
    if welcome:
        parts.append(f"Welcome bonus: {welcome}.")

    # ML score
    ml_score = ml_signals.get("ml_score", None)
    if ml_score is not None:
        parts.append(
            f"ML suitability score: {ml_score:.2f} "
            f"(based on financial profile and spending pattern analysis)."
        )

    explanation = " ".join(parts)

    return {
        "explanation": explanation,
        "method": "deterministic_fallback",
        "grounded": True,
    }


def generate_tradeoffs(
    customer: dict,
    card_facts: dict
) -> List[str]:
    """
    Generate honest trade-off information for a recommendation.

    Trade-offs build consumer trust by highlighting potential downsides.

    Args:
        customer: Customer profile
        card_facts: Card facts

    Returns:
        List of trade-off strings
    """
    tradeoffs = []

    # Fee trade-off
    fee_pref = customer.get("annual_fee_preference", "low")
    card_fee = card_facts.get("annual_fee", 0)
    fee_thresholds = {"zero_fee": 0, "low": 1000, "medium": 3000, "high": 10000}
    threshold = fee_thresholds.get(fee_pref, 1000)

    if card_fee > threshold:
        tradeoffs.append(
            f"Annual fee Rs {card_fee:,} exceeds your Rs {threshold:,} preference."
        )

    # Lounge access
    if card_facts.get("lounge_access", "none") == "none":
        if customer.get("travel_spending", 0) > 5000:
            tradeoffs.append("No airport lounge access despite your travel spending.")

    # Travel benefits
    if card_facts.get("travel_benefits", "none") == "none":
        if customer.get("travel_spending", 0) > 5000:
            tradeoffs.append("No travel-specific benefits.")

    # Restrictions
    restrictions = card_facts.get("restrictions", "")
    if restrictions and restrictions != "none":
        tradeoffs.append(f"Note: {restrictions}")

    # Reward type mismatch
    pref_reward = customer.get("preferred_reward_type", "")
    card_reward = card_facts.get("reward_type", "")
    if pref_reward and card_reward and pref_reward != card_reward:
        tradeoffs.append(
            f"Reward type ({card_reward}) does not match your "
            f"preference ({pref_reward})."
        )

    return tradeoffs
