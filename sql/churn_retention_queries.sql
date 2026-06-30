-- ==============================================================================
-- CUSTOMER SEGMENTATION & CHURN ANALYTICS: SQL ANALYSIS SCRIPTS
-- Recommended Dialect: BigQuery SQL / Standard ANSI SQL
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- 1. CUSTOMER RFM (RECENCY, FREQUENCY, MONETARY) METRICS
-- Aggregates billing transactions per customer to calculate Recency (days since
-- last payment relative to end of year), Frequency (billing count), and Monetary
-- (total subscription billing spend).
-- ------------------------------------------------------------------------------

WITH snapshot AS (
  -- Define the study boundary date (end of 2025)
  SELECT CAST('2026-01-01' AS DATE) AS snapshot_date
),

customer_billing AS (
  SELECT 
    customer_id,
    -- Remove duplicate logs by taking unique transactions
    COUNT(DISTINCT transaction_id) AS billing_frequency,
    SUM(amount) AS total_billing_spend,
    MAX(CAST(transaction_date AS DATE)) AS last_payment_date
  FROM `data-project.customer_churn.raw_customer_transactions`
  WHERE amount >= 0 -- Exclude negative transaction bugs
  GROUP BY customer_id
)

SELECT 
  c.customer_id,
  -- Calculate days since last payment (Recency)
  DATE_DIFF(s.snapshot_date, c.last_payment_date, DAY) AS recency,
  c.billing_frequency AS frequency,
  ROUND(c.total_billing_spend, 2) AS monetary,
  -- Scoring based on quartiles (1-4 scale, 4 being highest/best)
  NTILE(4) OVER (ORDER BY DATE_DIFF(s.snapshot_date, c.last_payment_date, DAY) DESC) AS r_score,
  NTILE(4) OVER (ORDER BY c.billing_frequency ASC) AS f_score,
  NTILE(4) OVER (ORDER BY c.total_billing_spend ASC) AS m_score
FROM customer_billing c
CROSS JOIN snapshot s;


-- ------------------------------------------------------------------------------
-- 2. MONTHLY RETENTION COHORT MATRIX
-- Tracks monthly signup cohorts throughout 2025 and calculates the percentage
-- of users who remained active (retained) over subsequent months.
-- ------------------------------------------------------------------------------

WITH user_signups AS (
  SELECT 
    customer_id,
    CAST(signup_date AS DATE) AS signup_date,
    -- Cohort Month
    DATE_TRUNC(CAST(signup_date AS DATE), MONTH) AS cohort_month
  FROM `data-project.customer_churn.raw_customer_demographics`
  WHERE signup_date >= '2025-01-01' AND signup_date <= '2025-12-31'
),

user_active_months AS (
  -- Extract months in which users completed a payment transaction
  SELECT DISTINCT
    u.customer_id,
    u.cohort_month,
    DATE_TRUNC(CAST(t.transaction_date AS DATE), MONTH) AS active_month,
    -- Number of months elapsed since signup cohort
    DATE_DIFF(DATE_TRUNC(CAST(t.transaction_date AS DATE), MONTH), u.cohort_month, MONTH) AS months_since_signup
  FROM user_signups u
  JOIN `data-project.customer_churn.raw_customer_transactions` t 
    ON u.customer_id = t.customer_id
  WHERE t.amount >= 0 
    AND DATE_DIFF(DATE_TRUNC(CAST(t.transaction_date AS DATE), MONTH), u.cohort_month, MONTH) BETWEEN 0 AND 11
),

cohort_sizes AS (
  SELECT 
    cohort_month,
    COUNT(DISTINCT customer_id) AS cohort_size
  FROM user_signups
  GROUP BY cohort_month
)

-- Pivot and calculate monthly retention percentages
SELECT 
  a.cohort_month,
  s.cohort_size,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 0 THEN a.customer_id END) / s.cohort_size, 4) AS month_0_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 1 THEN a.customer_id END) / s.cohort_size, 4) AS month_1_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 2 THEN a.customer_id END) / s.cohort_size, 4) AS month_2_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 3 THEN a.customer_id END) / s.cohort_size, 4) AS month_3_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 4 THEN a.customer_id END) / s.cohort_size, 4) AS month_4_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 5 THEN a.customer_id END) / s.cohort_size, 4) AS month_5_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 6 THEN a.customer_id END) / s.cohort_size, 4) AS month_6_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 7 THEN a.customer_id END) / s.cohort_size, 4) AS month_7_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 8 THEN a.customer_id END) / s.cohort_size, 4) AS month_8_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 9 THEN a.customer_id END) / s.cohort_size, 4) AS month_9_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 10 THEN a.customer_id END) / s.cohort_size, 4) AS month_10_pct,
  ROUND(COUNT(DISTINCT CASE WHEN a.months_since_signup = 11 THEN a.customer_id END) / s.cohort_size, 4) AS month_11_pct
FROM user_active_months a
JOIN cohort_sizes s 
  ON a.cohort_month = s.cohort_month
GROUP BY a.cohort_month, s.cohort_size
ORDER BY a.cohort_month;


-- ------------------------------------------------------------------------------
-- 3. BEHAVIORAL CHURN RISK SEGMENTATION
-- Analyzes customer behaviors (logins, support tickets, app usage) to flag
-- high-risk segments based on warning triggers.
-- ------------------------------------------------------------------------------

WITH customer_profiles AS (
  SELECT 
    d.customer_id,
    d.subscription_tier,
    i.logins_last_30d,
    i.support_tickets_last_30d,
    i.app_use_time_mins_last_30d,
    i.last_active_days_ago,
    d.churn
  FROM `data-project.customer_churn.raw_customer_demographics` d
  JOIN `data-project.customer_churn.raw_customer_interactions` i 
    ON d.customer_id = i.customer_id
)

SELECT
  -- Risk Tier classification based on business rules
  CASE 
    WHEN logins_last_30d < 5 AND last_active_days_ago > 14 THEN 'High Risk (Inactive)'
    WHEN support_tickets_last_30d > 4 THEN 'High Risk (Unhappy Support)'
    WHEN logins_last_30d BETWEEN 5 AND 12 AND app_use_time_mins_last_30d < 500 THEN 'Medium Risk (Low Engagement)'
    ELSE 'Low Risk (Active/Healthy)'
  END AS churn_risk_tier,
  COUNT(customer_id) AS customer_count,
  -- Churn rates inside each behavioral category
  ROUND(AVG(churn), 4) AS actual_churn_rate,
  -- Average support tickets and active days inside each category
  ROUND(AVG(support_tickets_last_30d), 2) AS avg_support_tickets,
  ROUND(AVG(last_active_days_ago), 2) AS avg_days_inactive
FROM customer_profiles
GROUP BY 1
ORDER BY actual_churn_rate DESC;
