
import time
from pathlib import Path

import pandas as pd
import requests

BASE_URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/"
    "catalog/datasets/decp-2022-marches-valides/records"
)

BATCH_SIZE = 100
MAX_RECORDS = 1000

OUTPUT_DIR = Path("data/raw")
OUTPUT_FILE = OUTPUT_DIR / "decp_recent_sample.parquet"


def ingest_decp():
    session = requests.Session()

    records = []
    offset = 0

    print("========== DECP INGESTION ==========")
    print(f"Objectif : {MAX_RECORDS} marchés")

    while len(records) < MAX_RECORDS:
        limit = min(BATCH_SIZE, MAX_RECORDS - len(records))

        params = {
            "limit": limit,
            "offset": offset,
            "order_by": "datepublicationdonnees DESC"
        }

        response = session.get(
            BASE_URL,
            params=params,
            timeout=30
        )
        response.raise_for_status()

        data = response.json()
        batch = data.get("results", [])

        if not batch:
            break

        records.extend(batch)
        offset += len(batch)

        print(
            f"Lot récupéré : {len(batch)} | "
            f"Total : {len(records)}"
        )

        time.sleep(0.2)

    if not records:
        raise RuntimeError("Aucune donnée récupérée.")

    df = pd.DataFrame(records)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUTPUT_FILE, index=False)

    print("\n========== INGESTION TERMINÉE ==========")
    print(f"Enregistrements : {len(df)}")
    print(f"Colonnes : {len(df.columns)}")
    print(f"Fichier : {OUTPUT_FILE}")
    print(f"Taille : {OUTPUT_FILE.stat().st_size / 1024:.2f} Ko")

    session.close()


if __name__ == "__main__":
    ingest_decp()
