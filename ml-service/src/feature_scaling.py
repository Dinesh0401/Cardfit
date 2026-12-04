"""Stateless experimental normalization, identical in training and serving."""
FEATURE_SCHEMA_VERSION = 'v2-fixed-income-scale'
INCOME_REFERENCE_INR = 50000.0


def normalize_income(income):
    """Bounded monotone transform; reference is a design constant, not fitted data."""
    nonnegative = income.clip(lower=0).astype(float)
    return nonnegative / (nonnegative + INCOME_REFERENCE_INR)
