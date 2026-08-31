-- ============================================================
-- Credit Card Recommendation System — PostgreSQL Schema
-- ============================================================
-- This schema defines the relational structure for the production
-- version of the recommendation system.
--
-- WHY SQL IN PRODUCTION:
--   Financial applications require ACID transactional guarantees,
--   referential integrity between customers and card interactions,
--   and complex multi-table analytical aggregations.
--   PostgreSQL provides these guarantees plus advanced features
--   like JSONB, window functions, and CTEs.
-- ============================================================

-- Drop existing tables (for clean re-creation)
DROP TABLE IF EXISTS customer_card_interactions CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS credit_cards CASCADE;

-- ============================================================
-- Customers Table
-- ============================================================
CREATE TABLE customers (
    customer_id     VARCHAR(20)     PRIMARY KEY,
    age             INTEGER         NOT NULL CHECK (age >= 18 AND age <= 100),
    monthly_income  INTEGER         NOT NULL CHECK (monthly_income > 0),
    employment_type VARCHAR(30)     NOT NULL,
    credit_score    INTEGER         NOT NULL CHECK (credit_score >= 300 AND credit_score <= 900),
    monthly_spending INTEGER        NOT NULL CHECK (monthly_spending >= 0),
    grocery_spending INTEGER        DEFAULT 0 CHECK (grocery_spending >= 0),
    travel_spending  INTEGER        DEFAULT 0 CHECK (travel_spending >= 0),
    dining_spending  INTEGER        DEFAULT 0 CHECK (dining_spending >= 0),
    fuel_spending    INTEGER        DEFAULT 0 CHECK (fuel_spending >= 0),
    online_spending  INTEGER        DEFAULT 0 CHECK (online_spending >= 0),
    existing_loans   INTEGER        DEFAULT 0 CHECK (existing_loans >= 0),
    preferred_reward_type VARCHAR(30) NOT NULL,
    annual_fee_preference VARCHAR(20) NOT NULL,
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for common queries
CREATE INDEX idx_customers_credit_score ON customers(credit_score);
CREATE INDEX idx_customers_income ON customers(monthly_income);
CREATE INDEX idx_customers_employment ON customers(employment_type);

-- ============================================================
-- Credit Cards Table
-- ============================================================
CREATE TABLE credit_cards (
    card_id             VARCHAR(20)     PRIMARY KEY,
    card_name           VARCHAR(100)    NOT NULL,
    issuer              VARCHAR(100)    NOT NULL,
    annual_fee          INTEGER         NOT NULL CHECK (annual_fee >= 0),
    minimum_income      INTEGER         NOT NULL CHECK (minimum_income > 0),
    minimum_credit_score INTEGER        NOT NULL CHECK (minimum_credit_score >= 300),
    cashback_rate       DECIMAL(5,2)    NOT NULL CHECK (cashback_rate >= 0),
    reward_type         VARCHAR(30)     NOT NULL,
    travel_benefits     TEXT            DEFAULT 'none',
    dining_benefits     TEXT            DEFAULT 'none',
    fuel_benefits       TEXT            DEFAULT 'none',
    lounge_access       TEXT            DEFAULT 'none',
    welcome_bonus       TEXT,
    category            VARCHAR(30)     NOT NULL,
    eligibility         TEXT            NOT NULL,
    restrictions        TEXT,
    description         TEXT,
    is_active           BOOLEAN         DEFAULT TRUE,
    created_at          TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_cards_reward_type ON credit_cards(reward_type);
CREATE INDEX idx_cards_category ON credit_cards(category);
CREATE INDEX idx_cards_annual_fee ON credit_cards(annual_fee);

-- ============================================================
-- Customer-Card Interactions Table
-- ============================================================
CREATE TABLE customer_card_interactions (
    interaction_id  SERIAL          PRIMARY KEY,
    customer_id     VARCHAR(20)     NOT NULL REFERENCES customers(customer_id),
    card_id         VARCHAR(20)     NOT NULL REFERENCES credit_cards(card_id),
    interaction     INTEGER         NOT NULL CHECK (interaction IN (0, 1)),
    preference_score DECIMAL(6,4)   NOT NULL CHECK (preference_score >= 0 AND preference_score <= 1),
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(customer_id, card_id)
);

-- Indexes for analytical queries
CREATE INDEX idx_interactions_customer ON customer_card_interactions(customer_id);
CREATE INDEX idx_interactions_card ON customer_card_interactions(card_id);
CREATE INDEX idx_interactions_positive ON customer_card_interactions(interaction) WHERE interaction = 1;
