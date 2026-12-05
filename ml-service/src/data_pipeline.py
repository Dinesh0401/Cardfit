"""Seeded synthetic fixtures for engineering tests, never real user labels."""
from pathlib import Path
import numpy as np
import pandas as pd

CATALOG = Path(__file__).resolve().parents[1] / 'data/raw/credit_cards.csv'
CATEGORIES = ('grocery', 'travel', 'dining', 'fuel', 'online')


def generate_customers(n_customers=1000, seed=42):
    if n_customers < 1:
        raise ValueError('n_customers must be positive')
    rng = np.random.default_rng(seed)
    income = rng.integers(15000, 250001, n_customers)
    spend = (income * rng.uniform(.2, .65, n_customers)).astype(int)
    categories = (rng.dirichlet(np.ones(5), n_customers) * spend[:, None]).astype(int)
    data = {'customer_id': [f'SYN_{i:06d}' for i in range(n_customers)],
            'age': rng.integers(21, 66, n_customers), 'monthly_income': income,
            'employment_type': rng.choice(['salaried', 'self-employed'], n_customers),
            'credit_score': rng.integers(580, 851, n_customers), 'monthly_spending': spend,
            'existing_loans': (income * rng.uniform(0, .3, n_customers)).astype(int),
            'preferred_reward_type': rng.choice(['cashback', 'shopping', 'travel', 'fuel', 'rewards', 'lifestyle', 'premium'], n_customers),
            'annual_fee_preference': rng.choice(['zero_fee', 'low', 'medium', 'high'], n_customers)}
    data.update({f'{c}_spending': categories[:, i] for i, c in enumerate(CATEGORIES)})
    return pd.DataFrame(data)


def generate_credit_cards(path=CATALOG):
    cards = pd.read_csv(path)
    required = ['card_id', 'annual_fee', 'minimum_income', 'minimum_credit_score', 'reward_type']
    if cards.empty or cards[required].isna().any().any() or cards.card_id.duplicated().any():
        raise ValueError('invalid synthetic benchmark catalog')
    return cards


def generate_interactions(customers, cards, seed=43):
    pairs = customers.merge(cards, how='cross')
    match = (pairs.preferred_reward_type == pairs.reward_type).astype(float)
    fee_limit = pairs.annual_fee_preference.map({'zero_fee': 0, 'low': 1000, 'medium': 3000, 'high': 10000})
    affordable = (pairs.annual_fee <= fee_limit).astype(float)
    eligible = ((pairs.monthly_income >= pairs.minimum_income) & (pairs.credit_score >= pairs.minimum_credit_score)).astype(float)
    # Deliberately simulated label mechanism. Not independent evidence or issuer approval.
    probability = .05 + .30 * match + .20 * affordable + .35 * eligible
    labels = np.random.default_rng(seed).binomial(1, probability)
    return pairs[['customer_id', 'card_id']].assign(interaction=labels, preference_score=probability)
