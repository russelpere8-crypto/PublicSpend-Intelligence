
from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/decp_recent_sample.parquet")
OUTPUT_FILE = Path("data/processed/decp_clean.parquet")

NUMERIC_COLUMNS = [
    "montant",
    "dureemois",
    "offresrecues",
    "tauxavance",
    "montantmodification",
    "dureemoismodification",
    "montantactesoustraitance",
    "dureemoisactesoustraitance",
    "variationprixactesoustraitance",
    "montantmodificationactesoustraitance",
    "dureemoismodificationactesoustraitance",
    "origineue",
    "originefrance",
]

def clean_decp():
    print("========== DECP CLEANING ==========")

    df = pd.read_parquet(RAW_FILE)
    initial_rows = len(df)

    # 1. Normalisation des valeurs CDL
    for col in df.select_dtypes(include=["object", "string"]).columns:
        values = df[col].astype("string").str.strip()
        df[col] = values.mask(values.str.upper() == "CDL")

    # 2. Conversion des champs numériques
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 3. Conversion des champs de dates
    date_columns = [
        col for col in df.columns
        if "date" in col.lower()
    ]

    for col in date_columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    # 4. Vérifications
    print(f"Lignes initiales : {initial_rows}")
    print(f"Lignes après nettoyage : {len(df)}")
    print(f"Colonnes : {len(df.columns)}")
    print(f"Valeurs manquantes : {df.isna().sum().sum()}")
    print(f"Dates converties : {len(date_columns)}")

    # 5. Sauvegarde
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUTPUT_FILE, index=False)

    print(f"\nFichier généré : {OUTPUT_FILE}")
    print(f"Taille : {OUTPUT_FILE.stat().st_size / 1024:.2f} Ko")
    print("========== CLEANING COMPLETED ==========")

if __name__ == "__main__":
    clean_decp()
