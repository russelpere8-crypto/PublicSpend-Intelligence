
import pandas as pd
from pathlib import Path

df = pd.read_parquet("data/raw/decp_sample.parquet")

print("========== DUPLICATE INVESTIGATION ==========")

# 1. Identifiants simples
print("\n1. IDENTIFIANTS")
print("Total rows:", len(df))
print("Unique market IDs:", df["id"].nunique())
print("Duplicated ID rows:", df["id"].duplicated().sum())

# 2. Clé composite
key_columns = ["acheteur_id", "id", "codecpv"]

df["market_key"] = (
    df[key_columns]
    .fillna("UNKNOWN")
    .astype(str)
    .agg("|".join, axis=1)
)

print("\n2. COMPOSITE KEY")
print("Unique composite keys:", df["market_key"].nunique())
print("Duplicated composite rows:", df["market_key"].duplicated().sum())

# 3. Doublons strictement identiques
print("\n3. EXACT DUPLICATES")
print("Exact duplicate rows:", df.duplicated().sum())

# 4. Marchés les plus répétés
print("\n4. MOST REPEATED IDS")
print(
    df["id"]
    .value_counts()
    .head(10)
    .to_string()
)

# 5. Examiner un identifiant répété
duplicated_ids = df.loc[
    df["id"].duplicated(keep=False),
    "id"
]

if not duplicated_ids.empty:
    sample_id = duplicated_ids.iloc[0]

    print("\n5. EXAMPLE OF REPEATED MARKET ID")
    print(
        df.loc[
            df["id"] == sample_id,
            [
                "id",
                "acheteur_id",
                "codecpv",
                "titulaire_id_1",
                "titulaire_id_2",
                "idmodification",
                "datenotification",
                "montant",
            ],
        ].to_string(index=False)
    )

print("\n========== INVESTIGATION COMPLETED ==========")
