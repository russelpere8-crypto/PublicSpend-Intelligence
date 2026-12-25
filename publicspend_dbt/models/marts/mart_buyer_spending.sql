{{ config(materialized='table') }}

SELECT
    b.buyer_id,
    COUNT(DISTINCT f.market_sk) AS market_count,
    SUM(f.amount) AS total_spending,
    AVG(f.amount) AS average_market_amount
FROM public.fact_market f
JOIN public.dim_buyer b
    ON f.buyer_sk = b.buyer_sk
GROUP BY b.buyer_id
