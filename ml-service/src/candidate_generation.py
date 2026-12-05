"""
Candidate Generation — Stage 1 of Two-Stage Recommender
=========================================================

Implements hard eligibility filtering based on underwriting rules.

WHY ELIGIBILITY BEFORE ML RANKING:
    In banking, underwriting criteria (minimum income, credit score
    thresholds) are non-negotiable legal and risk constraints. A pure
    ML model optimizes utility via probability and can make errors on
    boundary cases. Stage 1 guarantees 100% compliance by pruning
    ineligible cards before ML scoring.

    The ML model must NEVER override known hard eligibility constraints.

Author: Dinesh
"""

import pandas as pd
from typing import List, Dict, Tuple


def filter_eligible_cards(
    customer: dict,
    cards: pd.DataFrame
) -> Tuple[pd.DataFrame, List[Dict]]:
    """
    Stage 1: Filter cards based on hard eligibility constraints.

    Hard constraints:
    1. Customer monthly income >= card minimum income
    2. Customer credit score >= card minimum credit score

    Args:
        customer: Customer profile dictionary with keys:
            - monthly_income (int)
            - credit_score (int)
            - employment_type (str)
        cards: Credit card catalog DataFrame

    Returns:
        Tuple of:
        - eligible_cards: DataFrame of cards passing all constraints
        - rejection_reasons: List of dicts with card_id and reasons
    """
    eligible_cards = []
    rejection_reasons = []

    for _, card in cards.iterrows():
        reasons = []

        # Rule 1: Income requirement
        if customer["monthly_income"] < card["minimum_income"]:
            reasons.append(
                f"Monthly income Rs {customer['monthly_income']:,} is below "
                f"minimum requirement of Rs {card['minimum_income']:,}"
            )

        # Rule 2: Credit score requirement
        if customer["credit_score"] < card["minimum_credit_score"]:
            reasons.append(
                f"Credit score {customer['credit_score']} is below "
                f"minimum requirement of {card['minimum_credit_score']}"
            )

        if reasons:
            rejection_reasons.append({
                "card_id": card["card_id"],
                "card_name": card["card_name"],
                "reasons": reasons
            })
        else:
            eligible_cards.append(card)

    eligible_df = pd.DataFrame(eligible_cards) if eligible_cards else pd.DataFrame()

    return eligible_df, rejection_reasons


def get_eligibility_summary(
    customer: dict,
    cards: pd.DataFrame
) -> Dict:
    """
    Generate a summary of eligibility analysis.

    Args:
        customer: Customer profile
        cards: Card catalog

    Returns:
        Dictionary with eligibility statistics and details
    """
    eligible, rejected = filter_eligible_cards(customer, cards)

    return {
        "total_cards": len(cards),
        "eligible_count": len(eligible),
        "rejected_count": len(rejected),
        "eligible_card_names": list(eligible["card_name"]) if len(eligible) > 0 else [],
        "rejection_details": rejected,
        "eligibility_rate": round(len(eligible) / max(len(cards), 1), 4),
    }


def print_eligibility_report(summary: Dict) -> None:
    """Print a formatted eligibility report."""
    print(f"\n{'─' * 50}")
    print("ELIGIBILITY ANALYSIS")
    print(f"{'─' * 50}")
    print(f"Total cards in catalog: {summary['total_cards']}")
    print(f"Eligible: {summary['eligible_count']}")
    print(f"Rejected: {summary['rejected_count']}")
    print(f"Eligibility rate: {summary['eligibility_rate']:.1%}")

    if summary["eligible_card_names"]:
        print(f"\nEligible cards:")
        for name in summary["eligible_card_names"]:
            print(f"  ✓ {name}")

    if summary["rejection_details"]:
        print(f"\nRejected cards:")
        for rej in summary["rejection_details"]:
            print(f"  ✗ {rej['card_name']}:")
            for reason in rej["reasons"]:
                print(f"    - {reason}")
