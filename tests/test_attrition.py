"""Tests for segmentation.attrition, on a handful of made-up stores."""

import pandas as pd
import pytest

from segmentation.attrition import (
    GONE_QUIET,
    ON_RHYTHM,
    OVERDUE,
    TOO_NEW,
    rhythm,
    score_quiet_rule,
    score_spend_rule,
    spend_change,
    what_happened_next,
)


def orders(store, dates, dollars=100.0):
    return pd.DataFrame({"store_no": store, "ordered_on": pd.to_datetime(dates), "dollars": dollars})


def weekly(store, start, count, dollars=100.0):
    return orders(store, pd.date_range(start, periods=count, freq="7D"), dollars)


def stores():
    return pd.concat(
        [
            weekly("WEEKLY", "2025-01-06", 12),  # last order 2025-03-24
            orders("MONTHLY", pd.date_range("2025-01-06", periods=6, freq="28D")),  # last 2025-05-26
            orders("NEW", ["2025-03-03", "2025-03-10"]),
            orders("LATER", ["2025-09-01"]),  # first order after the as-of dates
        ],
        ignore_index=True,
    )


def test_rhythm_measures_gap_and_lateness_by_hand():
    table = rhythm(stores(), "2025-04-07")
    weekly_row = table.loc["WEEKLY"]
    assert weekly_row["orders"] == 12
    assert weekly_row["typical_gap"] == 7
    assert weekly_row["days_since"] == 14  # 24 March to 7 April
    assert weekly_row["lateness"] == 2.0
    assert "LATER" not in table.index  # nothing from after the as-of date is used


def test_same_wait_means_different_things_for_different_rhythms():
    # 21 days after each store's last order.
    assert rhythm(stores(), "2025-04-14").loc["WEEKLY", "status"] == OVERDUE  # 3 usual gaps
    monthly = rhythm(stores(), "2025-06-16").loc["MONTHLY"]
    assert monthly["days_since"] == 21
    assert monthly["status"] == ON_RHYTHM  # 0.75 of a usual gap


def test_status_bands():
    data = stores()
    assert rhythm(data, "2025-04-07").loc["WEEKLY", "status"] == ON_RHYTHM  # lateness exactly 2.0
    assert rhythm(data, "2025-04-08").loc["WEEKLY", "status"] == OVERDUE
    assert rhythm(data, "2025-04-21").loc["WEEKLY", "status"] == OVERDUE  # lateness exactly 4.0
    assert rhythm(data, "2025-04-22").loc["WEEKLY", "status"] == GONE_QUIET
    assert rhythm(data, "2025-04-22").loc["NEW", "status"] == TOO_NEW


def test_typical_gap_ignores_one_long_break():
    dates = list(pd.date_range("2025-01-06", periods=5, freq="7D")) + list(
        pd.date_range("2025-04-07", periods=5, freq="7D")
    )
    table = rhythm(orders("BREAK", dates), "2025-05-12")
    assert table.loc["BREAK", "typical_gap"] == 7


def test_what_happened_next_counts_only_the_following_window():
    data = pd.concat([weekly("A", "2025-01-06", 4), orders("A", ["2025-03-01", "2025-08-01"], 50.0)])
    after = what_happened_next(data, "2025-01-27", days=60)
    assert after.loc["A", "next_orders"] == 1
    assert after.loc["A", "next_dollars"] == 50.0


def test_quiet_rule_scores_flags_against_what_followed():
    data = pd.concat(
        [
            weekly("STAYS", "2025-01-06", 30),  # orders throughout
            weekly("LEAVES", "2025-01-06", 10),  # last order 2025-03-10, never again
            weekly("PAUSES", "2025-01-06", 10),  # same, but returns in June
            orders("PAUSES", ["2025-06-02"]),
        ],
        ignore_index=True,
    )
    scored = score_quiet_rule(data, "2025-04-14", days=92)  # 35 days after 10 March: lateness 5
    assert scored.loc[GONE_QUIET, "customers"] == 2
    assert scored.loc[GONE_QUIET, "stopped"] == 1
    assert scored.loc[GONE_QUIET, "share_stopped"] == 0.5
    assert scored.loc[ON_RHYTHM, "customers"] == 1
    assert scored.loc[ON_RHYTHM, "stopped"] == 0
    assert scored.loc[OVERDUE, "customers"] == 0


def test_spend_change_allows_for_the_market():
    # Base window: 1 Jan to 1 Apr.  Recent window: 2 Apr to 1 Jul.
    data = pd.concat(
        [
            orders("FLAT", ["2025-02-01"], 5000.0),
            orders("FLAT", ["2025-05-01"], 6000.0),
            orders("DOWN", ["2025-02-01"], 5000.0),
            orders("DOWN", ["2025-05-01"], 3000.0),
            orders("TINY", ["2025-02-01"], 100.0),
            orders("TINY", ["2025-05-01"], 10.0),
        ],
        ignore_index=True,
    )
    table = spend_change(data, "2025-07-01", window_days=91, min_base=2000.0)
    assert "TINY" not in table.index
    assert table["market"].iloc[0] == pytest.approx(0.9)  # 9,000 against 10,000
    assert table.loc["FLAT", "change"] == pytest.approx(6000 / 5000 / 0.9 - 1)
    assert table.loc["DOWN", "change"] == pytest.approx(3000 / 5000 / 0.9 - 1)  # about -0.33


def test_spend_change_counts_a_customer_who_stopped_as_minus_one():
    data = pd.concat(
        [
            orders("GONE", ["2025-02-01"], 4000.0),
            orders("HERE", ["2025-02-01"], 4000.0),
            orders("HERE", ["2025-05-01"], 4000.0),
        ],
        ignore_index=True,
    )
    table = spend_change(data, "2025-07-01")
    assert table.loc["GONE", "recent"] == 0
    assert table.loc["GONE", "change"] == -1


def test_spend_rule_scores_flags_against_what_followed():
    data = pd.concat(
        [
            orders("STEADY1", ["2025-02-01", "2025-05-01", "2025-08-01"], 5000.0),
            orders("STEADY2", ["2025-02-01", "2025-05-01", "2025-08-01"], 5000.0),
            orders("FALLS", ["2025-02-01"], 5000.0),
            orders("FALLS", ["2025-05-01"], 2000.0),
            orders("FALLS", ["2025-08-01"], 1000.0),
        ],
        ignore_index=True,
    )
    scored = score_spend_rule(data, "2025-07-01")
    assert scored.loc["Buying less", "customers"] == 1
    assert scored.loc["Buying less", "share_still_low"] == 1.0
    assert scored.loc["Buying less", "share_stopped"] == 0.0
    assert scored.loc["Not flagged", "customers"] == 2
    assert scored.loc["Not flagged", "share_still_low"] == 0.0


def test_spend_rule_can_be_limited_to_chosen_customers():
    data = pd.concat(
        [
            orders("STEADY1", ["2025-02-01", "2025-05-01", "2025-08-01"], 5000.0),
            orders("STEADY2", ["2025-02-01", "2025-05-01", "2025-08-01"], 5000.0),
            orders("STEADY3", ["2025-02-01", "2025-05-01", "2025-08-01"], 5000.0),
            orders("FALLS", ["2025-02-01"], 5000.0),
            orders("FALLS", ["2025-05-01"], 2000.0),
            orders("GONE", ["2025-02-01"], 5000.0),
        ],
        ignore_index=True,
    )
    everyone = score_spend_rule(data, "2025-07-01")
    chosen = score_spend_rule(data, "2025-07-01", customers=["STEADY1", "FALLS"])
    assert everyone.loc["Buying less", "customers"] == 2
    assert chosen.loc["Buying less", "customers"] == 1
