"""Make data/sample/iowa-sample-sales.csv: a small sales export to try the tool with.

It is shaped like a distributor's invoice export: one row per store, per order
day, per product group, with the column names and formats a real export might
use ("Sold To", "Store Type", "Inv Date" as MM/DD/YYYY, "Product Group", "Ext
Price" with a dollar sign and commas, "Bottles", "Zip").

The product group is the spirit family from notebook 04 (segmentation.labels:
Iowa's 48 category names gathered into 12 families), the way a distributor's
export carries an item class.

The store type stands in for a distributor's own account type, which public
data does not have. It is guessed from the store's name by the rules in
segmentation.labels (store_type), so it is rough: it is there so the sample
can show the "who doesn't fit their label" answer, and the tool says so.

The same 300 stores as before are taken (drawn at random with a fixed seed from
data/processed/iowa-store-day.csv.gz), so the file is the same every time.

The lines come from the raw Iowa download in data/raw, read a piece at a time
with the same repeat filter as the processed tables. The script then checks
that every store-day adds up to the processed store-day table, to the cent,
and stops if not.

Source: Iowa Liquor Sales 2025, Iowa Department of Revenue, CC BY 4.0 (see
data/README.md).

Run from the project folder (a few minutes):  python scripts/make_sample_sales.py
"""

import sys
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from segmentation.iowa import RepeatFilter, clean_lines, read_lines  # noqa: E402
from segmentation.labels import spirit_family, store_type  # noqa: E402

OUT = PROJECT / "data" / "sample" / "iowa-sample-sales.csv"
RAW = PROJECT / "data" / "raw"
PROCESSED = PROJECT / "data" / "processed"
STORES = 300
SEED = 2025


def chosen_stores(day: pd.DataFrame) -> set[str]:
    return set(pd.Series(sorted(day["store_no"].unique())).sample(STORES, random_state=SEED))


def main() -> None:
    found = sorted(RAW.glob("iowa*.csv")) + sorted(RAW.glob("iowa*.zip"))
    if not found:
        sys.exit(f"No file starting with 'iowa' found in {RAW}. See data/README.md for where to download it.")
    day = pd.read_csv(PROCESSED / "iowa-store-day.csv.gz", dtype={"store_no": str})
    stores = pd.read_csv(
        PROCESSED / "iowa-stores.csv", dtype={"store_no": str, "store_zip_code": str}, keep_default_na=False
    ).set_index("store_no")
    chosen = chosen_stores(day)

    print(f"Reading {found[0].name} for {STORES} stores. This takes a few minutes.", flush=True)
    repeats, parts, read = RepeatFilter(), [], 0
    for chunk in read_lines(found[0]):
        read += len(chunk)
        lines = clean_lines(repeats.keep_new(chunk))
        lines = lines[lines["store_no"].isin(chosen)]
        if len(lines):
            lines = lines.assign(product_group=lines["category_name"].map(spirit_family))
            parts.append(
                lines.groupby(["store_no", "ordered_on", "product_group"], as_index=False)[
                    ["sales_dollars", "sales_bottles"]
                ].sum()
            )
        print(f"  read {read:,} lines", flush=True)
    rows = (
        pd.concat(parts)
        .groupby(["store_no", "ordered_on", "product_group"], as_index=False)
        .sum()
        .sort_values(["ordered_on", "store_no", "product_group"], ignore_index=True)
    )
    rows["sales_dollars"] = rows["sales_dollars"].round(2)

    # Check: every store-day adds up to the processed table, to the cent.
    mine = rows.groupby(["store_no", "ordered_on"])["sales_dollars"].sum().round(2)
    theirs = day[day["store_no"].isin(chosen)].assign(ordered_on=lambda d: pd.to_datetime(d["ordered_on"]))
    theirs = theirs.set_index(["store_no", "ordered_on"])["dollars"]
    both = pd.concat([mine.rename("sample"), theirs.rename("processed")], axis=1)
    off = both[(both["sample"].fillna(0) - both["processed"].fillna(0)).abs() > 0.011]
    if len(off):
        sys.exit(f"Stopped: {len(off):,} store-days do not match the processed table, for example:\n{off.head()}")

    sample = pd.DataFrame(
        {
            "Sold To": rows["store_no"].map(stores["store_name"]) + " #" + rows["store_no"],
            "Store Type": rows["store_no"].map(stores["store_name"]).map(store_type),
            "Inv Date": rows["ordered_on"].dt.strftime("%m/%d/%Y"),
            "Product Group": rows["product_group"],
            "Ext Price": rows["sales_dollars"].map(lambda v: f"-${-v:,.2f}" if v < 0 else f"${v:,.2f}"),
            "Bottles": rows["sales_bottles"].astype(int),
            "Zip": rows["store_no"].map(stores["store_zip_code"]),
        }
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(OUT, index=False, lineterminator="\n")
    print(f"Checked: all {len(both):,} store-days match the processed table.")
    print(
        f"Wrote {len(sample):,} rows for {sample['Sold To'].nunique()} stores, {sample['Product Group'].nunique()} "
        f"product groups, to {OUT.relative_to(PROJECT)} ({OUT.stat().st_size / 1e6:.2f} MB)"
    )


if __name__ == "__main__":
    main()
