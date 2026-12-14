"""Spot customers who are slipping away, and test the warning signs.

Two signs are measured, both against a customer's own past:

  Gone quiet    how long since the last order, counted in units of that
                customer's usual gap between orders ("lateness").  A store
                that orders weekly is late after two weeks; one that orders
                monthly is not.
  Buying less   spend in the latest 13 weeks against the 13 weeks before,
                after allowing for how much the whole market moved.

Everything is worked out "as of" a chosen date using only orders up to
that date.  That makes an honest test possible: stand at a past date,
raise the flags, then look at what those customers did next.

All functions take the store-day table: one row per customer per day
with an order, with columns store_no, ordered_on and dollars.
"""

import numpy as np
import pandas as pd

ON_RHYTHM = "On rhythm"
OVERDUE = "Overdue"
GONE_QUIET = "Gone quiet"
TOO_NEW = "Too new to judge"
STATUS_ORDER = [ON_RHYTHM, OVERDUE, GONE_QUIET, TOO_NEW]


def rhythm(store_day, as_of, min_orders=6, overdue_at=2.0, quiet_at=4.0):
    """Each customer's ordering rhythm and how late they are, as of a date.

    Returns one row per customer who ordered on or before ``as_of``:

      orders        days with an order so far
      last_order    date of the latest one
      typical_gap   the customer's usual number of days between orders
                    (the median, so one long break does not distort it)
      days_since    days from the last order to ``as_of``
      lateness      days_since divided by typical_gap
      status        On rhythm, Overdue (lateness above ``overdue_at``),
                    Gone quiet (above ``quiet_at``), or Too new to judge
                    (fewer than ``min_orders`` orders)
    """
    as_of = pd.Timestamp(as_of)
    history = store_day[store_day["ordered_on"] <= as_of].sort_values(["store_no", "ordered_on"])
    gaps = history.groupby("store_no")["ordered_on"].diff().dt.days

    table = history.groupby("store_no").agg(orders=("ordered_on", "size"), last_order=("ordered_on", "max"))
    table["typical_gap"] = gaps.groupby(history["store_no"]).median()
    table["days_since"] = (as_of - table["last_order"]).dt.days
    table["lateness"] = table["days_since"] / table["typical_gap"]

    status = pd.Series(ON_RHYTHM, index=table.index)
    status[table["lateness"] > overdue_at] = OVERDUE
    status[table["lateness"] > quiet_at] = GONE_QUIET
    status[table["orders"] < min_orders] = TOO_NEW
    table["status"] = status
    return table


def spend_change(store_day, as_of, window_days=91, min_base=2000.0):
    """Each customer's change in spend over the latest window, market-adjusted.

    Compares the ``window_days`` up to ``as_of`` (recent) with the
    ``window_days`` before that (base).  Only customers who spent at least
    ``min_base`` in the base window are included, so that a tiny account
    doubling or halving does not crowd the list.

      base, recent   dollars in each window
      market         how much all included customers changed together
                     (1.10 means the market grew 10%)
      change         the customer's change beyond the market's:
                     -0.30 means 30% below where the market's movement
                     alone would have put them
    """
    as_of = pd.Timestamp(as_of)
    window = pd.Timedelta(days=window_days)
    base = _dollars_between(store_day, as_of - 2 * window, as_of - window)
    recent = _dollars_between(store_day, as_of - window, as_of)

    table = pd.DataFrame({"base": base}).join(recent.rename("recent")).fillna({"recent": 0.0})
    table = table[table["base"] >= min_base]
    market = table["recent"].sum() / table["base"].sum()
    table["market"] = market
    table["change"] = table["recent"] / table["base"] / market - 1
    return table


def what_happened_next(store_day, as_of, days=92):
    """Orders and dollars for each customer in the ``days`` after ``as_of``.

    Customers with no order in that time do not appear; treat a missing
    customer as zero orders.
    """
    as_of = pd.Timestamp(as_of)
    later = store_day[
        (store_day["ordered_on"] > as_of) & (store_day["ordered_on"] <= as_of + pd.Timedelta(days=days))
    ]
    return later.groupby("store_no").agg(next_orders=("ordered_on", "size"), next_dollars=("dollars", "sum"))


def score_quiet_rule(store_day, as_of, days=92, **rhythm_options):
    """Raise the quiet flags as of a past date and score them against what followed.

    Returns one row per status with: customers, how many placed no order
    at all in the next ``days``, and that share.
    """
    table = rhythm(store_day, as_of, **rhythm_options)
    after = what_happened_next(store_day, as_of, days)
    table["stopped"] = ~table.index.isin(after.index)
    scored = table.groupby("status")["stopped"].agg(customers="size", stopped="sum")
    scored = scored.reindex(STATUS_ORDER).fillna(0).astype(int)
    scored["share_stopped"] = scored["stopped"] / scored["customers"].where(scored["customers"] > 0)
    return scored


def score_spend_rule(
    store_day, as_of, drop_at=-0.30, window_days=91, min_base=2000.0, still_low=-0.15, customers=None
):
    """Raise the buying-less flag as of a past date and score it against what followed.

    A customer is flagged when ``change`` is at or below ``drop_at``.  The
    following window is then compared with the base window, again allowing
    for the market.  Returns one row for flagged customers and one for the
    rest: customers, share still more than ``still_low`` below their base,
    share that placed no order at all, and the median change against base.

    Pass ``customers`` (a list of customer numbers) to score only those,
    for example the ones still ordering on rhythm, so that this sign is
    tested on customers the quiet sign has not already caught.
    """
    as_of = pd.Timestamp(as_of)
    table = spend_change(store_day, as_of, window_days, min_base)
    if customers is not None:
        table = table[table.index.isin(customers)]
    following = _dollars_between(store_day, as_of, as_of + pd.Timedelta(days=window_days))
    table = table.join(following.rename("following")).fillna({"following": 0.0})
    market_next = table["following"].sum() / table["base"].sum()
    table["next_change"] = table["following"] / table["base"] / market_next - 1
    table["flag"] = np.where(table["change"] <= drop_at, "Buying less", "Not flagged")

    scored = table.groupby("flag").agg(
        customers=("base", "size"),
        share_still_low=("next_change", lambda s: (s < still_low).mean()),
        share_stopped=("following", lambda s: (s == 0).mean()),
        median_next_change=("next_change", "median"),
    )
    return scored.reindex(["Buying less", "Not flagged"])


def _dollars_between(store_day, after, up_to):
    rows = store_day[(store_day["ordered_on"] > after) & (store_day["ordered_on"] <= up_to)]
    return rows.groupby("store_no")["dollars"].sum()
