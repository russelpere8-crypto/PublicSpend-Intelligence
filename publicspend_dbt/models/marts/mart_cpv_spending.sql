{{ config(materialized='table') }}

SELECT
    c.cpv_code,
    COUNT(DISTINCT f.market_sk) AS market_count,
    SUM(f.amount) AS total_spending,
    AVG(f.amount) AS average_market_amount
FROM public.fact_market f
JOIN public.dim_cpv c
    ON f.cpv_code = c.cpv_code
GROUP BY c.cpv_code
