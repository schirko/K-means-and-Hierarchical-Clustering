"""Make data/sample/iowa-sample-sales.csv: a small sales export to try the tool with.

It is built from the project's own Iowa tables (data/processed), shaped like a
distributor's invoice export: one row per store per order day, with the column
names and formats a real export might use ("Sold To", "Inv Date" as
MM/DD/YYYY, "Ext Price" with a dollar sign and commas, "Zip").

300 stores are taken at random with a fixed seed, so the file is the same every
time it is made. Source: Iowa Liquor Sales 2025, Iowa Department of Revenue,
CC BY 4.0 (see data/README.md).

Run from the project folder:  python scripts/make_sample_sales.py
"""

from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / "data" / "sample" / "iowa-sample-sales.csv"


def main() -> None:
    processed = PROJECT / "data" / "processed"
    day = pd.read_csv(processed / "iowa-store-day.csv.gz", dtype={"store_no": str})
    stores = pd.read_csv(processed / "iowa-stores.csv", dtype={"store_no": str, "store_zip_code": str},
                         keep_default_na=False).set_index("store_no")
    chosen = pd.Series(sorted(day["store_no"].unique())).sample(300, random_state=2025)
    day = day[day["store_no"].isin(chosen)].sort_values(["ordered_on", "store_no"])
    sample = pd.DataFrame({
        "Sold To": day["store_no"].map(stores["store_name"]) + " #" + day["store_no"],
        "Inv Date": pd.to_datetime(day["ordered_on"]).dt.strftime("%m/%d/%Y"),
        "Ext Price": day["dollars"].map(lambda v: f"-${-v:,.2f}" if v < 0 else f"${v:,.2f}"),
        "Bottles": day["bottles"],
        "Zip": day["store_no"].map(stores["store_zip_code"]),
    })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(OUT, index=False, lineterminator="\n")
    print(f"Wrote {len(sample):,} rows for {sample['Sold To'].nunique()} stores to {OUT.relative_to(PROJECT)} "
          f"({OUT.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
