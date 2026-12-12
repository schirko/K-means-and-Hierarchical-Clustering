"""Build the small Iowa tables from the download.

Run from the project folder:

    python scripts/build_iowa_tables.py

Reads the Iowa file in data/raw a piece at a time and writes to
data/processed:

    iowa-store-day.csv.gz        one row per store per day it ordered
    iowa-store-category.csv.gz   one row per store per month per type of spirit
    iowa-stores.csv              one row per store
    iowa-build-report.txt        totals, and a check that nothing was lost

The outputs are small enough to commit.  The download is not.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from segmentation.iowa import build_tables, check_tables, read_lines  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"


def progress(chunks):
    done = 0
    for chunk in chunks:
        done += len(chunk)
        print(f"  read {done:,} lines", flush=True)
        yield chunk


def main():
    found = sorted(RAW.glob("iowa*.csv")) + sorted(RAW.glob("iowa*.zip"))
    if not found:
        sys.exit(f"No file starting with 'iowa' found in {RAW}")
    source = found[0]
    print(f"Reading {source.name}. This can take several minutes.")

    store_day, store_category, stores, totals = build_tables(progress(read_lines(source)))
    problems = check_tables(store_day, store_category, stores, totals)

    OUT.mkdir(parents=True, exist_ok=True)
    store_day.to_csv(OUT / "iowa-store-day.csv.gz", index=False)
    store_category.to_csv(OUT / "iowa-store-category.csv.gz", index=False)
    stores.to_csv(OUT / "iowa-stores.csv", index=False)

    report = [
        f"Source: {source.name}",
        "",
        "Totals taken straight from the invoice lines",
        f"  Lines:             {totals['lines']:>16,}",
        f"  Dollars (net):     {totals['dollars']:>16,.2f}",
        f"  Bottles (net):     {totals['bottles']:>16,.0f}",
        f"  Liters (net):      {totals['liters']:>16,.2f}",
        f"  Dollars returned:  {totals['returned_dollars']:>16,.2f}",
        "",
        "Tables written",
        f"  iowa-store-day.csv.gz       {len(store_day):>10,} rows",
        f"  iowa-store-category.csv.gz  {len(store_category):>10,} rows",
        f"  iowa-stores.csv             {len(stores):>10,} rows",
        "",
        "About the stores",
        f"  Stores:                         {len(stores):>8,}",
        f"  Stores with no zip code:        {(stores['store_zip_code'] == '').sum():>8,}",
        f"  Stores that used several names: {(stores['names_used'] > 1).sum():>8,}",
        f"  First order date:               {store_day['ordered_on'].min():%Y-%m-%d}",
        f"  Last order date:                {store_day['ordered_on'].max():%Y-%m-%d}",
        f"  Store-days with a net return:   {(store_day['dollars'] < 0).sum():>8,}",
        "",
        "Check: do the tables add up to the invoice lines?",
    ]
    report += ["  PASSED: every line, dollar and bottle is accounted for."] if not problems else [f"  FAILED: {p}" for p in problems]
    (OUT / "iowa-build-report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n" + "\n".join(report))
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
