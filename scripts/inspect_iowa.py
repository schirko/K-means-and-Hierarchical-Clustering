"""Summarize the downloaded Iowa Liquor Sales file without loading it all at once.

Run from the project folder:

    python scripts/inspect_iowa.py

It finds the Iowa download in data/raw (a .zip or a .csv), reads every
CSV inside it in pieces so memory stays low, and writes a plain-text
summary to data/iowa-summary.txt.  The summary is small and safe to
commit; the download itself is not.
"""

import sys
import zipfile
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
OUT = RAW.parent / "iowa-summary.txt"
CHUNK_ROWS = 200_000
MAX_DISTINCT = 50_000  # stop counting distinct values in a column beyond this


def find_download():
    """Return the Iowa file in data/raw, preferring a .csv over a .zip."""
    found = sorted(RAW.glob("iowa*.csv")) + sorted(RAW.glob("iowa*.zip"))
    if not found:
        sys.exit(f"No file starting with 'iowa' found in {RAW}")
    return found[0]


def list_tables(path):
    """Return (description lines, list of functions that each open one CSV)."""
    if path.suffix.lower() != ".zip":
        lines = [f"File: {path.name} ({path.stat().st_size / 1e6:,.0f} MB)"]
        return lines, [(path.name, lambda: open(path, "rb"))]

    archive = zipfile.ZipFile(path)
    lines = [f"File: {path.name} ({path.stat().st_size / 1e6:,.0f} MB zipped)", "Inside the zip:"]
    for item in archive.infolist():
        lines.append(f"  {item.filename}  ({item.file_size / 1e6:,.0f} MB unzipped)")
    tables = sorted(
        (i for i in archive.infolist() if i.filename.lower().endswith(".csv")),
        key=lambda i: i.filename,
    )
    if not tables:
        sys.exit("\n".join(lines + ["No .csv file inside the zip."]))
    lines.append(f"Reading all {len(tables)} CSV files.")
    return lines, [(i.filename, lambda i=i: archive.open(i)) for i in tables]


def summarize(tables):
    rows = 0
    rows_per_file = []
    columns = None
    filled = None
    distinct = {}
    capped = set()
    first_rows = None
    smallest, largest = {}, {}          # compared as text
    number_ok, number_min, number_max, number_sum = {}, {}, {}, {}

    for name, opener in tables:
        file_rows = 0
        with opener() as handle:
            for chunk in pd.read_csv(handle, chunksize=CHUNK_ROWS, dtype=str, keep_default_na=False):
                if columns is None:
                    columns = list(chunk.columns)
                    first_rows = chunk.head(3)
                    filled = pd.Series(0, index=columns)
                    distinct = {c: set() for c in columns}
                    number_ok = {c: 0 for c in columns}
                elif list(chunk.columns) != columns:
                    sys.exit(f"{name} has different columns from the first file.")

                rows += len(chunk)
                file_rows += len(chunk)
                filled += (chunk != "").sum()
                for col in columns:
                    values = chunk[col][chunk[col] != ""]
                    if not len(values):
                        continue
                    if col not in capped:
                        distinct[col].update(values.unique())
                        if len(distinct[col]) > MAX_DISTINCT:
                            capped.add(col)
                            distinct[col] = set()
                    low, high = values.min(), values.max()
                    smallest[col] = low if col not in smallest else min(smallest[col], low)
                    largest[col] = high if col not in largest else max(largest[col], high)

                    numbers = pd.to_numeric(values, errors="coerce").dropna()
                    number_ok[col] += len(numbers)
                    if len(numbers):
                        number_min[col] = min(number_min.get(col, numbers.min()), numbers.min())
                        number_max[col] = max(number_max.get(col, numbers.max()), numbers.max())
                        number_sum[col] = number_sum.get(col, 0.0) + numbers.sum()
                print(f"  {name}: {file_rows:,} rows so far ({rows:,} in total)", flush=True)
        rows_per_file.append((name, file_rows))

    lines = ["", "Rows in each file:"]
    lines += [f"  {name}: {count:,}" for name, count in rows_per_file]
    lines += ["", f"Rows: {rows:,}", f"Columns: {len(columns)}", ""]

    lines.append(f"{'Column':<24}{'Filled':>12}{'Empty':>12}{'Distinct':>13}  Example")
    for col in columns:
        count = f"over {MAX_DISTINCT:,}" if col in capped else f"{len(distinct[col]):,}"
        lines.append(
            f"{col[:23]:<24}{filled[col]:>12,}{rows - filled[col]:>12,}{count:>13}  {first_rows[col].iloc[0][:40]}"
        )

    lines += ["", "Columns that hold numbers (smallest, largest, total):"]
    for col in columns:
        if filled[col] and number_ok[col] == filled[col]:
            lines.append(
                f"  {col[:23]:<24}{number_min[col]:>16,.2f}{number_max[col]:>16,.2f}{number_sum[col]:>22,.2f}"
            )

    lines += ["", "Other columns (first and last value in alphabetical order):"]
    for col in columns:
        if not (filled[col] and number_ok[col] == filled[col]):
            lines.append(f"  {col[:23]:<24}{str(smallest.get(col, ''))[:30]:<32}{str(largest.get(col, ''))[:30]}")

    lines += ["", "First three rows, one value per line:"]
    for n, (_, row) in enumerate(first_rows.iterrows(), start=1):
        lines.append(f"  Row {n}")
        for col, value in row.items():
            lines.append(f"    {col}: {value[:70]}")
    return lines


def main():
    path = find_download()
    print(f"Reading {path.name}. This can take several minutes.")
    header, tables = list_tables(path)
    body = summarize(tables)
    OUT.write_text("\n".join(header + body) + "\n", encoding="utf-8")
    print(f"\nDone. Summary written to {OUT}")


if __name__ == "__main__":
    main()
