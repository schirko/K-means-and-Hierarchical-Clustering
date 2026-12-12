"""Summarize the downloaded Iowa Liquor Sales file without loading it all at once.

Run from the project folder:

    python scripts/inspect_iowa.py

It finds the Iowa download in data/raw (a .zip or a .csv), reads it in
pieces so memory stays low, and writes a plain-text summary to
data/iowa-summary.txt.  The summary is small and safe to commit; the
download itself is not.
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


def open_table(path):
    """Return (description lines, open file handle) for the CSV to read."""
    if path.suffix.lower() != ".zip":
        return [f"File: {path.name} ({path.stat().st_size / 1e6:,.0f} MB)"], open(path, "rb")

    archive = zipfile.ZipFile(path)
    lines = [f"File: {path.name} ({path.stat().st_size / 1e6:,.0f} MB zipped)", "Inside the zip:"]
    for item in archive.infolist():
        lines.append(f"  {item.filename}  ({item.file_size / 1e6:,.0f} MB unzipped)")
    tables = [i for i in archive.infolist() if i.filename.lower().endswith(".csv")]
    if not tables:
        sys.exit("\n".join(lines + ["No .csv file inside the zip."]))
    biggest = max(tables, key=lambda i: i.file_size)
    lines.append(f"Reading: {biggest.filename}")
    return lines, archive.open(biggest)


def summarize(handle):
    rows = 0
    filled = None
    distinct = {}
    capped = set()
    first_rows = None
    smallest, largest = {}, {}

    reader = pd.read_csv(handle, chunksize=CHUNK_ROWS, dtype=str, keep_default_na=False)
    for chunk in reader:
        if first_rows is None:
            first_rows = chunk.head(3)
            filled = pd.Series(0, index=chunk.columns)
            distinct = {c: set() for c in chunk.columns}
        rows += len(chunk)
        filled += (chunk != "").sum()
        for col in chunk.columns:
            values = chunk[col][chunk[col] != ""]
            if col not in capped:
                distinct[col].update(values.unique())
                if len(distinct[col]) > MAX_DISTINCT:
                    capped.add(col)
                    distinct[col] = set()
            if len(values):
                low, high = values.min(), values.max()
                smallest[col] = low if col not in smallest else min(smallest[col], low)
                largest[col] = high if col not in largest else max(largest[col], high)
        print(f"  read {rows:,} rows", flush=True)

    lines = ["", f"Rows: {rows:,}", f"Columns: {len(filled)}", ""]
    lines.append(f"{'Column':<34}{'Filled':>12}{'Empty':>12}{'Distinct':>12}  Example")
    for col in filled.index:
        count = f"over {MAX_DISTINCT:,}" if col in capped else f"{len(distinct[col]):,}"
        example = first_rows[col].iloc[0][:40]
        lines.append(f"{col[:33]:<34}{filled[col]:>12,}{rows - filled[col]:>12,}{count:>12}  {example}")

    lines += ["", "Smallest and largest text value in each column (dates and numbers are compared as text):"]
    for col in filled.index:
        lines.append(f"  {col[:33]:<34}{str(smallest.get(col, ''))[:28]:<30}{str(largest.get(col, ''))[:28]}")

    lines += ["", "First three rows, one value per line:"]
    for n, (_, row) in enumerate(first_rows.iterrows(), start=1):
        lines.append(f"  Row {n}")
        for col, value in row.items():
            lines.append(f"    {col}: {value[:70]}")
    return lines


def main():
    path = find_download()
    print(f"Reading {path.name}. This can take a few minutes.")
    header, handle = open_table(path)
    with handle:
        body = summarize(handle)
    OUT.write_text("\n".join(header + body) + "\n", encoding="utf-8")
    print(f"\nDone. Summary written to {OUT}")


if __name__ == "__main__":
    main()
