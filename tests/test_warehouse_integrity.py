
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()


def test_warehouse_integrity():
    password = os.getenv("POSTGRES_PASSWORD")
    assert password, "POSTGRES_PASSWORD absent"

    url = URL.create(
        "postgresql+psycopg",
        username="publicspend",
        password=password,
        host="localhost",
        port=5436,
        database="publicspend",
    )

    engine = create_engine(url)

    with engine.connect() as conn:

        # 1. Nombre de marchés
        staging_count = conn.execute(text(
            "SELECT COUNT(*) FROM stg_decp"
        )).scalar_one()

        fact_count = conn.execute(text(
            "SELECT COUNT(*) FROM fact_market"
        )).scalar_one()

        assert staging_count == fact_count == 1000

        # 2. Cohérence des montants
        amount_check = conn.execute(text("""
            SELECT
                (SELECT SUM(montant) FROM stg_decp) AS staging_total,
                (SELECT SUM(amount) FROM fact_market) AS fact_total
        """)).one()

        print("Montant staging :", amount_check.staging_total)
        print("Montant fact    :", amount_check.fact_total)

        assert abs(
            float(amount_check.staging_total)
            - float(amount_check.fact_total)
        ) < 0.01

        # 3. Acheteurs et CPV manquants
        missing_references = conn.execute(text("""
            SELECT
                COUNT(*) FILTER (WHERE buyer_sk IS NULL),
                COUNT(*) FILTER (WHERE cpv_code IS NULL)
            FROM fact_market
        """)).one()

        print("Marchés sans acheteur :", missing_references[0])
        print("Marchés sans CPV      :", missing_references[1])

        assert missing_references[0] == 0
        assert missing_references[1] == 0

        # 4. Relations fournisseurs attendues
        expected_links = conn.execute(text("""
            SELECT
                COUNT(*) FILTER (
                    WHERE titulaire_id_1 IS NOT NULL
                    AND UPPER(TRIM(titulaire_id_1::TEXT)) <> 'CDL'
                )
                +
                COUNT(*) FILTER (
                    WHERE titulaire_id_2 IS NOT NULL
                    AND UPPER(TRIM(titulaire_id_2::TEXT)) <> 'CDL'
                )
                +
                COUNT(*) FILTER (
                    WHERE titulaire_id_3 IS NOT NULL
                    AND UPPER(TRIM(titulaire_id_3::TEXT)) <> 'CDL'
                )
            FROM stg_decp
        """)).scalar_one()

        actual_links = conn.execute(text(
            "SELECT COUNT(*) FROM bridge_market_supplier"
        )).scalar_one()

        print("Relations attendues :", expected_links)
        print("Relations créées    :", actual_links)

        assert expected_links == actual_links

        # 5. Vérifier les références étrangères
        invalid_links = conn.execute(text("""
            SELECT COUNT(*)
            FROM bridge_market_supplier b
            LEFT JOIN fact_market f
                ON f.market_sk = b.market_sk
            LEFT JOIN dim_supplier s
                ON s.supplier_sk = b.supplier_sk
            WHERE f.market_sk IS NULL
               OR s.supplier_sk IS NULL
        """)).scalar_one()

        print("Relations orphelines :", invalid_links)
        assert invalid_links == 0

    engine.dispose()

    print("\nWAREHOUSE INTEGRITY: PASSED")


if __name__ == "__main__":
    test_warehouse_integrity()
