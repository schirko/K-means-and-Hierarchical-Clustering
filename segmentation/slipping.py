"""Question 2 for the web tool: which customers are slipping away?

This joins a visitor's file to the rules built and tested in notebook 03
(``segmentation.attrition``). Nothing new is invented here: the statuses, the
cut-offs and the buying-less sign are the tested ones. This module only

  1. boils the visitor's table down to one row per customer per day,
  2. picks the date to judge from (the last date in the file, not today, so
     an old export is not read as everyone having gone quiet),
  3. runs the two signs, and
  4. says plainly when the answer is weaker than usual (too little history,
     a holiday-season date, too few customers).

Nothing here keeps or logs the data.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .attrition import GONE_QUIET, ON_RHYTHM, OVERDUE, STATUS_ORDER, TOO_NEW, rhythm, spend_change
from .columns import parse_amounts, parse_dates

# The tested cut-offs (notebook 03; Tool-Design.md, "Question 2 as built and tested").
OVERDUE_AT = 2.0  # lateness above this: overdue
QUIET_AT = 4.0  # above this: gone quiet
MIN_ORDERS = 6  # fewer order days: too new to judge
DROP_AT = -0.30  # buying less: 30% or more below the market's movement
WINDOW_DAYS = 91  # the two quarters compared by the buying-less sign
MIN_BASE_OF_MEDIAN = 0.10  # buying less ignores customers whose base quarter is under 10% of the median customer's
# (Iowa's tested 2,000 dollars was 11% of its median store, about 18,200 dollars)

BUYING_LESS = "Buying less"


@dataclass
class Caveat:
    title: str
    detail: str


@dataclass
class Slipping:
    as_of: pd.Timestamp
    first_date: pd.Timestamp
    customers: pd.DataFrame  # one row per customer, largest spend first
    summary: pd.DataFrame  # one row per status: customers, spend, share of spend
    market: float | None  # the market's change between the two quarters (1.05 = up 5%)
    buying_less_checked: bool  # False when there is under two quarters of history
    min_base: float  # the smallest base-quarter spend the buying-less sign looks at
    caveats: list[Caveat] = field(default_factory=list)

    def list_of(self, status: str) -> pd.DataFrame:
        if status == BUYING_LESS:
            return self.customers[self.customers["buying_less"]]
        return self.customers[self.customers["status"] == status]


def customer_days(table: pd.DataFrame, mapping: dict[str, str | None]) -> pd.DataFrame:
    """One row per customer per day: store_no (the customer), ordered_on, dollars (net of credits).

    Lines without a readable customer, date or amount are left out, as the file check says.
    """
    customer = table[mapping["customer"]].astype(str).str.strip()
    dates, _ = parse_dates(table[mapping["date"]])
    amounts = parse_amounts(table[mapping["amount"]])
    usable = (customer != "") & dates.notna() & amounts.notna()
    lines = pd.DataFrame(
        {"store_no": customer[usable], "ordered_on": dates[usable].dt.normalize(), "dollars": amounts[usable]}
    )
    return lines.groupby(["store_no", "ordered_on"], as_index=False)["dollars"].sum()


def find_slipping(days: pd.DataFrame) -> Slipping:
    """Run both signs on a customer-day table, judged as of the last date in it."""
    if days.empty:
        raise ValueError("no usable lines")
    as_of = days["ordered_on"].max()
    first = days["ordered_on"].min()
    # A day that is only a return (net amount zero or below) is not an order; it still counts in spend.
    order_days = days[days["dollars"] > 0]

    table = rhythm(order_days, as_of, min_orders=MIN_ORDERS, overdue_at=OVERDUE_AT, quiet_at=QUIET_AT)
    year = days[days["ordered_on"] > as_of - pd.Timedelta(days=365)]
    table["spend_12m"] = year.groupby("store_no")["dollars"].sum()
    table["spend_12m"] = table["spend_12m"].fillna(0.0)
    customers_with_only_returns = sorted(set(days["store_no"]) - set(table.index))

    history_days = (as_of - first).days
    buying_less_checked = history_days >= 2 * WINDOW_DAYS
    market = None
    min_base = 0.0
    table["base"] = float("nan")
    table["recent"] = float("nan")
    table["change"] = float("nan")
    if buying_less_checked:
        base = (
            days[
                (days["ordered_on"] > as_of - pd.Timedelta(days=2 * WINDOW_DAYS))
                & (days["ordered_on"] <= as_of - pd.Timedelta(days=WINDOW_DAYS))
            ]
            .groupby("store_no")["dollars"]
            .sum()
        )
        # Iowa used a fixed 2,000 dollars. A visitor's amounts may be in any currency or size, so the floor is set
        # from their own customers instead: a tenth of the median customer's base quarter.
        min_base = max(float(base[base > 0].median()) * MIN_BASE_OF_MEDIAN, 0.0) if (base > 0).any() else 0.0
        change = spend_change(days, as_of, window_days=WINDOW_DAYS, min_base=max(min_base, 0.01))
        if len(change):
            market = float(change["market"].iloc[0])
            table[["base", "recent", "change"]] = change[["base", "recent", "change"]]
    # The sign is only raised on customers still ordering on rhythm, as tested.
    table["buying_less"] = (table["status"] == ON_RHYTHM) & (table["change"] <= DROP_AT)
    table = table.sort_values(["spend_12m", "last_order"], ascending=[False, False])

    total = table["spend_12m"].clip(lower=0).sum()
    rows = []
    for status in STATUS_ORDER:
        part = table[table["status"] == status]
        rows.append((status, len(part), part["spend_12m"].sum()))
    part = table[table["buying_less"]]
    rows.append((BUYING_LESS, len(part), part["spend_12m"].sum()))
    summary = pd.DataFrame(rows, columns=["status", "customers", "spend_12m"]).set_index("status")
    summary["share"] = summary["spend_12m"].clip(lower=0) / total if total > 0 else 0.0

    result = Slipping(as_of, first, table, summary, market, buying_less_checked, min_base)
    result.caveats = _caveats(result, history_days, len(customers_with_only_returns))
    return result


def _caveats(result: Slipping, history_days: int, only_returns: int) -> list[Caveat]:
    caveats = []
    as_of = result.as_of
    if (as_of.month == 12 and as_of.day >= 15) or (as_of.month == 1 and as_of.day <= 10):
        caveats.append(
            Caveat(
                "Judged in the holiday weeks",
                f"Your file ends on {as_of:%d %B %Y}. Many customers skip an order around the holidays or share a "
                'delivery day, so some "overdue" customers may simply be on a break. In the Iowa test, five of the ten '
                "largest overdue stores at year end had all last ordered on the same day. Check the dates before calling.",
            )
        )
    if not result.buying_less_checked:
        caveats.append(
            Caveat(
                'Too little history for "buying less"',
                f"The file covers {history_days} days. The buying-less sign compares the latest 13 weeks with the 13 "
                "before, so it needs at least 182 days; it has been left out.",
            )
        )
    elif history_days < 730:
        caveats.append(
            Caveat(
                "Seasons can look like slipping",
                "The buying-less sign compares the latest 13 weeks with the 13 before. With under two years of history "
                "it cannot tell a seasonal dip from a real one: in the Iowa test, half the largest stores flagged at "
                "year end were in one lake resort county. Ask whether the season explains it before acting.",
            )
        )
    counted = int(result.summary.loc[STATUS_ORDER, "customers"].sum())
    judged = counted - int(result.summary.loc[TOO_NEW, "customers"])
    if judged < 30:
        caveats.append(
            Caveat(
                "Few customers to judge",
                f"Only {judged} customers have enough orders to be judged. The statuses still apply one by one, "
                "but the shares on this page move a lot with a few customers.",
            )
        )
    if only_returns:
        caveats.append(
            Caveat(
                f"{only_returns:,} customer{'s' if only_returns != 1 else ''} with returns but no orders",
                "Every line for them nets to zero or below, so there is no ordering rhythm to judge. They are left out.",
            )
        )
    return caveats


STATUS_TEXT = {
    ON_RHYTHM: "Ordering as normal: no more than two of their usual gaps since the last order.",
    OVERDUE: "Worth a call: more than two of their usual gaps, up to four, since the last order.",
    GONE_QUIET: "Probably lost: more than four of their usual gaps since the last order.",
    TOO_NEW: "Not enough history: fewer than six order days in the file.",
    BUYING_LESS: "Worth a look: still ordering on rhythm, but spending 30% or more less in the latest 13 weeks "
    "than in the 13 before, after allowing for how all customers moved (the spend change).",
}
