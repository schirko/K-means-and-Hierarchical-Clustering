"""Tests for "Who doesn't fit their label" (item 96): segmentation/misfits.py and the /labels page."""

import csv
import html
import io
import re

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import settings as S
from app.main import create_app
from segmentation.alike import Alike
from segmentation.labelcheck import check_labels
from segmentation.labels import store_type
from segmentation.misfits import (
    FITS,
    MISFIT,
    MISFIT_BORDER,
    NO_LABEL,
    NOT_JUDGED,
    SPREAD,
    TOO_FEW,
    find_misfits,
    latest_labels,
)

MAP = {"customer": "c", "date": "d", "amount": "a", "product": "p", "account_type": "t", "zip": None}


def grouped(rows):
    """An Alike result holding only what the label check reads: each customer's group, margin and spend."""
    members = pd.DataFrame(rows, columns=["customer", "group", "margin"]).set_index("customer")
    members["runner_up"] = "Other"
    members["spend"] = range(len(members), 0, -1)
    return Alike([], len(members), 0, 0.0, 0.0, k=2, members=members)


# ---------- each customer's label ----------


def test_the_latest_label_is_used_and_changes_are_counted():
    table = pd.DataFrame(
        {
            "c": ["A", "A", "A", "B", "B", "C"],
            "d": ["2025-03-01", "2025-01-01", "2025-02-01", "2025-01-01", "", "2025-01-01"],
            "t": ["Shop", "Bar", "", "Bar", "Shop", " "],
        }
    )
    labels, changed = latest_labels(table, MAP)
    assert labels.to_dict() == {"A": "Shop", "B": "Bar"}  # B's undated "Shop" loses to a dated line; C has none
    assert changed == 2


def test_a_file_with_no_labels_gives_none():
    labels, changed = latest_labels(pd.DataFrame({"c": ["A"], "d": ["2025-01-01"], "t": [""]}), MAP)
    assert labels.empty and changed == 0


# ---------- the rules ----------


def test_the_rules_for_fits_misfits_and_not_judged():
    rows = [(f"bar{i}", "G1", 0.4) for i in range(8)]  # 8 of 10 bars in G1: 80%, so G1 is typical of bars
    rows += [("bar8", "G2", 0.25), ("bar9", "G2", 0.05)]  # firmly elsewhere, and on a border
    rows += [(f"shop{i}", "G1" if i < 6 else "G2", 0.4) for i in range(11)]  # 6 of 11: spread, not judged
    rows += [(f"pub{i}", "G1", 0.4) for i in range(9)]  # 9 all in one group: too few to set a pattern
    rows += [("nolabel", "G2", 0.4)]
    labels = pd.Series({c: re.sub(r"\d", "", c) for c, *_ in rows if c != "nolabel"})
    result = find_misfits(grouped(rows), labels)

    assert result.members.loc["bar0", "verdict"] == FITS
    assert result.members.loc["bar8", "verdict"] == MISFIT
    assert result.members.loc["bar9", "verdict"] == MISFIT_BORDER
    assert result.members.loc["shop0", "verdict"] == NOT_JUDGED
    assert result.members.loc["pub0", "verdict"] == NOT_JUDGED
    assert result.members.loc["nolabel", "verdict"] == NO_LABEL
    assert result.counts == {MISFIT: 1, MISFIT_BORDER: 1, FITS: 8, NOT_JUDGED: 20, NO_LABEL: 1}
    assert result.labels.loc["bar", "expected"] == "G1"
    assert result.labels.loc["shop", "why_not"] == SPREAD
    assert result.labels.loc["pub", "why_not"] == TOO_FEW
    assert result.members.loc["bar8", "expected"] == "G1"
    assert [c.title for c in result.caveats] == ["Some customers have no label"]


def test_when_no_label_has_a_typical_group_nobody_is_judged_and_the_page_says_why():
    rows = [(f"x{i}", "G1" if i % 2 else "G2", 0.4) for i in range(20)]
    result = find_misfits(grouped(rows), pd.Series({c: "Any" for c, *_ in rows}), changed_label=3)
    assert result.counts[NOT_JUDGED] == 20
    titles = [c.title for c in result.caveats]
    assert titles == ["No label has a typical group", "Some labels changed during the file"]


def test_many_labels_are_flagged():
    rows = [(f"x{i}", "G1", 0.4) for i in range(40)]
    result = find_misfits(grouped(rows), pd.Series({c: c for c, *_ in rows}))
    assert "Many different labels" in [c.title for c in result.caveats]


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


def test_the_sample_store_type_is_the_guess_from_the_name():
    t = pd.read_csv(S.SAMPLE_FILE, dtype=str, keep_default_na=False)
    names = t["Sold To"].str.replace(r" #\d+$", "", regex=True)
    assert (t["Store Type"] == names.map(store_type)).all()
    assert t.groupby("Sold To")["Store Type"].nunique().max() == 1  # one type per store


def test_the_sample_page_shows_the_independently_checked_figures(client, sample):
    page = client.post("/labels", data=sample)
    assert page.status_code == 200
    assert page.headers["cache-control"] == "no-store"
    text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page.text)))
    # Worked out separately with notebook 05's own function (labelcheck.check_labels) on the "Who buys alike"
    # groups and the store types: 152 fit, 26 don't (18 firmly, 8 on a border), 100 not judged.
    for verdict, n in ((MISFIT, 18), (MISFIT_BORDER, 8), (FITS, 152), (NOT_JUDGED, 100)):
        assert f"{verdict} {n} " in text
    assert "Convenience store 122 Leans to Whiskey liqueur 85% Yes" in text
    assert "Liquor store 45 Leans to American whiskey 49% No: spread across groups" in text
    assert "Tobacco shop 6 Leans to Tequila and Brandy 67% No: fewer than 10 customers" in text
    assert "Don't fit their label (18)" in text and "Don't fit, but on a border (8)" in text
    assert "The sample's store types are guesses" in text


def test_the_sample_figures_match_notebook_05s_function(client, sample):
    rows = list(csv.DictReader(io.StringIO(client.post("/alike.csv", data=sample).content.decode("utf-8-sig"))))
    groups = pd.DataFrame(rows).set_index("Customer")
    kinds = groups.index.str.replace(r" #\d+$", "", regex=True).map(store_type)
    check = check_labels(
        pd.Series(kinds, index=groups.index), groups["Group"], groups["Border margin"].astype(float), min_share=0.8
    )
    assert check["verdict"].value_counts().to_dict() == {"Fits": 152, "Not judged": 100, "Does not fit": 26}
    assert int((check["verdict"].eq("Does not fit") & check["firm"]).sum()) == 18


def test_the_download_has_every_checked_customer_misfits_first(client, sample):
    response = client.post("/labels.csv", data=sample)
    assert response.status_code == 200
    assert response.headers["content-disposition"] == 'attachment; filename="label-check-sample.csv"'
    assert response.headers["cache-control"] == "no-store"
    rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
    assert len(rows) == 278
    verdicts = [r["Verdict"] for r in rows]
    assert verdicts[:18] == [MISFIT] * 18 and verdicts[18:26] == [MISFIT_BORDER] * 8
    assert rows[0]["Customer"] == "SAHOTA FOOD MART #4301"  # the largest misfit, as on the page
    assert all(r["Group typical of the label"] for r in rows[:26])


# ---------- what the page refuses ----------


def test_the_page_needs_a_label_column_and_a_product_column(client, sample):
    page = client.post("/labels", data={**sample, "account_type": ""})
    assert page.status_code == 422 and "your own label for each customer" in page.text
    page = client.post("/labels", data={**sample, "product": ""})
    assert page.status_code == 422 and "product or product group column" in page.text
    assert client.post("/labels.csv", data={**sample, "account_type": ""}).status_code == 422
    assert client.post("/labels", data={**sample, "token": "gone"}).status_code == 410
    assert client.get("/labels").status_code == 405


def test_the_file_check_page_offers_the_answer_only_with_both_columns(client, sample):
    page = client.post("/check", data=sample).text
    assert '<button type="submit">Who doesn\'t fit their label?</button>' in page
    page = client.post("/check", data={**sample, "account_type": ""}).text
    assert '<button type="submit" disabled>Who doesn\'t fit their label?</button>' in page


# ---------- an uploaded file ----------


def labelled_file() -> bytes:
    """40 customers, two buying patterns; 20 "Bar" buy beer, 20 "=Shop" buy wine, but two bars buy wine."""
    lines = ["Customer,Date,Amount,Category,Account Type"]
    for n in range(40):
        name, wine = f"Cust {n:02d}", n >= 20 or n in (0, 1)
        label = "Bar" if n < 20 else "=Shop"
        for week in range(12):
            day = (pd.Timestamp("2025-01-03") + pd.Timedelta(days=7 * week)).strftime("%Y-%m-%d")
            main, other = ("Wine", "Beer") if wine else ("Beer", "Wine")
            lines.append(f"{name},{day},{900 + n},{main},{label}")
            lines.append(f"{name},{day},{100 + week},{other},{label}")
    return ("\n".join(lines) + "\n").encode()


def test_an_uploaded_file_finds_the_two_bars_that_buy_like_shops(client):
    match = client.post("/upload", files={"file": ("sales.csv", labelled_file(), "text/csv")}).text
    form = form_from(match)
    assert form["account_type"] == "Account Type"
    page = client.post("/labels", data=form)
    assert page.status_code == 200
    rows = list(csv.DictReader(io.StringIO(client.post("/labels.csv", data=form).content.decode("utf-8-sig"))))
    misfits = {r["Customer"] for r in rows if r["Verdict"] == MISFIT}
    assert misfits == {"Cust 00", "Cust 01"}
    assert {r["Label"] for r in rows} == {"Bar", "'=Shop"}  # a label shaped like a formula downloads as text
