{{ config(materialized='table') }}

SELECT
    s.supplier_id,
    s.identifier_type,
    COUNT(DISTINCT f.market_sk) AS market_count,
    SUM(f.amount) AS attributed_spending
FROM public.fact_market f
JOIN public.bridge_market_supplier bs
    ON f.market_sk = bs.market_sk
JOIN public.dim_supplier s
    ON bs.supplier_sk = s.supplier_sk
GROUP BY s.supplier_id, s.identifier_type
