
from pathlib import Path

import pandas as pd

FILE = Path("data/raw/decp_recent_sample.parquet")


def analyze_missing_values():
    df = pd.read_parquet(FILE)

    print("========== MISSING VALUES ANALYSIS ==========")
    print(f"Total records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    report = pd.DataFrame({
        "column": df.columns,
        "null_count": df.isna().sum().values,
        "cdl_count": [
            df[col].astype("string").str.strip().str.upper()
            .eq("CDL").sum()
            for col in df.columns
        ],
    })

    report["total_missing"] = (
        report["null_count"] + report["cdl_count"]
    )

    report["missing_percentage"] = (
        report["total_missing"] / len(df) * 100
    ).round(2)

    report = report.sort_values(
        "missing_percentage", ascending=False
    )

    print("\nTOP 20 MOST INCOMPLETE COLUMNS")
    print(report.head(20).to_string(index=False))

    print("\nCOMPLETENESS SUMMARY")
    print(f"Total CDL occurrences: {report['cdl_count'].sum()}")
    print(f"Total native nulls: {report['null_count'].sum()}")

    print("\nCOLUMNS WITH MORE THAN 50% MISSING VALUES")
    print(
        report[report["missing_percentage"] > 50]
        .to_string(index=False)
    )

    print("\n========== ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    analyze_missing_values()
