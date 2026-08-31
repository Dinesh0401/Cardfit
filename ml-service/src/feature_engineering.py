"""
Feature Engineering — Customer & Card Interaction Features
============================================================

Creates 21 engineered features for the recommendation ranking model.

Customer Features (11):
    These capture the customer's financial profile and spending behavior.

    1. income_to_spending_ratio: Financial headroom — how much income
       exceeds spending. Higher values indicate more disposable income.
       Business reasoning: Customers with high headroom can afford premium cards.

    2. debt_burden_proxy: Approximation of Debt-to-Income (DTI) ratio.
       Business reasoning: High DTI indicates financial stress, making
       premium cards with high fees less suitable.

    3. travel_affinity: Proportion of spending on travel.
       Business reasoning: High travel spenders benefit most from travel
       reward cards with lounge access and forex benefits.

    4. dining_affinity: Proportion of spending on dining.
       Business reasoning: Identifies customers who would maximize
       dining reward cards.

    5. fuel_affinity: Proportion of spending on fuel.
       Business reasoning: Commuters benefit from fuel cashback cards.

    6. shopping_affinity: Proportion of spending on online shopping.
       Business reasoning: E-commerce heavy users benefit from
       shopping cashback cards.

    7. grocery_affinity: Proportion of spending on groceries.
       Business reasoning: Families with high grocery spend benefit
       from grocery-specific rewards.

    8. spending_diversity: Shannon entropy over category spending proportions.
       Business reasoning: Distinguishes category specialists (high entropy
       in one category) from generalists (balanced spending). Generalists
       benefit more from multi-category or general cashback cards.

    9. financial_stability_score: Composite of income percentile,
       inverse DTI, and credit score percentile.
       Business reasoning: Overall financial health indicator for
       premium card eligibility.

    10. creditworthiness_score: Normalized credit score with income factor.
        Business reasoning: Lending risk proxy for card approval likelihood.

    11. fee_affordability_score: Based on income and fee preference.
        Business reasoning: Indicates how much annual fee the customer
        can comfortably afford.

Interaction Features (10):
    These capture the alignment between a specific customer and card.

    1. reward_match_score: Binary match between customer's preferred
       reward type and card's reward type.

    2-5. travel_match, dining_match, fuel_match, shopping_match:
         Category-specific alignment between customer spending and
         card benefits.

    6. fee_affordability: How affordable the card's annual fee is
       relative to the customer's income and preference.

    7. income_eligibility: Ratio of customer income to card minimum,
       indicating how comfortably they meet the requirement.

    8. credit_score_eligibility: Ratio of customer credit score to
       card minimum, indicating eligibility margin.

    9. benefit_match_score: Weighted combination of category matches.

    10. overall_card_affinity: Master interaction feature combining
        all alignment signals.

Author: Dinesh
"""

import numpy as np
import pandas as pd
from typing import Tuple


# ============================================================
# Customer-Level Feature Engineering
# ============================================================

def compute_customer_features(customers: pd.DataFrame) -> pd.DataFrame:
    """
    Compute 11 customer-level features from raw profile data.

    All features use division-by-zero guards (max(denominator, 1.0)).

    Args:
        customers: Raw customer profiles

    Returns:
        DataFrame with original columns + 11 new features
    """
    df = customers.copy()

    total_spending = df["monthly_spending"].clip(lower=1.0)

    # 1. Income to spending ratio
    df["income_to_spending_ratio"] = (
        df["monthly_income"] / total_spending
    ).round(4)

    # 2. Debt burden proxy (DTI approximation)
    df["debt_burden_proxy"] = (
        df["existing_loans"] / df["monthly_income"].clip(lower=1.0)
    ).round(4)

    # 3-7. Category affinities (spending proportions)
    df["travel_affinity"] = (df["travel_spending"] / total_spending).round(4)
    df["dining_affinity"] = (df["dining_spending"] / total_spending).round(4)
    df["fuel_affinity"] = (df["fuel_spending"] / total_spending).round(4)
    df["shopping_affinity"] = (df["online_spending"] / total_spending).round(4)
    df["grocery_affinity"] = (df["grocery_spending"] / total_spending).round(4)

    # 8. Spending diversity (Shannon entropy)
    category_cols = [
        "grocery_spending", "travel_spending", "dining_spending",
        "fuel_spending", "online_spending"
    ]
    category_values = df[category_cols].values.astype(float)
    row_totals = category_values.sum(axis=1, keepdims=True)
    row_totals = np.maximum(row_totals, 1.0)
    proportions = category_values / row_totals

    # Shannon entropy: -sum(p * log(p)), handle p=0
    with np.errstate(divide='ignore', invalid='ignore'):
        log_proportions = np.where(proportions > 0, np.log2(proportions), 0)
    entropy = -np.sum(proportions * log_proportions, axis=1)
    # Normalize by max possible entropy (log2(5) ≈ 2.322)
    max_entropy = np.log2(len(category_cols))
    df["spending_diversity"] = (entropy / max_entropy).round(4)

    # 9. Financial stability score (composite)
    # Normalize each component to [0, 1]
    income_norm = (df["monthly_income"] - df["monthly_income"].min()) / \
                  max(df["monthly_income"].max() - df["monthly_income"].min(), 1)
    dti_norm = 1.0 - df["debt_burden_proxy"].clip(upper=1.0)  # Lower DTI = more stable
    cs_norm = (df["credit_score"] - 300) / 600  # Normalize 300-900 to 0-1

    df["financial_stability_score"] = (
        0.35 * income_norm +
        0.30 * dti_norm +
        0.35 * cs_norm
    ).round(4)

    # 10. Creditworthiness score
    df["creditworthiness_score"] = (
        0.70 * cs_norm +
        0.30 * income_norm
    ).round(4)

    # 11. Fee affordability score
    fee_pref_map = {
        "zero_fee": 0.0,
        "low": 0.25,
        "medium": 0.55,
        "high": 1.0
    }
    fee_pref_numeric = df["annual_fee_preference"].map(fee_pref_map).fillna(0.25)
    df["fee_affordability_score"] = (
        0.6 * fee_pref_numeric +
        0.4 * income_norm
    ).round(4)

    return df


# ============================================================
# Interaction-Level Feature Engineering
# ============================================================

def compute_interaction_features(
    customers: pd.DataFrame,
    cards: pd.DataFrame,
    interactions: pd.DataFrame
) -> pd.DataFrame:
    """
    Compute 10 customer-card interaction features.

    These features capture the alignment between a specific customer
    and a specific card, forming the feature vector for the ranking model.

    Args:
        customers: Customer profiles (with customer features computed)
        cards: Credit card catalog
        interactions: Raw interaction data

    Returns:
        DataFrame with interaction features merged
    """
    # Ensure customer features exist
    if "income_to_spending_ratio" not in customers.columns:
        customers = compute_customer_features(customers)

    if "customer_id" not in customers.columns:
        customers = customers.copy()
        customers["customer_id"] = "QUERY"

    if "card_id" not in cards.columns:
        cards = cards.copy()
        cards["card_id"] = "CARD"

    # Merge customer and card data into interactions
    df = interactions.merge(customers, on="customer_id", how="left")
    df = df.merge(cards, on="card_id", how="left", suffixes=("", "_card"))

    # 1. Reward match score
    df["reward_match_score"] = (
        df["preferred_reward_type"] == df["reward_type"]
    ).astype(float)

    # 2. Travel match
    df["travel_match"] = _compute_category_match(
        df["travel_affinity"],
        df["travel_benefits"].apply(_benefit_strength)
    )

    # 3. Dining match
    df["dining_match"] = _compute_category_match(
        df["dining_affinity"],
        df["dining_benefits"].apply(_benefit_strength)
    )

    # 4. Fuel match
    df["fuel_match"] = _compute_category_match(
        df["fuel_affinity"],
        df["fuel_benefits"].apply(_benefit_strength)
    )

    # 5. Shopping match (online spending affinity)
    shopping_benefit_strength = df["reward_type"].apply(
        lambda x: 1.0 if x == "shopping" else 0.3
    )
    df["shopping_match"] = _compute_category_match(
        df["shopping_affinity"],
        shopping_benefit_strength
    )

    # 6. Fee affordability (interaction-level)
    fee_thresholds = df["annual_fee_preference"].map({
        "zero_fee": 0,
        "low": 1000,
        "medium": 3000,
        "high": 10000
    }).fillna(1000)

    df["fee_affordability"] = np.where(
        df["annual_fee"] <= fee_thresholds,
        1.0,
        np.clip(1.0 - (df["annual_fee"] - fee_thresholds) / fee_thresholds.clip(lower=1), 0.0, 1.0)
    ).round(4)

    # 7. Income eligibility margin
    df["income_eligibility"] = np.clip(
        df["monthly_income"] / df["minimum_income"].clip(lower=1),
        0.0, 3.0
    ).round(4)
    # Normalize to [0, 1]
    df["income_eligibility"] = (df["income_eligibility"] / 3.0).round(4)

    # 8. Credit score eligibility margin
    df["credit_score_eligibility"] = np.clip(
        df["credit_score"] / df["minimum_credit_score"].clip(lower=1),
        0.0, 1.5
    ).round(4)
    df["credit_score_eligibility"] = (df["credit_score_eligibility"] / 1.5).round(4)

    # 9. Benefit match score (weighted combination)
    df["benefit_match_score"] = (
        0.30 * df["reward_match_score"] +
        0.20 * df["travel_match"] +
        0.20 * df["dining_match"] +
        0.15 * df["fuel_match"] +
        0.15 * df["shopping_match"]
    ).round(4)

    # 10. Overall card affinity
    df["overall_card_affinity"] = (
        0.20 * df["reward_match_score"] +
        0.15 * df["benefit_match_score"] +
        0.20 * df["fee_affordability"] +
        0.20 * df["income_eligibility"] +
        0.15 * df["credit_score_eligibility"] +
        0.10 * df["financial_stability_score"]
    ).round(4)

    return df


def _benefit_strength(benefit_text: str) -> float:
    """
    Convert benefit text description to a numeric strength score.

    Uses keyword heuristics to estimate benefit richness.

    Args:
        benefit_text: Benefit description string

    Returns:
        Float in [0, 1] representing benefit strength
    """
    if pd.isna(benefit_text) or benefit_text == "none":
        return 0.0

    text = str(benefit_text).lower()
    score = 0.2  # Base score for having any benefit

    # Strong benefit indicators
    strong_keywords = ["complimentary", "unlimited", "zero", "0%", "premium"]
    for kw in strong_keywords:
        if kw in text:
            score += 0.2

    # Moderate benefit indicators
    moderate_keywords = ["waiver", "discount", "cashback", "points", "lounge"]
    for kw in moderate_keywords:
        if kw in text:
            score += 0.1

    # Percentage indicators
    import re
    percentages = re.findall(r'(\d+(?:\.\d+)?)\s*%', text)
    if percentages:
        max_pct = max(float(p) for p in percentages)
        score += min(0.2, max_pct / 50.0)

    return min(score, 1.0)


def _compute_category_match(
    customer_affinity: pd.Series,
    card_benefit_strength: pd.Series
) -> pd.Series:
    """
    Compute match score between customer category affinity and
    card benefit strength using geometric mean.

    Geometric mean ensures both factors must be present for a
    high match score.

    Args:
        customer_affinity: Customer spending proportion in category
        card_benefit_strength: Card benefit strength in category

    Returns:
        Series with match scores
    """
    return np.sqrt(
        customer_affinity.clip(lower=0) * card_benefit_strength.clip(lower=0)
    ).round(4)


# ============================================================
# Feature Matrix Builder
# ============================================================

# The feature columns used by the ML ranking model
FEATURE_COLUMNS = [
    # Customer features
    "income_to_spending_ratio",
    "debt_burden_proxy",
    "travel_affinity",
    "dining_affinity",
    "fuel_affinity",
    "shopping_affinity",
    "grocery_affinity",
    "spending_diversity",
    "financial_stability_score",
    "creditworthiness_score",
    "fee_affordability_score",
    # Interaction features
    "reward_match_score",
    "travel_match",
    "dining_match",
    "fuel_match",
    "shopping_match",
    "fee_affordability",
    "income_eligibility",
    "credit_score_eligibility",
    "benefit_match_score",
    "overall_card_affinity",
]

TARGET_COLUMN = "interaction"
SCORE_COLUMN = "preference_score"


def build_feature_matrix(
    customers: pd.DataFrame,
    cards: pd.DataFrame,
    interactions: pd.DataFrame
) -> pd.DataFrame:
    """
    Build the complete feature matrix for model training.

    Steps:
    1. Compute customer-level features
    2. Compute interaction-level features
    3. Validate no NaN/Inf values
    4. Return clean feature matrix

    Args:
        customers: Raw customer profiles
        cards: Credit card catalog
        interactions: Raw interaction data

    Returns:
        DataFrame with all features, target, and metadata columns
    """
    import os

    # Step 1: Customer features
    customers_enriched = compute_customer_features(customers)

    # Step 2: Interaction features
    feature_matrix = compute_interaction_features(
        customers_enriched, cards, interactions
    )

    # Step 3: Validate
    feature_subset = feature_matrix[FEATURE_COLUMNS]
    n_nan = feature_subset.isnull().sum().sum()
    n_inf = np.isinf(feature_subset.select_dtypes(include=[np.number])).sum().sum()

    if n_nan > 0:
        print(f"WARNING: {n_nan} NaN values in feature matrix. Filling with 0.")
        feature_matrix[FEATURE_COLUMNS] = feature_matrix[FEATURE_COLUMNS].fillna(0)

    if n_inf > 0:
        print(f"WARNING: {n_inf} Inf values in feature matrix. Replacing with 0.")
        feature_matrix[FEATURE_COLUMNS] = feature_matrix[FEATURE_COLUMNS].replace(
            [np.inf, -np.inf], 0
        )

    # Save processed data
    processed_dir = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
    os.makedirs(processed_dir, exist_ok=True)

    # Save only essential columns to keep file manageable
    save_cols = ["customer_id", "card_id"] + FEATURE_COLUMNS + [TARGET_COLUMN, SCORE_COLUMN]
    feature_matrix[save_cols].to_csv(
        os.path.join(processed_dir, "feature_matrix.csv"),
        index=False
    )

    print(f"\nFeature matrix built: {feature_matrix.shape[0]} rows × {len(FEATURE_COLUMNS)} features")
    print(f"NaN values: {n_nan}, Inf values: {n_inf}")
    print(f"Positive interaction rate: {feature_matrix[TARGET_COLUMN].mean():.2%}")

    return feature_matrix


# ============================================================
# Main
# ============================================================

if __name__ == "__main__":
    from data_pipeline import generate_customers, generate_credit_cards, generate_interactions

    customers = generate_customers()
    cards = generate_credit_cards()
    interactions = generate_interactions(customers, cards)

    fm = build_feature_matrix(customers, cards, interactions)
    print(f"\nFeature columns: {FEATURE_COLUMNS}")
    print(f"\nFeature statistics:")
    print(fm[FEATURE_COLUMNS].describe().round(4).to_string())
