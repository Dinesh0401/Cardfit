-- ============================================================
-- Analytical Queries — Credit Card Recommendation System
-- ============================================================
-- These queries demonstrate SQL proficiency for data analysis
-- in the recommendation system context.
-- ============================================================

-- 1. Top preferred reward types across all customers
-- Business insight: Helps product teams understand demand distribution
SELECT
    preferred_reward_type,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*)::DECIMAL / (SELECT COUNT(*) FROM customers) * 100, 1) AS percentage
FROM customers
GROUP BY preferred_reward_type
ORDER BY customer_count DESC;


-- 2. Average customer spending by employment type
-- Business insight: Identifies high-value customer segments
SELECT
    employment_type,
    COUNT(*) AS num_customers,
    ROUND(AVG(monthly_income)) AS avg_income,
    ROUND(AVG(monthly_spending)) AS avg_spending,
    ROUND(AVG(monthly_spending::DECIMAL / NULLIF(monthly_income, 0) * 100), 1) AS avg_spending_pct,
    ROUND(AVG(credit_score)) AS avg_credit_score
FROM customers
GROUP BY employment_type
ORDER BY avg_income DESC;


-- 3. Card popularity — which cards have the most positive interactions
-- Business insight: Identifies most-recommended products
SELECT
    cc.card_name,
    cc.issuer,
    cc.reward_type,
    cc.annual_fee,
    COUNT(CASE WHEN cci.interaction = 1 THEN 1 END) AS positive_interactions,
    COUNT(*) AS total_interactions,
    ROUND(
        COUNT(CASE WHEN cci.interaction = 1 THEN 1 END)::DECIMAL / NULLIF(COUNT(*), 0) * 100, 1
    ) AS conversion_rate_pct
FROM credit_cards cc
JOIN customer_card_interactions cci ON cc.card_id = cci.card_id
GROUP BY cc.card_id, cc.card_name, cc.issuer, cc.reward_type, cc.annual_fee
ORDER BY positive_interactions DESC;


-- 4. Eligible card count per customer income tier
-- Business insight: Shows product accessibility across income segments
SELECT
    CASE
        WHEN monthly_income < 25000 THEN 'Under 25K'
        WHEN monthly_income < 50000 THEN '25K-50K'
        WHEN monthly_income < 100000 THEN '50K-100K'
        ELSE '100K+'
    END AS income_tier,
    COUNT(*) AS num_customers,
    ROUND(AVG(credit_score)) AS avg_credit_score,
    -- Count cards they're eligible for
    (SELECT COUNT(*) FROM credit_cards cc
     WHERE cc.minimum_income <= c.monthly_income
       AND cc.minimum_credit_score <= c.credit_score) AS avg_eligible_cards
FROM customers c
GROUP BY income_tier, c.monthly_income, c.credit_score
ORDER BY income_tier;


-- 5. Average income by employment type with DTI analysis
-- Business insight: Identifies segments with high debt burden
SELECT
    employment_type,
    COUNT(*) AS num_customers,
    ROUND(AVG(monthly_income)) AS avg_income,
    ROUND(AVG(existing_loans)) AS avg_loans,
    ROUND(AVG(existing_loans::DECIMAL / NULLIF(monthly_income, 0) * 100), 1) AS avg_dti_pct,
    ROUND(AVG(CASE WHEN existing_loans > 0 THEN 1 ELSE 0 END)::DECIMAL * 100, 1) AS pct_with_loans
FROM customers
GROUP BY employment_type
ORDER BY avg_dti_pct DESC;


-- 6. Interaction statistics — conversion funnel analysis
-- Business insight: Overall system conversion metrics
SELECT
    'Total Interactions' AS metric,
    COUNT(*) AS value
FROM customer_card_interactions
UNION ALL
SELECT
    'Positive Interactions',
    COUNT(CASE WHEN interaction = 1 THEN 1 END)
FROM customer_card_interactions
UNION ALL
SELECT
    'Unique Customers',
    COUNT(DISTINCT customer_id)
FROM customer_card_interactions
UNION ALL
SELECT
    'Unique Cards Interacted',
    COUNT(DISTINCT card_id)
FROM customer_card_interactions
UNION ALL
SELECT
    'Avg Preference Score',
    ROUND(AVG(preference_score) * 100)::INTEGER
FROM customer_card_interactions;


-- 7. Spending category dominance by customer segment
-- Business insight: Identify category specialists vs generalists
SELECT
    employment_type,
    preferred_reward_type,
    COUNT(*) AS segment_size,
    ROUND(AVG(travel_spending::DECIMAL / NULLIF(monthly_spending, 0) * 100), 1) AS avg_travel_pct,
    ROUND(AVG(dining_spending::DECIMAL / NULLIF(monthly_spending, 0) * 100), 1) AS avg_dining_pct,
    ROUND(AVG(online_spending::DECIMAL / NULLIF(monthly_spending, 0) * 100), 1) AS avg_online_pct,
    ROUND(AVG(fuel_spending::DECIMAL / NULLIF(monthly_spending, 0) * 100), 1) AS avg_fuel_pct,
    ROUND(AVG(grocery_spending::DECIMAL / NULLIF(monthly_spending, 0) * 100), 1) AS avg_grocery_pct
FROM customers
GROUP BY employment_type, preferred_reward_type
HAVING COUNT(*) >= 5
ORDER BY segment_size DESC
LIMIT 20;


-- 8. Card tier reach analysis
-- Business insight: What percentage of customers can access each tier
SELECT
    cc.category AS card_tier,
    COUNT(DISTINCT cc.card_id) AS num_cards,
    ROUND(AVG(cc.annual_fee)) AS avg_fee,
    ROUND(AVG(cc.minimum_income)) AS avg_min_income,
    -- Customers eligible for this tier
    (SELECT COUNT(DISTINCT c.customer_id)
     FROM customers c
     WHERE c.monthly_income >= AVG(cc.minimum_income)
       AND c.credit_score >= AVG(cc.minimum_credit_score)
    ) AS reachable_customers
FROM credit_cards cc
GROUP BY cc.category
ORDER BY avg_fee;
