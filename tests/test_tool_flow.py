"""Tests for the tool's pages after the upload: matching the columns, the file check and deleting the file."""

import logging
import re
import tempfile

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import settings as S
from app.main import create_app
from app.store import MemoryStore

ROBOTS = "noindex, nofollow, noarchive, nosnippet, noimageindex"


def sales_csv(customers=40, days=365, marker="ACME-SECRET-5521"):
    rows = []
    for c in range(customers):
        for d in range(0, days, 9):
            date = pd.Timestamp("2025-01-01") + pd.Timedelta(days=d + c % 9)
            if date > pd.Timestamp("2025-12-31"):
                continue
            category = ("Gin", "Rum", "Whiskey")[(c + d) % 3]
            rows.append(f"{marker} {c},{date:%m/%d/%Y},\"${100 + c:,.2f}\",5030{c % 10},{category}")
    return ("Sold To,Inv Date,Ext Price,Zip,Category\n" + "\n".join(rows) + "\n").encode()


@pytest.fixture
def client():
    return TestClient(create_app(S.Settings(max_upload_mb=5, max_rows=200_000)))


def start(client, data=None, name="sales.csv"):
    response = client.post("/upload", files={"file": (name, data or sales_csv(), "text/csv")})
    token = re.search(r'name="token" value="([^"]+)"', response.text).group(1)
    return response, token


def chosen(html):
    return {role: value for role, value in
            re.findall(r'<select id="(\w+)".*?<option value="([^"]*)"[^>]*selected', html, re.S)}


def test_the_guesses_are_filled_in(client):
    response, _ = start(client)
    assert chosen(response.text) == {"customer": "Sold To", "date": "Inv Date", "amount": "Ext Price",
                                     "product": "Category", "account_type": "", "zip": "Zip"}


def test_the_token_travels_in_a_hidden_field_never_in_an_address(client):
    response, token = start(client)
    assert f'type="hidden" name="token" value="{token}"' in response.text
    assert token not in " ".join(re.findall(r'(?:href|action)="([^"]+)"', response.text))
    assert len(token) >= 40


def test_check_page_describes_the_file(client):
    response, token = start(client)
    page = client.post("/check", data={"token": token, **chosen(response.text)})
    assert page.status_code == 200
    assert "File check" in page.text
    assert ">40<" in page.text                                    # customers
    assert "01 January 2025" in page.text and "December 2025" in page.text
    assert "No line is an exact repeat" in page.text
    assert "<svg" in page.text and "<rect" in page.text
    assert page.headers["cache-control"] == "no-store"
    assert page.headers["x-robots-tag"] == ROBOTS


def test_repeated_lines_are_flagged_on_the_check_page(client):
    data = sales_csv()
    lines = data.decode().splitlines()
    late = [line for line in lines[1:] if line.split(",")[1][:3] in ("10/", "11/", "12/")]   # October to December
    doubled = "\n".join(lines + late) + "\n"
    response, token = start(client, doubled.encode())
    page = client.post("/check", data={"token": token, **chosen(response.text)})
    assert "Look at this:" in page.text
    assert "exact repeats" in page.text


def test_a_bad_choice_of_columns_is_sent_back_with_the_reason(client):
    response, token = start(client)
    choice = chosen(response.text) | {"amount": "Inv Date"}
    page = client.post("/check", data={"token": token, **choice})
    assert page.status_code == 422
    assert "chosen for more than one thing" in page.text
    assert "Match the columns" in page.text


def test_a_missing_required_column_is_sent_back(client):
    response, token = start(client)
    page = client.post("/check", data={"token": token, **(chosen(response.text) | {"customer": ""})})
    assert page.status_code == 422
    assert "Choose the column that holds the customer" in page.text


def test_delete_now_removes_the_file(client):
    _, token = start(client)
    assert len(client.app.state.store) == 1
    page = client.post("/forget", data={"token": token})
    assert "Your file has been deleted" in page.text
    assert len(client.app.state.store) == 0
    again = client.post("/check", data={"token": token, "customer": "Sold To", "date": "Inv Date", "amount": "Ext Price"})
    assert again.status_code == 410
    assert "no longer held" in again.text


def test_an_expired_file_is_gone():
    now = [0.0]
    store = MemoryStore(minutes=30, clock=lambda: now[0])
    client = TestClient(create_app(S.Settings(), store=store))
    _, token = start(client)
    now[0] += 31 * 60
    page = client.post("/check", data={"token": token, "customer": "Sold To", "date": "Inv Date", "amount": "Ext Price"})
    assert page.status_code == 410
    assert len(store) == 0


def test_when_memory_is_full_new_uploads_wait():
    client = TestClient(create_app(S.Settings(max_held_mb=0.01)))
    response = client.post("/upload", files={"file": ("s.csv", sales_csv(), "text/csv")})
    assert response.status_code == 503
    assert "busy" in response.text


def test_a_file_sent_to_the_check_page_is_refused_without_touching_disk(client, monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("tried to create a temporary file")
    for name in ("TemporaryFile", "NamedTemporaryFile", "SpooledTemporaryFile", "mkstemp"):
        monkeypatch.setattr(tempfile, name, refuse)
    page = client.post("/check", files={"file": ("big.csv", b"x" * 2_000_000, "text/csv")}, data={"token": "t"})
    assert page.status_code == 400
    page = client.post("/forget", files={"file": ("big.csv", b"x" * 2_000_000, "text/csv")})
    assert page.status_code == 400


def test_the_whole_visit_never_touches_disk_or_logs(monkeypatch, caplog):
    def refuse(*args, **kwargs):
        raise AssertionError("tried to create a temporary file")
    for name in ("TemporaryFile", "NamedTemporaryFile", "SpooledTemporaryFile", "mkstemp", "mkdtemp"):
        monkeypatch.setattr(tempfile, name, refuse)
    caplog.set_level(logging.DEBUG)
    client = TestClient(create_app(S.Settings(max_upload_mb=5, max_rows=200_000)))
    data = sales_csv(customers=600, marker="LOGMARK-8812")              # over Starlette's 1 MB spool
    assert len(data) > 1_100_000
    response, token = start(client, data, name="private-ledger.csv")
    client.post("/check", data={"token": token, **chosen(response.text)})
    client.post("/forget", data={"token": token})
    logged = "\n".join(r.getMessage() for r in caplog.records)
    assert "LOGMARK-8812" not in logged and "private-ledger" not in logged and token not in logged


def test_new_pages_keep_the_privacy_rules(client):
    response, token = start(client)
    pages = [response, client.post("/check", data={"token": token, **chosen(response.text)}),
             client.post("/forget", data={"token": token})]
    for page in pages:
        assert f'<meta name="robots" content="{ROBOTS}">' in page.text
        assert S.FOOTER in page.text
        assert "<script" not in page.text
        assert page.headers["x-robots-tag"] == ROBOTS
