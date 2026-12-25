
import pandas as pd
from pathlib import Path

FILE = Path("data/raw/decp_recent_sample.parquet")


def run_quality_checks():
    print("========== DATA QUALITY CHECK ==========")

    df = pd.read_parquet(FILE)

    total = len(df)

    # 1. Identifiants
    duplicate_ids = df["id"].duplicated().sum()
    missing_ids = df["id"].isna().sum()

    # 2. Montants
    amounts = pd.to_numeric(df["montant"], errors="coerce")

    missing_amounts = amounts.isna().sum()
    negative_amounts = (amounts < 0).sum()
    zero_amounts = (amounts == 0).sum()

    # 3. Dates
    dates = pd.to_datetime(
        df["datenotification"],
        errors="coerce"
    )

    invalid_dates = dates.isna().sum()

    # 4. Valeurs CDL
    cdl_count = (
        df.astype("string")
        .apply(lambda col: col.str.strip().str.upper().eq("CDL"))
        .sum()
        .sum()
    )

    # Rapport
    results = {
        "Total records": total,
        "Duplicate IDs": duplicate_ids,
        "Missing IDs": missing_ids,
        "Missing/invalid amounts": missing_amounts,
        "Negative amounts": negative_amounts,
        "Zero amounts": zero_amounts,
        "Invalid notification dates": invalid_dates,
        "CDL occurrences": cdl_count,
    }

    print("\nQUALITY REPORT")

    for name, value in results.items():
        print(f"{name}: {value}")

    print("\nAMOUNT STATISTICS")
    print(amounts.describe())

    print("\nDATE RANGE")
    print(f"From: {dates.min()}")
    print(f"To: {dates.max()}")

    print("\n========== CHECKS COMPLETED ==========")


if __name__ == "__main__":
    run_quality_checks()
