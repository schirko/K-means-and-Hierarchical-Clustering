"""Downloads: each answer's full list as a CSV file (item 92).

The file is built in memory from the same result the page shows, sent to the browser, and never
written to disk. Two things make it safe and easy to open:

- **Formula injection is neutralised.** A spreadsheet treats a cell that starts with ``=``, ``+``,
  ``-``, ``@``, a tab or a carriage return as a formula. A visitor's file could hold a customer named
  ``=HYPERLINK(...)``; downloaded and opened, that would run. Every text cell starting with one of
  those characters gets a leading apostrophe, which spreadsheets show as plain text (the OWASP
  advice for CSV injection). Numbers are left alone, so a negative change stays a number.
- **UTF-8 with a byte-order mark,** so Excel shows accented customer names correctly.
"""

from __future__ import annotations

import csv
import io

import pandas as pd

from segmentation.alike import Alike, firmness
from segmentation.misfits import VERDICTS, Misfits
from segmentation.places import Places
from segmentation.slipping import Slipping

FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r")


def safe_cell(value):
    """A text value that can't be read as a formula; numbers and empty values unchanged."""
    if isinstance(value, str) and value.startswith(FORMULA_STARTS):
        return "'" + value
    return value


def to_csv_bytes(table: pd.DataFrame) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow([safe_cell(str(c)) for c in table.columns])
    for row in table.itertuples(index=False, name=None):
        writer.writerow(["" if pd.isna(v) else safe_cell(v) for v in row])
    return buffer.getvalue().encode("utf-8-sig")


def _round(series: pd.Series, places: int) -> pd.Series:
    return series.astype(float).round(places)


def slipping_table(result: Slipping) -> pd.DataFrame:
    """Every customer judged, largest first, with the figures the page shows."""
    c = result.customers
    return pd.DataFrame(
        {
            "Customer": c.index.astype(str),
            "Status": c["status"].to_numpy(),
            "Buying less": ["Yes" if b else "No" for b in c["buying_less"]],
            "Last order": c["last_order"].dt.strftime("%Y-%m-%d").to_numpy(),
            "Order days": c["orders"].to_numpy(),
            "Usual gap (days)": _round(c["typical_gap"], 1).to_numpy(),
            "Days since last order": c["days_since"].to_numpy(),
            "Usual gaps since last order": _round(c["lateness"], 2).to_numpy(),
            "Spend, last 12 months": _round(c["spend_12m"], 2).to_numpy(),
            "Spend, earlier 13 weeks": _round(c["base"], 2).to_numpy(),
            "Spend, latest 13 weeks": _round(c["recent"], 2).to_numpy(),
            "Spend change after the market (%)": _round(c["change"] * 100, 1).to_numpy(),
        }
    )


def alike_table(result: Alike) -> pd.DataFrame:
    """Every customer grouped, by group then spend, with their share in each product group."""
    order = {name: i for i, name in enumerate(result.groups.index)}  # the page's order: largest group first
    m = result.members.assign(_order=result.members["group"].map(order))
    m = m.sort_values(["_order", "spend"], ascending=[True, False])
    table = pd.DataFrame(
        {
            "Customer": m.index.astype(str),
            "Group": m["group"].to_numpy(),
            "How firmly": [firmness(x) for x in m["margin"]],
            "Border margin": _round(m["margin"], 3).to_numpy(),
            "Next nearest group": m["runner_up"].to_numpy(),
            "Spend": _round(m["spend"], 2).to_numpy(),
        }
    )
    shares = result.shares.reindex(m.index)
    for product in result.product_groups:
        table[f"{product} (% of spend)"] = _round(shares[product] * 100, 1).to_numpy()
    return table


def labels_table(result: Misfits) -> pd.DataFrame:
    """Every grouped customer, the ones that don't fit first, then by spend, with their label and group."""
    order = {verdict: i for i, verdict in enumerate(VERDICTS)}
    m = result.members.assign(_order=result.members["verdict"].map(order))
    m = m.sort_values(["_order", "spend"], ascending=[True, False])
    table = pd.DataFrame(
        {
            "Customer": m.index.astype(str),
            "Label": m["label"].fillna("").to_numpy(),
            "Verdict": m["verdict"].to_numpy(),
            "Group": m["group"].to_numpy(),
            "Group typical of the label": m["expected"].fillna("").to_numpy(),
            "How firmly": [firmness(x) for x in m["margin"]],
            "Border margin": _round(m["margin"], 3).to_numpy(),
            "Next nearest group": m["runner_up"].to_numpy(),
            "Spend": _round(m["spend"], 2).to_numpy(),
        }
    )
    if result.has_zip:
        table.insert(1, "Zip code", m["zip"].fillna("").to_numpy())
    return table


def places_table(result: Places) -> pd.DataFrame:
    """Every customer judged, largest spend first, with their zip code, zip area, position and group."""
    c = result.customers
    placed = c["lat"].notna()
    why = pd.Series("Placed by zip code", index=c.index)
    why[c["zip"].isna()] = "No zip code"
    why[c["zip"].notna() & ~placed] = "Not a US zip code area"
    return pd.DataFrame(
        {
            "Customer": c.index.astype(str),
            "Zip code": c["zip"].fillna("").to_numpy(),
            "Zip area": c["zip_area"].fillna("").to_numpy(),
            "Placed": why.to_numpy(),
            "Latitude": _round(c["lat"], 4).to_numpy(),
            "Longitude": _round(c["lon"], 4).to_numpy(),
            "Group": c["group"].fillna("Not grouped").to_numpy(),
            "Slipping-away status": c["status"].to_numpy(),
            "Spend, last 12 months": _round(c["spend_12m"], 2).to_numpy(),
        }
    )


def filename(answer: str, as_of: pd.Timestamp | None, demo: bool) -> str:
    """A plain, safe file name: what it is, which file, and the date it was judged as of."""
    stem = f"{answer}-{'sample' if demo else 'your-file'}"
    return f"{stem}-{as_of:%Y-%m-%d}.csv" if as_of is not None else f"{stem}.csv"
