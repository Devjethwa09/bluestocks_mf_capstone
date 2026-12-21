SELECT scheme_name, fund_house, aum_crore
FROM "07_scheme_performance"
ORDER BY aum_crore DESC
LIMIT 5;

SELECT substr(date, 1, 7) AS month, ROUND(AVG(nav), 2) AS avg_nav
FROM "02_nav_history"
GROUP BY substr(date, 1, 7)
ORDER BY month;

WITH yearly_sip AS (
    SELECT substr(transaction_date, 1, 4) AS year, SUM(amount_inr) AS total_sip
    FROM "08_investor_transactions"
    WHERE transaction_type = 'SIP'
    GROUP BY substr(transaction_date, 1, 4)
)
SELECT
    year,
    total_sip,
    total_sip - LAG(total_sip) OVER (ORDER BY year) AS yoy_diff
FROM yearly_sip
ORDER BY year;

SELECT state, COUNT(*) AS total_txns, SUM(amount_inr) AS total_amount
FROM "08_investor_transactions"
GROUP BY state
ORDER BY total_amount DESC;

SELECT scheme_name, expense_ratio_pct
FROM "07_scheme_performance"
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct;

SELECT category, ROUND(AVG(return_1yr_pct), 2) AS avg_1y, ROUND(AVG(return_3yr_pct), 2) AS avg_3y
FROM "07_scheme_performance"
GROUP BY category;

SELECT transaction_type, COUNT(*) AS cnt, SUM(amount_inr) AS total_inr
FROM "08_investor_transactions"
GROUP BY transaction_type;

SELECT fund_house, aum_crore
FROM "03_aum_by_fund_house"
ORDER BY aum_crore DESC
LIMIT 5;

SELECT scheme_name, sharpe_ratio
FROM "07_scheme_performance"
ORDER BY sharpe_ratio DESC
LIMIT 5;

SELECT kyc_status, COUNT(*) AS cnt
FROM "08_investor_transactions"
GROUP BY kyc_status;