"""
Guardrails — Factual Grounding & Hallucination Prevention
============================================================

WHY GUARDRAILS:
    LLMs can invent plausible-sounding but factually incorrect
    information (hallucination). In financial domains, this is
    dangerous because fabricated fees, cashback rates, or approval
    guarantees could mislead consumers.

    This module validates LLM-generated explanations against the
    verified card catalog and strips any ungrounded claims.

WHAT IS VALIDATED:
    - Annual fees must match the card catalog
    - Cashback rates must match the card catalog
    - No prohibited phrases ("guaranteed approval", "100% approval rate")
    - Mandatory disclaimer is appended
    - Unverifiable claims are replaced with "Insufficient verified information"

WHAT IS NOT CLAIMED:
    - We do NOT claim perfect hallucination prevention
    - We acknowledge that regex-based validation has limitations
    - Production systems would use more sophisticated NLI-based
      verification (e.g., factual consistency scoring)

Author: Dinesh
"""

import re
from typing import Dict, List, Optional


# Prohibited phrases that must never appear in explanations
PROHIBITED_PHRASES = [
    "guaranteed approval",
    "100% approval",
    "guaranteed acceptance",
    "you will be approved",
    "approval is guaranteed",
    "definitely get approved",
    "certain to be approved",
    "assured approval",
    "financial advice",
    "invest in",
    "you should buy",
    "we recommend you apply",
    "this is the best card for you",
]

# Mandatory disclaimer
DISCLAIMER = (
    "Disclaimer: This is an experimental recommendation system "
    "using synthetic data for educational purposes. These recommendations "
    "are NOT financial advice. Please consult your bank or financial "
    "advisor before applying for any credit card."
)


def validate_explanation(
    explanation: str,
    card_facts: Dict,
    card_catalog: Dict[str, Dict] = None
) -> Dict:
    """
    Validate an LLM-generated explanation against verified facts.

    Args:
        explanation: Generated explanation text
        card_facts: Verified card facts dictionary for the specific card
        card_catalog: Full card catalog for cross-referencing

    Returns:
        Dictionary with:
        - validated_explanation: Cleaned explanation text
        - violations: List of detected violations
        - is_grounded: Whether the explanation passes all checks
        - confidence: Confidence in grounding (0-1)
    """
    violations = []
    cleaned = explanation

    # Check 1: Prohibited phrases
    for phrase in PROHIBITED_PHRASES:
        if phrase.lower() in cleaned.lower():
            violations.append(f"Prohibited phrase detected: '{phrase}'")
            # Replace the prohibited phrase
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            cleaned = pattern.sub("[removed - unverifiable claim]", cleaned)

    # Check 2: Verify annual fee claims
    if card_facts.get("annual_fee") is not None:
        actual_fee = card_facts["annual_fee"]
        # Look for fee mentions in the text
        fee_patterns = [
            r'annual\s+fee\s+(?:of\s+)?(?:Rs\.?\s*)?(\d[\d,]*)',
            r'(?:Rs\.?\s*)(\d[\d,]*)\s+annual\s+fee',
            r'fee\s+(?:is\s+)?(?:Rs\.?\s*)?(\d[\d,]*)',
        ]
        for pattern in fee_patterns:
            matches = re.findall(pattern, cleaned, re.IGNORECASE)
            for match in matches:
                claimed_fee = int(match.replace(",", ""))
                if claimed_fee != actual_fee:
                    violations.append(
                        f"Fee mismatch: claimed Rs {claimed_fee}, "
                        f"actual Rs {actual_fee}"
                    )
                    cleaned = cleaned.replace(
                        match,
                        str(actual_fee)
                    )

    # Check 3: Verify cashback rate claims
    if card_facts.get("cashback_rate") is not None:
        actual_rate = card_facts["cashback_rate"]
        rate_patterns = [
            r'(\d+(?:\.\d+)?)\s*%\s*(?:cashback|cash\s*back)',
            r'cashback\s+(?:of\s+)?(\d+(?:\.\d+)?)\s*%',
        ]
        for pattern in rate_patterns:
            matches = re.findall(pattern, cleaned, re.IGNORECASE)
            for match in matches:
                claimed_rate = float(match)
                if abs(claimed_rate - actual_rate) > 0.01:
                    violations.append(
                        f"Cashback rate mismatch: claimed {claimed_rate}%, "
                        f"actual {actual_rate}%"
                    )

    # Check 4: Verify credit score claims
    if card_facts.get("minimum_credit_score") is not None:
        actual_cs = card_facts["minimum_credit_score"]
        cs_patterns = [
            r'(?:minimum|min)\s+credit\s+score\s+(?:of\s+)?(\d+)',
            r'credit\s+score\s+(?:of\s+)?(\d+)\s+(?:or\s+)?(?:above|higher|more)',
        ]
        for pattern in cs_patterns:
            matches = re.findall(pattern, cleaned, re.IGNORECASE)
            for match in matches:
                claimed_cs = int(match)
                if claimed_cs != actual_cs:
                    violations.append(
                        f"Credit score requirement mismatch: claimed {claimed_cs}, "
                        f"actual {actual_cs}"
                    )

    # Determine grounding confidence
    if len(violations) == 0:
        confidence = 0.95  # High but not 100% — regex has limits
    elif len(violations) <= 2:
        confidence = 0.6
    else:
        confidence = 0.3

    # Ensure disclaimer is present
    if DISCLAIMER not in cleaned:
        cleaned = cleaned.rstrip() + "\n\n" + DISCLAIMER

    return {
        "validated_explanation": cleaned,
        "violations": violations,
        "is_grounded": len(violations) == 0,
        "confidence": confidence,
    }


def apply_guardrails_to_recommendations(
    recommendations: List[Dict],
    card_catalog: Dict[str, Dict]
) -> List[Dict]:
    """
    Apply guardrails to all recommendations in a response.

    Args:
        recommendations: List of recommendation dicts
        card_catalog: Card catalog indexed by card_id

    Returns:
        List of recommendations with validated explanations
    """
    validated = []

    for rec in recommendations:
        card_id = rec.get("card_id", "")
        card_facts = card_catalog.get(card_id, {})

        if "explanation" in rec and rec["explanation"]:
            validation = validate_explanation(
                rec["explanation"],
                card_facts,
                card_catalog
            )
            rec["explanation"] = validation["validated_explanation"]
            rec["grounding_confidence"] = validation["confidence"]
            rec["grounding_violations"] = validation["violations"]
        else:
            rec["explanation"] = "Insufficient verified information available."
            rec["grounding_confidence"] = 0.0
            rec["grounding_violations"] = []

        # Always add disclaimer
        rec["disclaimer"] = DISCLAIMER

        validated.append(rec)

    return validated


def build_card_catalog_dict(cards_df) -> Dict[str, Dict]:
    """
    Convert card DataFrame to a dictionary indexed by card_id.

    Args:
        cards_df: Credit card catalog DataFrame

    Returns:
        Dict mapping card_id → card facts dict
    """
    catalog = {}
    for _, card in cards_df.iterrows():
        catalog[card["card_id"]] = card.to_dict()
    return catalog
