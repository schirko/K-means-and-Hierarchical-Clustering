"""Tests for checking a sales file (segmentation/filecheck.py)."""

import pandas as pd

from segmentation.filecheck import NOTE, OK, WARNING, check_file, month_bars_svg

MAP = {"customer": "c", "date": "d", "amount": "a", "product": None, "account_type": None, "zip": None}
TODAY = pd.Timestamp("2026-06-01")


def year_file(customers=40, start="2025-01-01", end="2025-12-31", every=7):
    rows = []
    for day in pd.date_range(start, end, freq=f"{every}D"):
        for c in range(customers):
            rows.append({"c": f"cust{c}", "d": f"{day:%Y-%m-%d}", "a": f"{10 + c}.00", "n": f"{day:%j}-{c}"})
    return pd.DataFrame(rows)


def titles(result, level=None):
    return [f.title for f in result.findings if level is None or f.level == level]


def test_a_clean_file_has_no_warnings():
    t = year_file()
    r = check_file(t, MAP, TODAY)
    assert r.warnings == 0, titles(r)
    assert r.rows == r.rows_used == len(t)
    assert r.customers == 40 and r.months == 12
    assert r.first_date == pd.Timestamp("2025-01-01")
    assert r.total == float(pd.to_numeric(t["a"]).sum())
    assert any("No line is an exact repeat" in x for x in titles(r, OK))


def test_lines_repeated_from_october_are_found_and_placed():
    t = year_file()
    late = t[t["d"] >= "2025-10-16"]
    r = check_file(pd.concat([t, late]), MAP, TODAY)
    repeat = [f for f in r.findings if "exact repeats" in f.title][0]
    assert repeat.level == WARNING
    assert f"{len(late):,} lines" in repeat.title
    assert "Most are in" in repeat.detail
    assert any("far more or far fewer lines" in x for x in titles(r, WARNING))


def test_unreadable_values_are_counted_and_left_out():
    t = year_file()
    t.loc[:9, "a"] = "n/a"
    t.loc[10:12, "d"] = "someday"
    t.loc[13, "c"] = " "
    r = check_file(t, MAP, TODAY)
    assert r.rows_used == len(t) - 14
    assert any("10 lines have an amount" in x for x in titles(r))
    assert any("3 lines have a date" in x for x in titles(r))
    assert any("1 lines have no customer" in x for x in titles(r))


def test_credits_are_noted_not_warned():
    t = year_file()
    t.loc[:4, "a"] = "-5.00"
    r = check_file(t, MAP, TODAY)
    assert any("5 lines have a negative amount" in x for x in titles(r, NOTE))


def test_future_dates_are_warned():
    t = year_file()
    t.loc[0, "d"] = "2030-01-01"
    assert any("dated after today" in x for x in titles(check_file(t, MAP, TODAY), WARNING))


def test_a_missing_month_is_warned():
    t = year_file()
    t = t[~t["d"].str.startswith("2025-06")]
    assert any("no lines at all: June 2025" in x for x in titles(check_file(t, MAP, TODAY), WARNING))


def test_short_history_and_few_customers_are_warned():
    r = check_file(year_file(customers=10, end="2025-04-30"), MAP, TODAY)
    found = titles(r, WARNING)
    assert any("under a year" in x for x in found)
    assert any("Only 10 customers" in x for x in found)


def test_partial_months_are_noted():
    r = check_file(year_file(start="2025-01-20", end="2025-12-10"), MAP, TODAY)
    assert any("partly covered" in x for x in titles(r, NOTE))


def test_nothing_readable_is_one_clear_warning():
    t = pd.DataFrame({"c": ["a", "b"], "d": ["x", "y"], "a": ["1", "2"]})
    r = check_file(t, MAP, TODAY)
    assert r.rows_used == 0 and any("No line has a readable" in x for x in titles(r, WARNING))


def test_month_chart_has_one_bar_per_month_and_no_script():
    r = check_file(year_file(), MAP, TODAY)
    svg = month_bars_svg(r.monthly)
    assert svg.count("<rect") == 12
    assert "<script" not in svg and "January 2025" in svg
