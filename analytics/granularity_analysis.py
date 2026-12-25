
import pandas as pd

FILE = "data/raw/decp_recent_sample.parquet"

df = pd.read_parquet(FILE)

print("========== GRANULARITY ANALYSIS ==========")

# 1. Identifiants répétés
id_counts = df["id"].value_counts()
repeated_ids = id_counts[id_counts > 1]

print("\n1. IDENTIFIANTS")
print("Total de lignes :", len(df))
print("Identifiants uniques :", df["id"].nunique())
print("Identifiants apparaissant plusieurs fois :", len(repeated_ids))
print("Lignes supplémentaires liées aux répétitions :", df["id"].duplicated().sum())

print("\nTop 10 des identifiants répétés :")
print(repeated_ids.head(10).to_string())

# 2. Clé composite exploratoire
key_columns = ["acheteur_id", "id", "codecpv"]

groups = (
    df.groupby(key_columns, dropna=False)
    .size()
    .reset_index(name="row_count")
)

repeated_keys = groups[groups["row_count"] > 1]

print("\n2. CLÉ COMPOSITE")
print("Clés composites uniques :", len(groups))
print("Clés composites répétées :", len(repeated_keys))
print("Lignes appartenant à ces clés :", repeated_keys["row_count"].sum())

print("\nTop 10 des clés composites répétées :")
print(
    repeated_keys
    .sort_values("row_count", ascending=False)
    .head(10)
    .to_string(index=False)
)

# 3. Doublons strictement identiques
print("\n3. DOUBLONS EXACTS")
print("Lignes exactement identiques :", df.duplicated().sum())

# 4. Examiner quelques lignes répétées
if not repeated_ids.empty:
    sample_id = repeated_ids.index[0]

    columns = [
        "id", "acheteur_id", "codecpv", "objet",
        "titulaire_id_1", "datenotification",
        "montant", "idmodification"
    ]

    print("\n4. EXEMPLE D'IDENTIFIANT RÉPÉTÉ :", sample_id)
    print(
        df.loc[df["id"] == sample_id, columns]
        .to_string(index=False)
    )

print("\n========== ANALYSIS COMPLETED ==========")
