
from pathlib import Path

import pandas as pd

FILE = Path("data/processed/decp_clean.parquet")


def test_cleaned_data_integrity():
    df = pd.read_parquet(FILE)

    assert len(df) == 1000
    assert len(df.columns) == 55

    assert df["id"].notna().all()
    assert df["acheteur_id"].notna().all()
    assert df["codecpv"].notna().all()

    assert df["montant"].notna().all()
    assert (df["montant"] > 0).all()

    assert pd.api.types.is_numeric_dtype(df["montant"])
    assert pd.api.types.is_datetime64_any_dtype(
        df["datenotification"]
    )

    assert df["id"].dtype == "string" or (
        pd.api.types.is_object_dtype(df["id"])
    )

    composite_key = df[
        ["acheteur_id", "id", "codecpv"]
    ].astype("string").agg("|".join, axis=1)

    assert composite_key.is_unique
