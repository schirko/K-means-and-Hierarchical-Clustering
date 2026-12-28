"""Checking a sales file before any answer is worked out from it.

Why this exists: the Iowa file used in notebooks 3 to 6 added up perfectly
and still held every invoice line twice from 16 October onward. Adding up is
not the same as being right. Every file a visitor uploads gets the checks the
Iowa file needed, in plain words, before the tool answers anything.

Input is the uploaded table (all text) and the visitor's choice of columns.
Nothing here keeps or logs the data.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .columns import parse_amounts, parse_dates

OK, NOTE, WARNING = "ok", "note", "warning"


@dataclass
class Finding:
    level: str  # ok, note or warning
    title: str
    detail: str


@dataclass
class FileCheck:
    rows: int
    rows_used: int
    customers: int
    first_date: pd.Timestamp | None
    last_date: pd.Timestamp | None
    months: int
    total: float
    date_format: str | None
    monthly: pd.DataFrame  # month, lines, amount
    findings: list[Finding] = field(default_factory=list)

    @property
    def warnings(self) -> int:
        return sum(f.level == WARNING for f in self.findings)


def _pct(part: int, whole: int) -> str:
    share = part / whole if whole else 0
    return "under 0.1%" if 0 < share < 0.001 else f"{share:.1%}"


def check_file(table: pd.DataFrame, mapping: dict[str, str | None], today: pd.Timestamp | None = None) -> FileCheck:
    today = pd.Timestamp(today or pd.Timestamp.now().normalize())
    rows = len(table)
    customer = table[mapping["customer"]].astype(str).str.strip()
    dates, date_format = parse_dates(table[mapping["date"]])
    amounts = parse_amounts(table[mapping["amount"]])
    findings: list[Finding] = []

    # 1. Repeated lines: the Iowa lesson.
    repeated = int(table.duplicated(keep="first").sum())
    if repeated:
        by_month = dates[table.duplicated(keep="first")].dt.to_period("M").value_counts().sort_index()
        where = ""
        if len(by_month):
            top = by_month.idxmax()
            where = f" Most are in {top.strftime('%B %Y')} ({by_month.max():,})."
        level = WARNING if repeated / rows >= 0.01 else NOTE
        findings.append(
            Finding(
                level,
                f"{repeated:,} lines are exact repeats of another line ({_pct(repeated, rows)})",
                "Every column is the same as an earlier line. Sometimes that is real (two identical "
                "orders on one day); often it is an export that ran twice. The answers count every "
                "line as it is, so remove repeats that shouldn't be there and upload again." + where,
            )
        )
    else:
        findings.append(
            Finding(
                OK,
                "No line is an exact repeat of another",
                "The check that caught a fault in the state of Iowa's published sales file found nothing here.",
            )
        )

    # 2. Values that could not be read.
    blank_customer = int((customer == "").sum())
    bad_dates = int(dates.isna().sum())
    bad_amounts = int(amounts.isna().sum())
    for count, what, hint in [
        (blank_customer, "have no customer", "They are left out of every answer."),
        (
            bad_dates,
            "have a date the tool could not read",
            "They are left out. Dates like 2025-03-31 or 03/31/2025 read best.",
        ),
        (
            bad_amounts,
            "have an amount the tool could not read",
            "They are left out. Plain numbers like 1234.50 read best.",
        ),
    ]:
        if count:
            level = WARNING if count / rows >= 0.02 else NOTE
            findings.append(Finding(level, f"{count:,} lines {what} ({_pct(count, rows)})", hint))
    usable = (customer != "") & dates.notna() & amounts.notna()
    rows_used = int(usable.sum())
    if rows_used == 0:
        findings.append(
            Finding(
                WARNING,
                "No line has a readable customer, date and amount",
                "Check that the right columns were chosen on the previous page.",
            )
        )
        return FileCheck(
            rows, 0, 0, None, None, 0, 0.0, date_format, pd.DataFrame(columns=["month", "lines", "amount"]), findings
        )

    customer, dates, amounts = customer[usable], dates[usable], amounts[usable]

    # 3. Credits and returns.
    negatives = int((amounts < 0).sum())
    if negatives:
        findings.append(
            Finding(
                NOTE,
                f"{negatives:,} lines have a negative amount ({_pct(negatives, rows_used)})",
                "Usually credits or returns. They are kept, so a customer's total is net of them.",
            )
        )

    # 4. Dates in the future.
    future = int((dates > today).sum())
    if future:
        findings.append(
            Finding(
                WARNING,
                f"{future:,} lines are dated after today",
                "Check the date column and its format. They are kept for now.",
            )
        )

    # 5. Months that look wrong.
    months = dates.dt.to_period("M")
    monthly = (
        pd.DataFrame({"month": months, "amount": amounts})
        .groupby("month")
        .agg(lines=("amount", "size"), amount=("amount", "sum"))
        .reset_index()
    )
    full = monthly.iloc[1:-1] if len(monthly) > 2 else monthly.iloc[0:0]
    if len(full) >= 3:
        median_lines = full["lines"].median()
        odd = full[(full["lines"] >= 1.75 * median_lines) | (full["lines"] <= 0.5 * median_lines)]
        if len(odd):
            names = ", ".join(m.strftime("%B %Y") for m in odd["month"].head(4))
            findings.append(
                Finding(
                    WARNING,
                    f"{len(odd)} month{'s' if len(odd) > 1 else ''} with far more or far fewer lines than usual: {names}",
                    f"A usual month has about {median_lines:,.0f} lines. A month with three-quarters more, or half as many, "
                    "can be a real event, but it is also what a repeated or partial export looks like.",
                )
            )
    gaps = pd.period_range(months.min(), months.max(), freq="M").difference(pd.PeriodIndex(monthly["month"]))
    if len(gaps):
        findings.append(
            Finding(
                WARNING,
                f"{len(gaps)} month{'s' if len(gaps) > 1 else ''} with no lines at all: "
                + ", ".join(m.strftime("%B %Y") for m in gaps[:4]),
                "Check that the export covered the whole period.",
            )
        )
    if len(monthly) >= 2:
        first, last = dates.min(), dates.max()
        if first.day > 7 or last.day < (last + pd.offsets.MonthEnd(0)).day - 7:
            findings.append(
                Finding(
                    NOTE,
                    "The first or last month is only partly covered",
                    f"The file runs from {first:%d %B %Y} to {last:%d %B %Y}. Partial months look low on the chart.",
                )
            )

    # 6. Enough history and enough customers for the answers.
    span_days = (dates.max() - dates.min()).days
    if span_days < 330:
        findings.append(
            Finding(
                WARNING,
                f"The file covers {span_days + 1} days, under a year",
                "The slipping-away answer judges each customer against their own usual rhythm, which "
                "needs about a year of history to be fair.",
            )
        )
    n_customers = int(customer.nunique())
    if n_customers < 30:
        findings.append(
            Finding(
                WARNING,
                f"Only {n_customers} customers",
                "Grouping customers needs a few dozen at least; with fewer, the groups mean little.",
            )
        )

    return FileCheck(
        rows=rows,
        rows_used=rows_used,
        customers=n_customers,
        first_date=dates.min(),
        last_date=dates.max(),
        months=len(monthly),
        total=float(amounts.sum()),
        date_format=date_format,
        monthly=monthly,
        findings=findings,
    )


def month_bars_svg(monthly: pd.DataFrame, width: int = 760, height: int = 220) -> str:
    """A small bar chart of lines per month, as inline SVG (no script, so it works under a strict CSP)."""
    if monthly.empty:
        return ""
    n = len(monthly)
    left, bottom, top = 56, 28, 10
    plot_w, plot_h = width - left - 8, height - bottom - top
    peak = max(int(monthly["lines"].max()), 1)
    step = plot_w / n
    bar = max(step - 2, 1)
    parts = [f'<svg class="bars" viewBox="0 0 {width} {height}" role="img" aria-label="Invoice lines per month">']
    for frac in (0, 0.5, 1):
        y = top + plot_h * (1 - frac)
        parts.append(f'<line x1="{left}" x2="{width - 8}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>')
        parts.append(f'<text x="{left - 6}" y="{y + 4:.1f}" text-anchor="end" class="axis">{peak * frac:,.0f}</text>')
    label_every = int(np.ceil(n / 12))
    for i, row in enumerate(monthly.itertuples(index=False)):
        h = plot_h * row.lines / peak
        x = left + i * step + 1
        parts.append(
            f'<rect x="{x:.1f}" y="{top + plot_h - h:.1f}" width="{bar:.1f}" height="{h:.1f}" class="bar">'
            f"<title>{row.month.strftime('%B %Y')}: {row.lines:,} lines</title></rect>"
        )
        if i % label_every == 0:
            parts.append(
                f'<text x="{x + bar / 2:.1f}" y="{height - 8}" text-anchor="middle" class="axis">'
                f"{row.month.strftime('%b %y')}</text>"
            )
    parts.append("</svg>")
    return "".join(parts)
