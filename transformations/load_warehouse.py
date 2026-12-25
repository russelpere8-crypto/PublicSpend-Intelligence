
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

DATA_FILE = Path("data/processed/decp_clean.parquet")


def load_warehouse():
    print("========== POSTGRESQL LOADING ==========")

    password = os.getenv("POSTGRES_PASSWORD")

    if not password:
        raise ValueError("POSTGRES_PASSWORD absent du fichier .env")

    df = pd.read_parquet(DATA_FILE)

    # Préserver les identifiants comme chaînes de caractères
    id_columns = [
        "id",
        "acheteur_id",
        "titulaire_id_1",
        "titulaire_id_2",
        "titulaire_id_3",
        "codecpv",
        "lieuexecution_code",
    ]

    for col in id_columns:
        if col in df.columns:
            df[col] = df[col].astype("string").astype(object)

    url = URL.create(
        drivername="postgresql+psycopg",
        username="publicspend",
        password=password,
        host="localhost",
        port=5436,
        database="publicspend",
    )

    engine = create_engine(url)

    with engine.begin() as connection:
        connection.execute(text(
            "DROP TABLE IF EXISTS stg_decp"
        ))

    df.to_sql(
        "stg_decp",
        engine,
        if_exists="replace",
        index=False,
        chunksize=500,
    )

    with engine.connect() as connection:
        count = connection.execute(
            text("SELECT COUNT(*) FROM stg_decp")
        ).scalar_one()

        columns = connection.execute(text("""
            SELECT COUNT(*)
            FROM information_schema.columns
            WHERE table_name = 'stg_decp'
        """)).scalar_one()

    print(f"Lignes chargées : {count}")
    print(f"Colonnes chargées : {columns}")
    print("Table créée : stg_decp")

    engine.dispose()

    print("========== LOADING COMPLETED ==========")


if __name__ == "__main__":
    load_warehouse()
