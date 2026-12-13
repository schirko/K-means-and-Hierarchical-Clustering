"""Turn the Iowa Liquor Sales download into small tables the project can use.

The download is about 3 million invoice lines in several CSV files inside
one zip.  Nothing here loads it all at once: the files are read a piece at
a time and added up as they go.

Three tables come out:

  store-day       one row per store per day it ordered
  store-category  one row per store per month per type of spirit
  stores          one row per store: latest name, address, first and last order

Returns (lines with negative amounts) are netted off: they reduce the
store's total for that day.  The amount returned is also kept in its own
column so it can be looked at separately.

Repeated lines are removed.  The 2025 download holds every invoice line
twice from 16 October onward.  A line is treated as a repeat only when
every column, including the invoice line number, matches a line already
read.
"""

import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

LINE_COLUMNS = [
    "ordered_on",
    "store_no",
    "store_name",
    "store_address",
    "store_city",
    "store_zip_code",
    "county_name",
    "category_name",
    "sales_bottles",
    "sales_dollars",
    "sales_liters",
]
NUMBER_COLUMNS = ["sales_bottles", "sales_dollars", "sales_liters"]


def read_lines(path, chunk_rows=200_000):
    """Yield the download a piece at a time, as text, from a .zip or a .csv."""
    path = Path(path)
    # Every column is read, so that a repeated line can be recognized as
    # identical in all of them.
    options = dict(chunksize=chunk_rows, dtype=str, keep_default_na=False)
    if path.suffix.lower() != ".zip":
        yield from pd.read_csv(path, **options)
        return
    with zipfile.ZipFile(path) as archive:
        names = sorted(n for n in archive.namelist() if n.lower().endswith(".csv"))
        if not names:
            raise ValueError(f"No .csv file inside {path.name}")
        for name in names:
            with archive.open(name) as handle:
                yield from pd.read_csv(handle, **options)


class RepeatFilter:
    """Remove lines that are exact repeats of a line already read.

    Each line is reduced to a 64-bit fingerprint of all its columns, and
    the fingerprints seen so far are remembered.  That costs about 8 bytes
    a line, where keeping the lines themselves would cost hundreds.  Two
    different lines sharing a fingerprint is possible in principle; for a
    few million lines the chance is far below one in a million.
    """

    def __init__(self):
        self._seen = np.array([], dtype=np.uint64)
        self.removed_by_month = Counter()
        self.read_by_month = Counter()

    def keep_new(self, chunk):
        prints = pd.util.hash_pandas_object(chunk, index=False).to_numpy()
        repeat = pd.Series(prints).duplicated().to_numpy() | np.isin(prints, self._seen)
        self._seen = np.concatenate([self._seen, prints[~repeat]])

        month = chunk["ordered_on"].str[:7]
        self.read_by_month.update(month.value_counts().to_dict())
        self.removed_by_month.update(month[repeat].value_counts().to_dict())
        return chunk[~repeat]


def clean_lines(chunk):
    """Give a piece of the download proper types.

    Store numbers stay as text, because some start with a zero.  A line
    whose date or amounts cannot be read is an error, not something to
    skip silently.
    """
    lines = chunk[LINE_COLUMNS].copy()
    lines["ordered_on"] = pd.to_datetime(lines["ordered_on"], format="%Y-%m-%d")
    for col in NUMBER_COLUMNS:
        lines[col] = pd.to_numeric(lines[col])
    lines["month"] = lines["ordered_on"].dt.strftime("%Y-%m")
    lines["returned_dollars"] = lines["sales_dollars"].clip(upper=0).abs()
    return lines


def build_tables(chunks):
    """Add up cleaned pieces into the three tables.

    Returns (store_day, store_category, stores, totals) where totals is a
    dict of grand totals taken straight from the lines that were kept, for
    checking the tables against.  It also records how many lines were read
    and how many were removed as repeats, in total and by month.
    """
    day_parts, category_parts, store_parts = [], [], []
    totals = {"lines": 0, "dollars": 0.0, "bottles": 0.0, "liters": 0.0, "returned_dollars": 0.0}
    repeats = RepeatFilter()

    for chunk in chunks:
        lines = clean_lines(repeats.keep_new(chunk))
        if lines.empty:
            continue
        totals["lines"] += len(lines)
        totals["dollars"] += lines["sales_dollars"].sum()
        totals["bottles"] += lines["sales_bottles"].sum()
        totals["liters"] += lines["sales_liters"].sum()
        totals["returned_dollars"] += lines["returned_dollars"].sum()

        day_parts.append(
            lines.groupby(["store_no", "ordered_on"], as_index=False).agg(
                dollars=("sales_dollars", "sum"),
                bottles=("sales_bottles", "sum"),
                liters=("sales_liters", "sum"),
                returned_dollars=("returned_dollars", "sum"),
                lines=("sales_dollars", "size"),
            )
        )
        category_parts.append(
            lines.groupby(["store_no", "month", "category_name"], as_index=False).agg(
                dollars=("sales_dollars", "sum"),
                bottles=("sales_bottles", "sum"),
                liters=("sales_liters", "sum"),
            )
        )
        store_parts.append(
            lines[
                ["store_no", "ordered_on", "store_name", "store_address", "store_city",
                 "store_zip_code", "county_name"]
            ].drop_duplicates()
        )

    if not day_parts:
        raise ValueError("No lines were read")

    totals["lines_read"] = sum(repeats.read_by_month.values())
    totals["repeats_removed"] = sum(repeats.removed_by_month.values())
    totals["read_by_month"] = dict(sorted(repeats.read_by_month.items()))
    totals["repeats_by_month"] = {m: repeats.removed_by_month.get(m, 0) for m in totals["read_by_month"]}

    store_day = (
        pd.concat(day_parts)
        .groupby(["store_no", "ordered_on"], as_index=False)
        .sum()
        .sort_values(["store_no", "ordered_on"], ignore_index=True)
    )
    store_category = (
        pd.concat(category_parts)
        .groupby(["store_no", "month", "category_name"], as_index=False)
        .sum()
        .sort_values(["store_no", "month", "category_name"], ignore_index=True)
    )
    stores = _describe_stores(pd.concat(store_parts).drop_duplicates(), store_day)

    for table in (store_day, store_category):
        for col in ("dollars", "liters", "returned_dollars"):
            if col in table:
                table[col] = table[col].round(2)
    return store_day, store_category, stores, totals


def _describe_stores(sightings, store_day):
    """One row per store: its latest name and latest known address."""
    sightings = sightings.sort_values(["store_no", "ordered_on"])
    latest = sightings.groupby("store_no", as_index=False).tail(1)[["store_no", "store_name"]]
    names_used = sightings.groupby("store_no")["store_name"].nunique().rename("names_used")

    located = sightings[sightings["store_zip_code"] != ""]
    address = located.groupby("store_no", as_index=False).tail(1)[
        ["store_no", "store_address", "store_city", "store_zip_code", "county_name"]
    ]

    activity = store_day.groupby("store_no").agg(
        first_order=("ordered_on", "min"),
        last_order=("ordered_on", "max"),
        order_days=("ordered_on", "size"),
        dollars=("dollars", "sum"),
    )
    stores = (
        latest.merge(names_used, on="store_no")
        .merge(address, on="store_no", how="left")
        .merge(activity, on="store_no")
        .fillna({"store_address": "", "store_city": "", "store_zip_code": "", "county_name": ""})
        .sort_values("store_no", ignore_index=True)
    )
    stores["dollars"] = stores["dollars"].round(2)
    return stores


def check_tables(store_day, store_category, stores, totals, tolerance=0.01):
    """Compare the tables' totals with the grand totals from the lines.

    Returns a list of problems in plain words; an empty list means every
    dollar, bottle and line in the download is accounted for.
    """
    problems = []
    checks = [
        ("store-day lines", store_day["lines"].sum(), totals["lines"]),
        ("store-day dollars", store_day["dollars"].sum(), totals["dollars"]),
        ("store-day bottles", store_day["bottles"].sum(), totals["bottles"]),
        ("store-day returned dollars", store_day["returned_dollars"].sum(), totals["returned_dollars"]),
        ("store-category dollars", store_category["dollars"].sum(), totals["dollars"]),
        ("store-category bottles", store_category["bottles"].sum(), totals["bottles"]),
        ("stores dollars", stores["dollars"].sum(), totals["dollars"]),
        ("stores order days", stores["order_days"].sum(), len(store_day)),
    ]
    for name, found, expected in checks:
        # Rounding each row to cents can move a large total by a few dollars.
        allowed = max(tolerance, abs(expected) * 1e-6)
        if abs(found - expected) > allowed:
            problems.append(f"{name}: tables say {found:,.2f}, lines say {expected:,.2f}")
    if "lines_read" in totals and totals["lines_read"] - totals["repeats_removed"] != totals["lines"]:
        problems.append("lines read less repeats removed does not equal lines kept")
    if stores["store_no"].duplicated().any():
        problems.append("stores table has a store number more than once")
    if set(stores["store_no"]) != set(store_day["store_no"]):
        problems.append("stores table and store-day table list different stores")
    return problems


def monthly_health(store_day, totals, low=0.6, high=1.4):
    """A month-by-month table for spotting a month that does not look right.

    For each month: lines read, repeats removed, lines kept, days on which
    a store ordered, lines per order day, and dollars.  A month is marked
    unusual when its lines per order day is well away from the typical
    month.  A check that the tables add up cannot catch a download that is
    itself wrong; this one can.
    """
    month = store_day["ordered_on"].dt.strftime("%Y-%m")
    table = store_day.groupby(month).agg(
        order_days=("store_no", "size"), lines_kept=("lines", "sum"), dollars=("dollars", "sum")
    )
    table.index.name = "month"
    table.insert(0, "lines_read", pd.Series(totals["read_by_month"]))
    table.insert(1, "repeats_removed", pd.Series(totals["repeats_by_month"]))
    table["lines_per_order_day"] = table["lines_kept"] / table["order_days"]
    typical = table["lines_per_order_day"].median()
    ratio = table["lines_per_order_day"] / typical
    table["unusual"] = (ratio < low) | (ratio > high)
    return table
