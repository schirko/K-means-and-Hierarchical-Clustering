"""Tests for the built-in demonstration (item 76): the sample file, held like an upload but shared."""

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import settings as S
from app.main import create_app
from app.store import MemoryStore

ROBOTS = "noindex, nofollow, noarchive, nosnippet, noimageindex"


def chosen_columns(page: str) -> dict[str, str]:
    """The column each select box on the match page has selected ('' for none)."""
    chosen = {}
    for box in re.finditer(r'<select id="(\w+)"[^>]*>(.*?)</select>', page, re.S):
        option = re.search(r'<option value="([^"]*)" selected', box.group(2))
        chosen[box.group(1)] = option.group(1) if option else ""
    return chosen


def token_of(page: str) -> str:
    return re.search(r'name="token" value="([^"]+)"', page).group(1)


@pytest.fixture
def store():
    return MemoryStore(max_bytes=10 * 1024 * 1024)


@pytest.fixture
def client(store):
    return TestClient(create_app(S.Settings(), store=store))


def test_the_sample_file_ships_with_the_app():
    # The demonstration needs this file in the repository (and, at deploy, in the app's image).
    assert S.SAMPLE_FILE.is_file()
    # Compare the header line, not raw bytes: git on Windows may check the file out with CRLF line endings,
    # which the tool reads the same way (found 2026-12-28, Development Guide Step 37).
    header = S.SAMPLE_FILE.read_bytes().splitlines()[0]
    assert header == b"Sold To,Store Type,Inv Date,Product Group,Ext Price,Bottles,Zip"


def test_the_start_page_offers_the_sample(client):
    page = client.get("/")
    assert 'action="/demo"' in page.text and "Try the sample" in page.text
    assert S.SAMPLE_SOURCE_URL in page.text


def test_the_sample_guesses_every_column_right(client):
    page = client.post("/demo", data={"sample": "iowa"})
    assert page.status_code == 200
    assert page.headers["cache-control"] == "no-store"
    assert page.headers["x-robots-tag"] == ROBOTS
    assert "sample file" in page.text and "80,372 rows" in page.text
    assert chosen_columns(page.text) == {
        "customer": "Sold To",
        "date": "Inv Date",
        "amount": "Ext Price",
        "product": "Product Group",
        "account_type": "Store Type",
        "zip": "Zip",
    }
    assert S.SAMPLE_LICENCE in page.text  # the CC BY credit is on the page


def test_the_sample_check_shows_the_real_figures(client):
    match = client.post("/demo", data={"sample": "iowa"})
    page = client.post("/check", data={"token": token_of(match.text), **chosen_columns(match.text)})
    assert page.status_code == 200
    text = re.sub(r"<[^>]+>", " ", page.text)
    # The figures from the sample itself (scripts/make_sample_sales.py; rebuilt with product groups 2026-12-27,
    # Step 37: the same 10,931 store-days and total as before, now one row per store, day and product group).
    assert "80,372" in text and "45,678,561.96" in text
    assert "<th>Customers</th><td>300</td>" in page.text
    assert "263 lines have a negative amount" in text
    assert "<svg" in page.text  # the month chart
    assert "upload your own file" in text and S.SAMPLE_LICENCE in text
    assert "Close the sample" in text


def test_each_visitor_gets_their_own_token_and_the_sample_is_shared(client, store):
    first = token_of(client.post("/demo", data={"sample": "iowa"}).text)
    second = token_of(client.post("/demo", data={"sample": "iowa"}).text)
    assert first != second
    assert store.get(first).data is store.get(second).data  # one copy in memory, not one per visitor
    assert store.held_bytes() == 0  # and it does not fill the visitors' allowance


def test_the_sample_still_works_when_the_store_is_full(store):
    tiny = MemoryStore(max_bytes=10)
    client = TestClient(create_app(S.Settings(), store=tiny))
    assert client.post("/demo", data={"sample": "iowa"}).status_code == 200


def test_closing_the_sample(client, store):
    token = token_of(client.post("/demo", data={"sample": "iowa"}).text)
    page = client.post("/forget", data={"token": token})
    assert page.status_code == 200 and "The sample is closed" in page.text
    assert store.get(token) is None


def test_the_demo_accepts_only_a_small_plain_form(client):
    page = client.post("/demo", files={"file": ("big.csv", b"x" * 2_000_000, "text/csv")})
    assert page.status_code == 400
    assert client.get("/demo").status_code == 405


def test_without_a_sample_the_button_is_hidden(tmp_path: Path):
    client = TestClient(create_app(S.Settings(sample_file=tmp_path / "missing.csv")))
    assert 'action="/demo"' not in client.get("/").text
    page = client.post("/demo", data={"sample": "iowa"})
    assert page.status_code == 503 and "upload your own" in page.text


def test_the_sample_is_not_held_to_the_visitors_row_limit():
    client = TestClient(create_app(S.Settings(max_rows=1_000)))
    match = client.post("/demo", data={"sample": "iowa"})
    assert match.status_code == 200
    assert client.post("/check", data={"token": token_of(match.text), **chosen_columns(match.text)}).status_code == 200


def test_a_damaged_sample_gives_a_plain_message(tmp_path: Path):
    broken = tmp_path / "broken.csv"
    broken.write_bytes(b"\x00\x01\x02 not a table")
    client = TestClient(create_app(S.Settings(sample_file=broken)))
    page = client.post("/demo", data={"sample": "iowa"})
    assert page.status_code == 503 and "could not be read" in page.text
