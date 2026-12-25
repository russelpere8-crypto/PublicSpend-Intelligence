{{ config(materialized='view') }}

SELECT
    *,
    EXTRACT(YEAR FROM datenotification)::INTEGER AS notification_year,
    EXTRACT(MONTH FROM datenotification)::INTEGER AS notification_month,
    CASE
        WHEN montant < 10000 THEN 'Moins de 10K'
        WHEN montant < 100000 THEN '10K - 100K'
        WHEN montant < 1000000 THEN '100K - 1M'
        ELSE '1M et plus'
    END AS amount_category,
    CASE
        WHEN montant < 0 THEN 'invalid'
        WHEN montant = 0 THEN 'zero'
        WHEN montant IS NULL THEN 'missing'
        ELSE 'valid'
    END AS amount_quality,
    CASE
        WHEN titulaire_id_1 IS NOT NULL
          OR titulaire_id_2 IS NOT NULL
          OR titulaire_id_3 IS NOT NULL
        THEN TRUE
        ELSE FALSE
    END AS has_supplier,
    CASE
        WHEN idmodification IS NOT NULL THEN TRUE
        ELSE FALSE
    END AS has_modification,
    CASE
        WHEN idactesoustraitance IS NOT NULL THEN TRUE
        ELSE FALSE
    END AS has_subcontracting

FROM {{ ref('stg_public_contracts') }}
