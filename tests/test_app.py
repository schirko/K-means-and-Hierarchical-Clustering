"""Tests for the web tool (app/): privacy headers, pages, and the in-memory upload."""

import logging
import re
import tempfile

import pytest
from fastapi.testclient import TestClient

from app import settings as S
from app.main import create_app

ROBOTS = "noindex, nofollow, noarchive, nosnippet, noimageindex"


@pytest.fixture
def client():
    return TestClient(create_app(S.Settings(max_upload_mb=2, max_rows=1000)))


def csv_bytes(rows=3, marker="ZEBRA-MARKER-7731"):
    lines = ["customer,invoice_date,amount,zip"]
    lines += [f"{marker} Store {i},2025-01-{(i % 28) + 1:02d},{10 + i}.50,50309" for i in range(rows)]
    return ("\n".join(lines) + "\n").encode()


def upload(client, data, name="sales.csv"):
    return client.post("/upload", files={"file": (name, data, "text/csv")})


# ---------- headers on every response ----------


@pytest.mark.parametrize(
    "method,path",
    [
        ("get", "/"),
        ("get", "/robots.txt"),
        ("get", "/health"),
        ("get", "/static/app.css"),
        ("get", "/no-such-page"),
        ("post", "/upload"),
        ("post", "/check"),
        ("post", "/forget"),
        ("get", "/docs"),
    ],
)
def test_every_response_carries_the_privacy_and_security_headers(client, method, path):
    response = getattr(client, method)(path)
    assert response.headers["x-robots-tag"] == ROBOTS
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    csp = response.headers["content-security-policy"]
    assert "default-src 'self'" in csp and "frame-ancestors 'none'" in csp


def test_upload_results_and_errors_carry_the_headers_too(client):
    assert upload(client, csv_bytes()).headers["x-robots-tag"] == ROBOTS
    assert upload(client, b"").headers["x-robots-tag"] == ROBOTS


def test_only_one_robots_header_even_if_a_route_sets_its_own(client):
    response = client.get("/")
    assert response.headers.get_list("x-robots-tag") == [ROBOTS]


# ---------- pages ----------


def test_pages_have_the_robots_tag_footer_and_no_outside_resources(client):
    pages = [
        client.get("/"),
        upload(client, csv_bytes()),
        client.get("/no-such-page"),
        client.post("/demo", data={"sample": "iowa"}),
    ]
    # Plain links (never loaded resources) to the sample's source and licence are allowed:
    # CC BY asks for both, and Referrer-Policy no-referrer means following one sends nothing about this site.
    allowed = ("/", "#", S.PROJECT_PAGE, S.CODE_URL, S.SAMPLE_SOURCE_URL, S.SAMPLE_LICENCE_URL)
    for page in pages:
        html = page.text
        assert f'<meta name="robots" content="{ROBOTS}">' in html
        assert S.FOOTER in html
        assert "schirkofsky" not in html.lower()
        for target in re.findall(r'(?:src|href)="([^"]+)"', html):
            assert target.startswith(allowed), target
        for target in re.findall(r'src="([^"]+)"', html):
            assert target.startswith("/"), target
        assert "<script" not in html


def test_start_page_says_nothing_is_stored(client):
    html = client.get("/").text
    assert "Nothing is stored." in html
    assert "never written to disk" in html
    assert "30 minutes after you last use it" in html


def test_robots_txt_allows_crawling_so_the_noindex_can_be_read(client):
    text = client.get("/robots.txt").text
    assert "User-agent: *" in text and "Allow: /" in text
    assert "Disallow" not in text


def test_developer_pages_are_switched_off(client):
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404


def test_unknown_page_is_a_friendly_404(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert "That page does not exist." in response.text


# ---------- the upload ----------


def test_a_good_csv_goes_to_the_matching_page(client):
    response = upload(client, csv_bytes(rows=25))
    assert response.status_code == 200
    assert "Match the columns" in response.text
    assert "25 rows and" in response.text
    for column in ("customer", "invoice_date", "amount", "zip"):
        assert f'<option value="{column}"' in response.text
    assert response.headers["cache-control"] == "no-store"


def test_semicolon_files_and_windows_text_are_read(client):
    data = "kunde;datum;betrag\nCafé Müller;2025-01-02;12,50\n".encode("cp1252")
    response = upload(client, data)
    assert response.status_code == 200
    assert "Café Müller" in response.text


def test_the_upload_never_touches_the_disk(client, monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("an upload tried to create a temporary file")

    for name in ("TemporaryFile", "NamedTemporaryFile", "SpooledTemporaryFile", "mkstemp", "mkdtemp"):
        monkeypatch.setattr(tempfile, name, refuse)
    big = csv_bytes(rows=60_000)[:1_900_000]  # about 1.9 MB: Starlette's own parser would spill this to disk
    big = big[: big.rfind(b"\n") + 1]
    app_client = TestClient(create_app(S.Settings(max_upload_mb=2, max_rows=100_000)))
    response = upload(app_client, big)
    assert response.status_code == 200, response.text


def test_nothing_from_the_file_reaches_the_logs(client, caplog):
    caplog.set_level(logging.DEBUG)
    upload(client, csv_bytes(marker="SECRET-CUSTOMER-4410"), name="private-customers.csv")
    upload(client, b"SECRET-CUSTOMER-4410\x00\x00binary")
    logged = "\n".join(r.getMessage() for r in caplog.records)
    assert "SECRET-CUSTOMER-4410" not in logged
    assert "private-customers" not in logged


def test_a_file_over_the_size_limit_is_refused(client):
    too_big = b"a,b\n" + b"1,2\n" * 700_000  # about 2.8 MB against a 2 MB limit
    response = upload(client, too_big)
    assert response.status_code == 413
    assert "larger than 2 MB" in response.text


def test_a_declared_size_over_the_limit_is_refused_before_reading(client):
    response = client.post(
        "/upload",
        content=b"x",
        headers={"content-type": "multipart/form-data; boundary=abc", "content-length": str(10 * 1024 * 1024)},
    )
    assert response.status_code == 413


def test_too_many_rows_is_refused(client):
    response = upload(client, csv_bytes(rows=1500))
    assert response.status_code == 413
    assert "more than 1,000 rows" in response.text


@pytest.mark.parametrize(
    "data,expected",
    [
        (b"", "The file is empty"),
        (b"PK\x03\x04rest-of-a-zip", "looks like an Excel file"),
        (b"\x00\x01\x02binary", "does not look like a text"),
        (b"just one column\nvalue\n", "two or more columns"),
        (b"a,b\n", "at least one row"),
    ],
)
def test_bad_files_get_a_plain_message(client, data, expected):
    response = upload(client, data)
    assert response.status_code == 400
    assert expected in response.text
    assert "Nothing from your file was kept." in response.text


def test_a_form_without_a_file_is_refused(client):
    response = client.post("/upload", data={"other": "x"}, files={"note": (None, "hello")})
    assert response.status_code == 400
    assert "No file was chosen" in response.text


def test_a_request_that_is_not_an_upload_is_refused(client):
    response = client.post("/upload", content=b"hello", headers={"content-type": "text/plain"})
    assert response.status_code == 400


def test_column_names_and_file_names_are_escaped(client):
    data = b"<script>alert(1)</script>,b\n<b onmouseover=x>cell</b>,2\n"
    response = upload(client, data, name="<img src=x onerror=alert(1)>.csv")
    assert response.status_code == 200
    assert "<script>alert(1)</script>" not in response.text
    assert "&lt;script&gt;" in response.text
    assert "<img src=x" not in response.text
    assert "<b onmouseover" not in response.text


def test_settings_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("MAX_UPLOAD_MB", "12")
    monkeypatch.setenv("MAX_ROWS", "500")
    monkeypatch.setenv("HOLD_MINUTES", "5")
    monkeypatch.setenv("MAX_HELD_MB", "100")
    settings = S.Settings.from_env()
    assert settings.max_upload_bytes == 12 * 1024 * 1024 and settings.max_rows == 500
    assert settings.hold_minutes == 5 and settings.max_held_bytes == 100 * 1024 * 1024


def test_two_columns_with_the_same_name_are_refused(client):
    response = upload(client, b"customer,customer,amount\na,b,1\n")
    assert response.status_code == 400
    assert "same name" in response.text


def test_a_crash_shows_a_plain_page_with_the_headers(monkeypatch):
    import app.main as main

    def explode(*args, **kwargs):
        raise RuntimeError("secret internal detail /srv/app/uploads.py")

    monkeypatch.setattr(main, "read_table", explode)
    crashing = TestClient(create_app(S.Settings()), raise_server_exceptions=False)
    response = crashing.post("/upload", files={"file": ("s.csv", b"a,b\n1,2\n", "text/csv")})
    assert response.status_code == 500
    assert "Something went wrong on our side" in response.text
    assert "secret internal detail" not in response.text and "Traceback" not in response.text
    assert response.headers["x-robots-tag"] == ROBOTS
    assert "default-src 'self'" in response.headers["content-security-policy"]


def test_no_cross_origin_access_is_granted(client):
    response = client.get("/", headers={"Origin": "https://example.com"})
    assert "access-control-allow-origin" not in response.headers
    preflight = client.options(
        "/upload", headers={"Origin": "https://example.com", "Access-Control-Request-Method": "POST"}
    )
    assert "access-control-allow-origin" not in preflight.headers
