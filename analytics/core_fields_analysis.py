
import pandas as pd

FILE = "data/raw/decp_recent_sample.parquet"

CORE_FIELDS = [
    "id",
    "acheteur_id",
    "codecpv",
    "objet",
    "titulaire_id_1",
    "montant",
    "datenotification",
    "datepublicationdonnees",
    "procedure",
    "nature",
    "lieuexecution_code",
    "lieuexecution_typecode",
    "dureemois",
    "offresrecues",
    "source",
]

def main():
    df = pd.read_parquet(FILE)

    print("========== CORE FIELDS ANALYSIS ==========")

    for col in CORE_FIELDS:
        values = df[col].astype("string").str.strip()
        missing = (
            values.isna()
            | values.str.upper().eq("CDL").fillna(False)
            | values.eq("").fillna(False)
        )

        percentage = round(missing.mean() * 100, 2)

        print(
            f"{col:30} "
            f"Missing: {missing.sum():4} "
            f"({percentage:6.2f}%)"
        )

    print("\n========== COMPLETED ==========")

if __name__ == "__main__":
    main()
