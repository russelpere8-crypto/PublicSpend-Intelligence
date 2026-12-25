{{ config(materialized='table') }}

SELECT
    d.year AS notification_year,
    COUNT(DISTINCT f.market_sk) AS market_count,
    SUM(f.amount) AS total_spending,
    AVG(f.amount) AS average_market_amount,
    MIN(f.amount) AS minimum_market_amount,
    MAX(f.amount) AS maximum_market_amount
FROM public.fact_market f
JOIN public.dim_date d
    ON f.notification_date = d.date_key
GROUP BY d.year
