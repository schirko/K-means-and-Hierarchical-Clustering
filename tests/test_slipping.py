"""Tests for question 2 in the tool: who is slipping away (segmentation/slipping.py and POST /slipping).

The rules themselves are tested on hand-worked stores in test_attrition.py. These tests check the joining:
the visitor's table becomes customer-days correctly, the date judged from is the last in the file, the
warnings appear when they should, and the page shows the same figures as an independent calculation.
"""

import re
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import settings as S
from app.main import create_app
from segmentation.attrition import GONE_QUIET, ON_RHYTHM, OVERDUE, TOO_NEW, rhythm, spend_change
from segmentation.slipping import BUYING_LESS, customer_days, find_slipping

ROOT = Path(__file__).resolve().parents[1]
MAPPING = {"customer": "Customer", "date": "Date", "amount": "Amount", "product": None, "account_type": None,
           "zip": None}


def weekly(name, start, weeks, amount=100.0, every=7):
    """Rows for a customer ordering every ``every`` days."""
    return [(name, (pd.Timestamp(start) + pd.Timedelta(days=every * i)).strftime("%Y-%m-%d"), f"{amount:.2f}")
            for i in range(weeks)]


def table(rows):
    return pd.DataFrame(rows, columns=["Customer", "Date", "Amount"]).astype(str)


def regular_book(end="2025-09-30", weeks=60):
    """40 steady weekly customers ending on ``end``: enough to judge, and no holiday date."""
    start = pd.Timestamp(end) - pd.Timedelta(days=7 * (weeks - 1))
    rows = []
    for i in range(40):
        rows += weekly(f"Steady {i:02d}", start, weeks, amount=100 + i)
    return rows


# ---------- turning a file into customer-days ----------

def test_lines_on_one_day_become_one_customer_day():
    days = customer_days(table([("A", "2025-01-02", "10"), ("A", "2025-01-02", "5.50"), ("A", "2025-01-09", "(3.00)"),
                                ("", "2025-01-02", "7"), ("B", "not a date", "7"), ("B", "2025-01-03", "x")]), MAPPING)
    assert days.to_dict("records") == [
        {"store_no": "A", "ordered_on": pd.Timestamp("2025-01-02"), "dollars": 15.5},
        {"store_no": "A", "ordered_on": pd.Timestamp("2025-01-09"), "dollars": -3.0},
    ]


def test_judged_as_of_the_last_date_in_the_file_not_today():
    result = find_slipping(customer_days(table(regular_book(end="2021-03-31")), MAPPING))
    assert result.as_of == pd.Timestamp("2021-03-31")            # years ago, yet nobody is "gone quiet"
    assert result.summary.loc[ON_RHYTHM, "customers"] == 40
    assert result.summary.loc[GONE_QUIET, "customers"] == 0


def test_statuses_follow_each_customers_own_rhythm():
    rows = regular_book()
    rows += weekly("Weekly, 3 weeks late", "2025-05-01", 18)          # last order 2025-08-28: 33 days, lateness 4.7
    rows += weekly("Monthly, on time", "2024-10-01", 12, every=30)   # last 2025-08-28 too, but its gap is 30 days
    rows += weekly("Weekly, 2.5 gaps late", "2025-05-01", 21)         # last 2025-09-18: 12 days, lateness 1.7
    rows += weekly("Weekly, overdue", "2025-05-01", 20)               # last 2025-09-11: 19 days, lateness 2.7
    rows += weekly("New", "2025-09-01", 3)
    result = find_slipping(customer_days(table(rows), MAPPING))
    status = result.customers["status"]
    assert status["Weekly, 3 weeks late"] == GONE_QUIET
    assert status["Monthly, on time"] == ON_RHYTHM
    assert status["Weekly, 2.5 gaps late"] == ON_RHYTHM
    assert status["Weekly, overdue"] == OVERDUE
    assert status["New"] == TOO_NEW


def test_a_returns_only_day_is_not_an_order():
    rows = regular_book()
    rows += weekly("Returner", "2025-05-01", 20)                      # last order 2025-09-11: overdue
    rows += [("Returner", "2025-09-29", "(50.00)")]                   # a return, not an order
    result = find_slipping(customer_days(table(rows), MAPPING))
    assert result.customers.loc["Returner", "status"] == OVERDUE
    assert result.customers.loc["Returner", "last_order"] == pd.Timestamp("2025-09-11")
    assert result.customers.loc["Returner", "spend_12m"] == 20 * 100.0 - 50.0   # but the credit counts in spend


def test_buying_less_only_on_rhythm_and_against_the_market():
    rows = []
    start = pd.Timestamp("2025-09-30") - pd.Timedelta(days=7 * 59)
    for i in range(40):                                               # the whole market doubles in the last quarter
        rows += [(f"Grower {i:02d}", (start + pd.Timedelta(days=7 * w)).strftime("%Y-%m-%d"),
                  "200" if w >= 47 else "100") for w in range(60)]
    rows += [("Flat", (start + pd.Timedelta(days=7 * w)).strftime("%Y-%m-%d"), "100") for w in range(60)]
    result = find_slipping(customer_days(table(rows), MAPPING))
    assert result.market == pytest.approx(2.0, rel=0.05)
    assert bool(result.customers.loc["Flat", "buying_less"])          # flat while everyone doubled: losing ground
    assert result.customers.loc["Flat", "change"] == pytest.approx(-0.5, abs=0.03)
    assert not result.customers.loc[result.customers.index != "Flat", "buying_less"].any()
    assert not result.list_of(BUYING_LESS).query("status != @ON_RHYTHM").shape[0]


def test_the_small_account_floor_scales_with_the_amounts():
    small = customer_days(table(regular_book()), MAPPING)
    large = small.assign(dollars=small["dollars"] * 1000)
    a, b = find_slipping(small), find_slipping(large)
    assert b.min_base == pytest.approx(a.min_base * 1000)
    assert (a.customers["status"] == b.customers["status"]).all()


def test_warnings_appear_when_they_should():
    holiday = find_slipping(customer_days(table(regular_book(end="2025-12-31")), MAPPING))
    assert "Judged in the holiday weeks" in [c.title for c in holiday.caveats]
    assert "Seasons can look like slipping" in [c.title for c in holiday.caveats]

    plain = find_slipping(customer_days(table(regular_book(end="2025-09-30", weeks=110)), MAPPING))
    assert plain.caveats == []                                        # over two years, not a holiday, 40 customers

    short = find_slipping(customer_days(table(regular_book(end="2025-09-30", weeks=20)), MAPPING))
    assert not short.buying_less_checked
    assert "Too little history for \"buying less\"" in [c.title for c in short.caveats]

    few = find_slipping(customer_days(table(weekly("Only", "2024-01-05", 90)), MAPPING))
    assert "Few customers to judge" in [c.title for c in few.caveats]

    returns = find_slipping(customer_days(table(regular_book() + [("Credit only", "2025-09-01", "(5.00)")]), MAPPING))
    assert "1 customer with returns but no orders" in [c.title for c in returns.caveats]


def test_iowa_matches_notebook_03_apart_from_return_days():
    """On the full Iowa table the page's logic gives notebook 03's figures at 31 December 2025, except that a
    day with only returns is no longer an order (which moves one store; Development Guide Step 35)."""
    days = pd.read_csv(ROOT / "data" / "processed" / "iowa-store-day.csv.gz", parse_dates=["ordered_on"],
                       usecols=["store_no", "ordered_on", "dollars"])
    result = find_slipping(days)
    assert result.as_of == pd.Timestamp("2025-12-31")
    assert result.summary.loc[OVERDUE, "customers"] == 26                       # notebook: 26
    assert result.summary.loc[[ON_RHYTHM, GONE_QUIET, TOO_NEW], "customers"].tolist() == [1954, 107, 156]
    assert result.summary.loc[BUYING_LESS, "customers"] == 182
    notebook = rhythm(days, "2025-12-31")["status"].value_counts()            # notebook: 1,955 / 108 / 154
    assert notebook[ON_RHYTHM] == 1955 and notebook[GONE_QUIET] == 108 and notebook[TOO_NEW] == 154
    flagged = rhythm(days, "2025-12-31").join(spend_change(days, "2025-12-31", min_base=result.min_base)["change"])
    assert ((flagged["status"] == ON_RHYTHM) & (flagged["change"] <= -0.30)).sum() == 183  # notebook: 183


# ---------- the page ----------

def form_for(page: str) -> dict:
    values = {"token": re.search(r'name="token" value="([^"]+)"', page).group(1)}
    for box in re.finditer(r'<select id="(\w+)"[^>]*>(.*?)</select>', page, re.S):
        option = re.search(r'<option value="([^"]*)" selected', box.group(2))
        values[box.group(1)] = option.group(1) if option else ""
    return values


@pytest.fixture
def client():
    return TestClient(create_app(S.Settings()))


@pytest.fixture
def sample_form(client):
    return form_for(client.post("/demo", data={"sample": "iowa"}).text)


def test_the_check_page_offers_the_answer_and_carries_the_columns(client, sample_form):
    page = client.post("/check", data=sample_form).text
    form = re.search(r'<form class="answer" action="/slipping" method="post">(.*?)</form>', page, re.S).group(1)
    carried = dict(re.findall(r'name="(\w+)" value="([^"]*)"', form))
    assert carried == {k: v for k, v in sample_form.items() if v}


def test_the_sample_page_shows_the_independently_checked_figures(client, sample_form):
    page = client.post("/slipping", data=sample_form)
    assert page.status_code == 200
    assert page.headers["cache-control"] == "no-store"
    assert page.headers["x-robots-tag"].startswith("noindex")
    html = page.text
    # Worked out separately from the raw CSV with pandas and the notebook's functions (Step 35).
    assert "31 December 2025" in html
    body = re.search(r'<table class="facts statuses">.*?<tbody>(.*?)</tbody>', html, re.S).group(1)
    statuses = dict(re.findall(r'<th>([A-Za-z ]+?)(?: <span[^>]*>[^<]*</span>)?</th>\s*<td class="num">([\d,]+)</td>', body))
    assert statuses == {"On rhythm": "260", "Overdue": "2", "Gone quiet": "16", "Too new to judge": "22",
                        "Buying less": "24"}
    assert "194,523" in html                                           # the overdue customers' spend
    assert "Overdue (2)" in html and "Buying less (24)" in html and "Gone quiet (16)" in html
    assert "FAREWAY STORES #166/ ANAMOSA #5333" in html                # the largest overdue customer
    assert "Judged in the holiday weeks" in html and "Seasons can look like slipping" in html
    assert "1,862" in html                                             # the small-account floor, stated
    assert S.SAMPLE_LICENCE in html and "Close the sample" in html


def test_lists_are_largest_first_and_capped(client, sample_form):
    html = client.post("/slipping", data=sample_form).text
    section = html.split("Buying less (24)")[1].split("<h2>")[0]
    spends = [float(x.replace(",", "")) for x in re.findall(r'<td class="num">([\d,]+)</td></tr>', section)]
    assert spends == sorted(spends, reverse=True) and len(spends) == 24 > 0
    small = TestClient(create_app(S.Settings()))
    import app.main as main
    original = main.LIST_LIMIT
    main.LIST_LIMIT = 5
    try:
        capped = small.post("/slipping", data=form_for(small.post("/demo", data={"sample": "iowa"}).text)).text
    finally:
        main.LIST_LIMIT = original
    assert "The 5 largest are shown, of 24." in capped


def test_an_expired_token_or_a_bad_choice_is_handled(client, sample_form):
    gone = client.post("/slipping", data={**sample_form, "token": "not-a-token"})
    assert gone.status_code == 410
    wrong = client.post("/slipping", data={**sample_form, "date": "Sold To"})
    assert wrong.status_code == 422 and "<select" in wrong.text       # back to matching, with the problem shown
    assert client.get("/slipping").status_code == 405
    assert client.post("/slipping", files={"file": ("x.csv", b"x" * 100_000, "text/csv")}).status_code == 400
