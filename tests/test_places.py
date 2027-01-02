"""Tests for "Where each group is" (item 97): segmentation/places.py and the /places page."""

import csv
import html
import io
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import settings as S
from app.main import create_app
from segmentation.geo import _neighbour_mask, clustering_test, load_zip_centres
from segmentation.places import GATHERED, NOT_GATHERED, clean_zip, gathering_test, neighbour_pairs

# ---------- the pieces ----------


def test_zip_codes_are_cleaned():
    raw = pd.Series(["50010", "50010-1234", "2134", "123", "50010.0", " 52807 ", "abc", "", "123456", "12"])
    assert clean_zip(raw).fillna("").tolist() == ["50010", "50010", "02134", "00123", "50010", "52807", "", "", "", ""]


def test_neighbour_pairs_match_notebook_06s_table():
    rng = np.random.default_rng(1)
    lat, lon = 41 + rng.random(150) * 2, -94 + rng.random(150) * 3
    first, second = neighbour_pairs(lat, lon, miles=10, chunk=40)  # several chunks
    mask = _neighbour_mask(lat, lon, 10)
    assert sorted(zip(first.tolist(), second.tolist(), strict=True)) == sorted(zip(*np.nonzero(mask), strict=True))


def test_the_fast_test_gives_notebook_06s_figures():
    rng = np.random.default_rng(2)
    lat, lon = 41 + rng.random(120), -94 + rng.random(120)
    group = pd.Series(rng.choice(["A", "B", "C"], 120))
    kind = pd.Series(rng.choice(["x", "y"], 120))
    first, second = neighbour_pairs(lat, lon)
    for within in (None, kind):
        fast = gathering_test(first, second, group, within=within, shuffles=99, seed=5)
        slow = clustering_test(lat, lon, group, within=within, miles=10, shuffles=99, seed=5)
        pd.testing.assert_frame_equal(fast[["observed", "by_chance", "p"]], slow)


# ---------- the sample ----------


@pytest.fixture
def client():
    return TestClient(create_app(S.Settings()))


def form_from(page: str) -> dict:
    values = {"token": re.search(r'name="token" value="([^"]+)"', page).group(1)}
    for box in re.finditer(r'<select id="(\w+)"[^>]*>(.*?)</select>', page, re.S):
        option = re.search(r'<option value="([^"]*)" selected', box.group(2))
        values[box.group(1)] = option.group(1) if option else ""
    return values


@pytest.fixture
def sample(client):
    return form_from(client.post("/demo", data={"sample": "iowa"}).text)


def page_text(response) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", response.text)))


def rows_of(response) -> list[dict]:
    return list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))


def test_the_sample_page_shows_the_places_and_the_gathering(client, sample):
    page = client.post("/places", data=sample)
    assert page.status_code == 200
    assert page.headers["cache-control"] == "no-store"
    assert "<script" not in page.text
    text = page_text(page)
    assert "Placed by zip code 276" in text and "Zip code not a US zip area 2" in text
    # The same figures as notebook 06's own function on the same customers (next test).
    assert (
        "Leans to Tequila and Brandy 32% 14% 18% Gathered in particular places, and not explained by the label" in text
    )
    assert "Leans to Whiskey liqueur 45% 47% 46% Not more gathered than chance" in text
    assert "Leans to American whiskey 33% 36% 36% Not more gathered than chance" in text
    assert text.count('class="map"') == 0 and page.text.count('<svg class="map"') == 3  # one map per group


def test_the_sample_gathering_matches_notebook_06s_function(client, sample):
    rows = [
        r for r in rows_of(client.post("/places.csv", data=sample)) if r["Latitude"] and r["Group"] != "Not grouped"
    ]
    lat, lon = [float(r["Latitude"]) for r in rows], [float(r["Longitude"]) for r in rows]
    group = pd.Series([r["Group"] for r in rows])
    slow = clustering_test(lat, lon, group, miles=10, shuffles=999, seed=0)
    assert len(rows) == 276
    assert slow.loc["Leans to Tequila and Brandy", "p"] <= 0.005
    assert round(slow.loc["Leans to Tequila and Brandy", "observed"], 2) == 0.32
    assert round(slow.loc["Leans to Tequila and Brandy", "by_chance"], 2) == 0.14
    assert slow.loc["Leans to Whiskey liqueur", "p"] > 0.005 and slow.loc["Leans to American whiskey", "p"] > 0.005


def test_each_map_draws_one_circle_per_zip_code_of_its_group(client, sample):
    page = client.post("/places", data=sample).text
    rows = [r for r in rows_of(client.post("/places.csv", data=sample)) if r["Latitude"]]
    maps = re.findall(r'<svg class="map".*?</svg>', page, re.S)
    for svg, name in zip(
        maps, ["Leans to Whiskey liqueur", "Leans to American whiskey", "Leans to Tequila and Brandy"], strict=True
    ):
        assert html.escape(name) in svg
        zips = {r["Zip code"] for r in rows if r["Group"] == name}
        assert svg.count('class="mine"') == len(zips)


def test_the_download_and_the_zip_areas_add_up(client, sample):
    response = client.post("/places.csv", data=sample)
    assert response.status_code == 200
    assert response.headers["content-disposition"] == 'attachment; filename="where-each-group-is-sample.csv"'
    assert response.headers["cache-control"] == "no-store"
    rows = rows_of(response)
    assert len(rows) == 300
    placed = pd.Series([r["Placed"] for r in rows]).value_counts().to_dict()
    # From the sample file itself: 298 of its 300 zip codes are Census zip areas; 52303 and 52733 are not.
    assert placed == {"Placed by zip code": 298, "Not a US zip code area": 2}
    assert sum(r["Group"] == "Not grouped" for r in rows) == 22
    assert all(r["Zip area"] == r["Zip code"][:3] for r in rows)
    # The zip-area table: customers, at risk and spend at risk, from the same rows.
    page = page_text(client.post("/places", data=sample))
    table = pd.DataFrame(rows).assign(spend=lambda d: d["Spend, last 12 months"].astype(float))
    top = table.groupby("Zip area")["spend"].sum().sort_values(ascending=False).index[0]
    area = table[table["Zip area"] == top]
    risk = area[area["Slipping-away status"].isin(["Overdue", "Gone quiet"])]
    assert f"{top}xx {len(area)} {area['spend'].sum():,.0f} " in page
    assert f" {len(risk)} {risk['spend'].sum():,.0f} " in page


def test_the_label_page_shows_each_misfits_zip_code(client, sample):
    page = page_text(client.post("/labels", data=sample))
    assert "SAHOTA FOOD MART #4301 50320 Convenience store" in page
    rows = rows_of(client.post("/labels.csv", data=sample))
    assert list(rows[0])[:3] == ["Customer", "Zip code", "Label"] and rows[0]["Zip code"] == "50320"
    no_zip = client.post("/labels", data={**sample, "zip": ""}).text
    assert "<th>Zip code</th>" not in no_zip


# ---------- what the page refuses ----------


def test_the_page_needs_a_zip_and_a_product_column(client, sample):
    page = client.post("/places", data={**sample, "zip": ""})
    assert page.status_code == 422 and "needs a zip code column" in page.text
    page = client.post("/places", data={**sample, "product": ""})
    assert page.status_code == 422 and "product or product group column" in page.text
    assert client.post("/places.csv", data={**sample, "zip": ""}).status_code == 422
    assert client.post("/places", data={**sample, "token": "gone"}).status_code == 410
    assert client.get("/places").status_code == 405


def test_the_file_check_page_offers_the_map_only_with_both_columns(client, sample):
    assert '<button type="submit">Where is each group?</button>' in client.post("/check", data=sample).text
    page = client.post("/check", data={**sample, "zip": ""}).text
    assert '<button type="submit" disabled>Where is each group?</button>' in page


def test_without_the_zip_code_file_the_page_says_so(tmp_path):
    client = TestClient(create_app(S.Settings(zip_centres_file=tmp_path / "missing.zip")))
    form = form_from(client.post("/demo", data={"sample": "iowa"}).text)
    page = client.post("/places", data=form)
    assert page.status_code == 503 and "zip code data is not available" in page.text
    assert client.post("/alike", data=form).status_code == 200  # the other answers still work


# ---------- an uploaded file ----------

IOWA_ZIPS = ["50010", "50309", "52402", "52807", "50701", "51501", "52001", "50401", "52240", "50613"]


def placed_file(zips) -> bytes:
    """40 customers in two buying patterns, each with a zip code from ``zips`` (cycled)."""
    lines = ["Customer,Date,Amount,Category,Zip"]
    for n in range(40):
        zip_code = zips[n % len(zips)]
        for week in range(12):
            day = (pd.Timestamp("2025-01-03") + pd.Timedelta(days=7 * week)).strftime("%Y-%m-%d")
            main, other = ("Wine", "Beer") if n % 2 else ("Beer", "Wine")
            lines.append(f"Cust {n:02d},{day},{900 + n},{main},{zip_code}")
            lines.append(f"Cust {n:02d},{day},{100 + week},{other},{zip_code}")
    return ("\n".join(lines) + "\n").encode()


def upload(client, data):
    return form_from(client.post("/upload", files={"file": ("sales.csv", data, "text/csv")}).text)


def test_a_customer_far_from_the_rest_is_left_off_the_map_and_counted(client):
    form = upload(client, placed_file(IOWA_ZIPS * 3 + ["99501"] + IOWA_ZIPS))  # one Anchorage customer
    page = client.post("/places", data=form)
    assert page.status_code == 200
    text = page_text(page)
    assert "Some customers are far from the rest" in text and "1 customers are placed far outside" in text
    assert "99501" not in "".join(re.findall(r'<svg class="map".*?</svg>', page.text, re.S))


def test_lost_leading_zeros_are_put_back(client):
    form = upload(client, placed_file(["2134", "2139", "2115", "2116", "2118"]))  # Boston, as a spreadsheet saves it
    assert form["zip"] == "Zip" or form["zip"] == ""  # 4-digit codes may not be guessed; choose the column
    rows = rows_of(client.post("/places.csv", data={**form, "zip": "Zip"}))
    assert {r["Zip code"] for r in rows} == {"02134", "02139", "02115", "02116", "02118"}
    assert all(r["Placed"] == "Placed by zip code" for r in rows)


def test_a_zip_column_with_no_us_codes_is_refused(client):
    form = upload(client, placed_file(["SW1A", "EC1A", "N1"]))
    page = client.post("/places", data={**form, "zip": "Zip"})
    assert page.status_code == 422 and "None of the zip codes" in page.text


def test_the_census_file_is_the_one_documented():
    centres = load_zip_centres(S.ZIP_CENTRES_FILE)
    assert len(centres) == 33_791 and Path(S.ZIP_CENTRES_FILE).stat().st_size == 952_026
    assert NOT_GATHERED != GATHERED
