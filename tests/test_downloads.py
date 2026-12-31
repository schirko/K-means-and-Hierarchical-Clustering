"""Tests for the downloads (item 92): each answer's full list as a CSV built in memory."""

import csv
import io
import re

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import settings as S
from app.downloads import FORMULA_STARTS, safe_cell, to_csv_bytes
from app.main import create_app


def form_from(page: str) -> dict:
    values = {"token": re.search(r'name="token" value="([^"]+)"', page).group(1)}
    for box in re.finditer(r'<select id="(\w+)"[^>]*>(.*?)</select>', page, re.S):
        option = re.search(r'<option value="([^"]*)" selected', box.group(2))
        values[box.group(1)] = option.group(1) if option else ""
    return values


def rows_of(response) -> list[dict]:
    text = response.content.decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))


@pytest.fixture
def client():
    return TestClient(create_app(S.Settings()))


@pytest.fixture
def sample(client):
    return form_from(client.post("/demo", data={"sample": "iowa"}).text)


# ---------- the CSV itself ----------


@pytest.mark.parametrize("start", FORMULA_STARTS)
def test_text_that_could_be_a_formula_is_made_plain(start):
    assert safe_cell(f"{start}HYPERLINK(1)") == f"'{start}HYPERLINK(1)"


def test_ordinary_text_and_numbers_are_unchanged():
    assert safe_cell("HY-VEE #3") == "HY-VEE #3"  # a dash inside a name is fine
    assert safe_cell(-45.2) == -45.2  # a negative number stays a number
    assert safe_cell(0) == 0


def test_the_file_opens_in_excel():
    data = to_csv_bytes(pd.DataFrame({"Customer": ["Café, Ltd", 'Say "hi"', "=1+1"], "Spend": [1.5, -2.0, None]}))
    assert data.startswith(b"\xef\xbb\xbf")  # UTF-8 byte-order mark, so Excel shows the accent
    assert b"\r\n" in data
    rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"))))
    assert rows == [["Customer", "Spend"], ["Café, Ltd", "1.5"], ['Say "hi"', "-2.0"], ["'=1+1", ""]]


# ---------- the downloads on the sample ----------


def test_the_slipping_away_download_has_every_customer_and_the_pages_figures(client, sample):
    response = client.post("/slipping.csv", data=sample)
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"
    assert response.headers["content-disposition"] == 'attachment; filename="slipping-away-sample-2025-12-31.csv"'
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["x-robots-tag"].startswith("noindex")
    assert response.headers["x-content-type-options"] == "nosniff"
    rows = rows_of(response)
    assert len(rows) == 300
    statuses = pd.Series([r["Status"] for r in rows]).value_counts().to_dict()
    # The page's figures for the sample (test_slipping.py, worked out separately from the raw CSV).
    assert statuses == {"On rhythm": 260, "Too new to judge": 22, "Gone quiet": 16, "Overdue": 2}
    assert sum(r["Buying less"] == "Yes" for r in rows) == 24
    overdue = sum(float(r["Spend, last 12 months"]) for r in rows if r["Status"] == "Overdue")
    assert round(overdue) == 194_523
    spends = [float(r["Spend, last 12 months"]) for r in rows]
    assert spends == sorted(spends, reverse=True)  # largest first, as on the page


def test_the_buy_alike_download_has_every_grouped_customer(client, sample):
    response = client.post("/alike.csv", data=sample)
    assert response.status_code == 200
    assert response.headers["content-disposition"] == 'attachment; filename="who-buys-alike-sample.csv"'
    assert response.headers["cache-control"] == "no-store"
    rows = rows_of(response)
    assert len(rows) == 278
    groups = pd.Series([r["Group"] for r in rows]).value_counts().to_dict()
    assert groups == {
        "Leans to Whiskey liqueur": 133,
        "Leans to American whiskey": 103,
        "Leans to Tequila and Brandy": 42,
    }
    assert [r["Group"] for r in rows][:133] == ["Leans to Whiskey liqueur"] * 133  # largest group first
    share_columns = [c for c in rows[0] if c.endswith("(% of spend)")]
    assert len(share_columns) == 12
    for r in rows:
        assert sum(float(r[c]) for c in share_columns) == pytest.approx(100, abs=0.7)  # rounded to 0.1 each
        assert r["How firmly"] in {"Firmly", "Leans this way", "Could go either way"}


def test_the_border_count_matches_the_page(client, sample):
    rows = rows_of(client.post("/alike.csv", data=sample))
    page = client.post("/alike", data=sample).text
    border = sum(r["How firmly"] == "Could go either way" for r in rows)
    assert re.search(rf"<b>{border} customers \(\d+%\) could go either way:</b>", page)


def test_the_pages_offer_the_download_with_the_same_columns(client, sample):
    for path, action in (("/slipping", "/slipping.csv"), ("/alike", "/alike.csv")):
        page = client.post(path, data=sample).text
        form = re.search(
            rf'<form class="answer download" action="{re.escape(action)}" method="post">(.*?)</form>', page, re.S
        )
        carried = dict(re.findall(r'name="(\w+)" value="([^"]*)"', form.group(1)))
        assert carried == {k: v for k, v in sample.items() if v}


# ---------- a hostile file ----------


def hostile_file() -> bytes:
    names = ['=HYPERLINK("http://example.com","x")', "+cmd", "-2+3", "@SUM(A1)", "Plain Store"]
    rows = ["Customer,Date,Amount"]
    for name in names:
        for week in range(10):
            day = (pd.Timestamp("2025-01-03") + pd.Timedelta(days=7 * week)).strftime("%Y-%m-%d")
            quoted = '"' + name.replace('"', '""') + '"'
            rows.append(f"{quoted},{day},100.00")
    return ("\n".join(rows) + "\n").encode()


def test_a_customer_named_like_a_formula_downloads_as_plain_text(client):
    page = client.post("/upload", files={"file": ("sales.csv", hostile_file(), "text/csv")}).text
    response = client.post("/slipping.csv", data=form_from(page))
    assert response.status_code == 200
    names = {r["Customer"] for r in rows_of(response)}
    assert names == {'\'=HYPERLINK("http://example.com","x")', "'+cmd", "'-2+3", "'@SUM(A1)", "Plain Store"}
    assert response.headers["content-disposition"].startswith('attachment; filename="slipping-away-your-file-')


# ---------- what the downloads refuse ----------


def test_the_downloads_refuse_what_the_pages_refuse(client, sample):
    for path in ("/slipping.csv", "/alike.csv"):
        assert client.post(path, data={**sample, "token": "gone"}).status_code == 410
        assert client.get(path).status_code == 405
        assert client.post(path, files={"file": ("x.csv", b"x" * 100_000, "text/csv")}).status_code == 400
    assert client.post("/alike.csv", data={**sample, "product": ""}).status_code == 422
