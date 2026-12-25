
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()


def build_star_schema():
    print("========== PUBLICSPEND STAR SCHEMA ==========")

    password = os.getenv("POSTGRES_PASSWORD")
    if not password:
        raise ValueError("POSTGRES_PASSWORD absent du fichier .env")

    url = URL.create(
        "postgresql+psycopg",
        username="publicspend",
        password=password,
        host="localhost",
        port=5436,
        database="publicspend",
    )

    engine = create_engine(url)

    with engine.begin() as conn:

        # 1. Préserver une identité technique par ligne source
        conn.execute(text("""
            CREATE TEMP TABLE source_rows AS
            SELECT
                ROW_NUMBER() OVER (ORDER BY ctid) AS source_row_id,
                *
            FROM stg_decp
        """))

        # 2. Supprimer l'ancien modèle pour permettre
        # une reconstruction complète et reproductible
        conn.execute(text("""
            DROP TABLE IF EXISTS
                bridge_market_supplier,
                fact_market,
                dim_supplier,
                dim_buyer,
                dim_cpv,
                dim_date
            CASCADE
        """))

        # 3. Dimensions
        conn.execute(text("""
            CREATE TABLE dim_buyer (
                buyer_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                buyer_id VARCHAR(100) NOT NULL UNIQUE
            )
        """))

        conn.execute(text("""
            CREATE TABLE dim_supplier (
                supplier_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                supplier_id VARCHAR(100) NOT NULL,
                identifier_type VARCHAR(50),
                UNIQUE (supplier_id, identifier_type)
            )
        """))

        conn.execute(text("""
            CREATE TABLE dim_cpv (
                cpv_code VARCHAR(50) PRIMARY KEY
            )
        """))

        conn.execute(text("""
            CREATE TABLE dim_date (
                date_key DATE PRIMARY KEY,
                year INTEGER NOT NULL,
                month INTEGER NOT NULL,
                quarter INTEGER NOT NULL,
                day INTEGER NOT NULL
            )
        """))

        # 4. Table de faits
        conn.execute(text("""
            CREATE TABLE fact_market (
                market_sk BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                source_row_id BIGINT NOT NULL UNIQUE,
                source_market_id VARCHAR(100),
                buyer_sk BIGINT REFERENCES dim_buyer(buyer_sk),
                cpv_code VARCHAR(50) REFERENCES dim_cpv(cpv_code),
                notification_date DATE REFERENCES dim_date(date_key),
                publication_date DATE REFERENCES dim_date(date_key),
                amount NUMERIC(18, 2),
                duration_months NUMERIC(12, 2),
                offers_received NUMERIC(12, 2),
                nature TEXT,
                procedure TEXT,
                object TEXT,
                execution_code TEXT,
                execution_type_code TEXT,
                source TEXT
            )
        """))

        # 5. Table de liaison marchés / fournisseurs
        conn.execute(text("""
            CREATE TABLE bridge_market_supplier (
                market_sk BIGINT REFERENCES fact_market(market_sk),
                supplier_sk BIGINT REFERENCES dim_supplier(supplier_sk),
                holder_number SMALLINT NOT NULL,
                PRIMARY KEY (market_sk, supplier_sk, holder_number)
            )
        """))

        # 6. Alimenter les acheteurs
        conn.execute(text("""
            INSERT INTO dim_buyer (buyer_id)
            SELECT DISTINCT acheteur_id::TEXT
            FROM source_rows
            WHERE acheteur_id IS NOT NULL
              AND UPPER(TRIM(acheteur_id::TEXT)) <> 'CDL'
        """))

        # 7. Alimenter les fournisseurs
        supplier_queries = []

        for i in range(1, 4):
            supplier_queries.append(f"""
                SELECT DISTINCT
                    titulaire_id_{i}::TEXT AS supplier_id,
                    titulaire_typeidentifiant_{i}::TEXT
                        AS identifier_type
                FROM source_rows
                WHERE titulaire_id_{i} IS NOT NULL
                  AND UPPER(TRIM(titulaire_id_{i}::TEXT)) <> 'CDL'
            """)

        conn.execute(text("""
            INSERT INTO dim_supplier (supplier_id, identifier_type)
            SELECT DISTINCT supplier_id, identifier_type
            FROM (
        """ + " UNION ALL ".join(supplier_queries) + """
            ) suppliers
            ON CONFLICT (supplier_id, identifier_type) DO NOTHING
        """))

        # 8. Alimenter les catégories CPV
        conn.execute(text("""
            INSERT INTO dim_cpv (cpv_code)
            SELECT DISTINCT codecpv::TEXT
            FROM source_rows
            WHERE codecpv IS NOT NULL
              AND UPPER(TRIM(codecpv::TEXT)) <> 'CDL'
        """))

        # 9. Alimenter le calendrier
        conn.execute(text("""
            INSERT INTO dim_date
                (date_key, year, month, quarter, day)
            SELECT DISTINCT
                d::DATE,
                EXTRACT(YEAR FROM d)::INTEGER,
                EXTRACT(MONTH FROM d)::INTEGER,
                EXTRACT(QUARTER FROM d)::INTEGER,
                EXTRACT(DAY FROM d)::INTEGER
            FROM (
                SELECT datenotification AS d FROM source_rows
                UNION
                SELECT datepublicationdonnees AS d FROM source_rows
            ) dates
            WHERE d IS NOT NULL
        """))

        # 10. Alimenter la table de faits
        conn.execute(text("""
            INSERT INTO fact_market (
                source_row_id,
                source_market_id,
                buyer_sk,
                cpv_code,
                notification_date,
                publication_date,
                amount,
                duration_months,
                offers_received,
                nature,
                procedure,
                object,
                execution_code,
                execution_type_code,
                source
            )
            SELECT
                s.source_row_id,
                s.id::TEXT,
                b.buyer_sk,
                c.cpv_code,
                s.datenotification::DATE,
                s.datepublicationdonnees::DATE,
                s.montant::NUMERIC,
                s.dureemois::NUMERIC,
                s.offresrecues::NUMERIC,
                s.nature::TEXT,
                s.procedure::TEXT,
                s.objet::TEXT,
                s.lieuexecution_code::TEXT,
                s.lieuexecution_typecode::TEXT,
                s.source::TEXT
            FROM source_rows s
            LEFT JOIN dim_buyer b
                ON b.buyer_id = s.acheteur_id::TEXT
            LEFT JOIN dim_cpv c
                ON c.cpv_code = s.codecpv::TEXT
        """))

        # 11. Construire les relations marchés / titulaires
        for i in range(1, 4):
            conn.execute(text(f"""
                INSERT INTO bridge_market_supplier (
                    market_sk,
                    supplier_sk,
                    holder_number
                )
                SELECT
                    f.market_sk,
                    sp.supplier_sk,
                    {i}
                FROM source_rows s
                JOIN fact_market f
                    ON f.source_row_id = s.source_row_id
                JOIN dim_supplier sp
                    ON sp.supplier_id = s.titulaire_id_{i}::TEXT
                   AND sp.identifier_type IS NOT DISTINCT FROM
                       s.titulaire_typeidentifiant_{i}::TEXT
                WHERE s.titulaire_id_{i} IS NOT NULL
                  AND UPPER(TRIM(s.titulaire_id_{i}::TEXT)) <> 'CDL'
            """))

        # 12. Vérifier les volumes
        tables = [
            "dim_buyer",
            "dim_supplier",
            "dim_cpv",
            "dim_date",
            "fact_market",
            "bridge_market_supplier",
        ]

        print("\n========== TABLE COUNTS ==========")

        for table in tables:
            count = conn.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar_one()

            print(f"{table:30} : {count}")

        fact_count = conn.execute(
            text("SELECT COUNT(*) FROM fact_market")
        ).scalar_one()

        assert fact_count == 1000, (
            f"Nombre de faits inattendu : {fact_count}"
        )

    engine.dispose()

    print("\nSTAR SCHEMA CREATED SUCCESSFULLY!")


if __name__ == "__main__":
    build_star_schema()
