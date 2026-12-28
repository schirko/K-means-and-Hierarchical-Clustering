"""Tests for question 1 in the tool: who buys alike (segmentation/alike.py and POST /alike).

The method's parts (shares, scaling, k-means, stability, the border margin) are tested in test_mix.py and
test_cluster.py. These tests check the written rules that replace notebook 04's judgement calls, and that on the
full Iowa year those rules give notebook 04's groups.
"""

import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import settings as S
from app.main import create_app
from segmentation.alike import (
    EVERYTHING_ELSE,
    MAX_PRODUCT_GROUPS,
    _names,
    choose_k,
    find_groups,
    min_group_size,
    spend_by_product,
)
from segmentation.cluster import agreement
from segmentation.iowa_groups import build_groups
from segmentation.labels import spirit_family

ROOT = Path(__file__).resolve().parents[1]


def three_kinds(per_kind=40, seed=0):
    """Customers of three clear kinds: mostly A, mostly B, or an even mix; sizes vary 100-fold."""
    rng = np.random.default_rng(seed)
    rows, names = [], []
    for kind, mix in [("a", [0.7, 0.1, 0.1, 0.1]), ("b", [0.1, 0.7, 0.1, 0.1]), ("even", [0.25] * 4)]:
        for i in range(per_kind):
            size = 10 ** rng.uniform(4, 5)
            shares = np.clip(np.array(mix) + rng.normal(0, 0.03, 4), 0.001, None)
            rows.append(size * shares / shares.sum())
            names.append(f"{kind}-{i:02d}")
    spend = pd.DataFrame(rows, index=names, columns=["Apples", "Bread", "Cheese", "Dates"])
    return spend, pd.Series(20, index=spend.index)


# ---------- the rules ----------


def test_three_clear_kinds_are_found_and_named():
    spend, days = three_kinds()
    result = find_groups(spend, days)
    assert result.k == 3
    kind = pd.Series(result.members.index.str.split("-").str[0], index=result.members.index)
    share, _ = agreement(kind.to_numpy(), result.members["group"].to_numpy())
    assert share == 1.0
    # The even-mix customers do buy more cheese and dates than the average customer (25% against 15%), so that
    # is their lean: the names compare each group with the average customer, not with an even split.
    assert set(result.groups.index) == {"Leans to Apples", "Leans to Bread", "Leans to Cheese and Dates"}
    assert result.ward_agreement == pytest.approx(1.0)


def test_size_does_not_decide_the_groups():
    spend, days = three_kinds()
    big = spend.copy()
    big.iloc[::2] *= 1000  # every other customer 1,000 times larger
    a, b = find_groups(spend, days), find_groups(big, days)
    both = a.members.index.intersection(b.members.index)  # the floor moves with the median, so compare
    assert len(both) >= 60  # the customers grouped both times
    share, _ = agreement(a.members.loc[both, "group"].to_numpy(), b.members.loc[both, "group"].to_numpy())
    assert share == 1.0


def test_who_is_left_out():
    spend, days = three_kinds()
    days.iloc[0] = 5  # too few order days
    spend.iloc[1] = spend.iloc[1] / 1000  # far below 7.5% of the median
    result = find_groups(spend, days)
    assert result.customers_left_out == 2
    assert spend.index[0] not in result.members.index and spend.index[1] not in result.members.index
    assert result.min_spend == pytest.approx(spend.sum(axis=1).median() * 0.075, rel=0.01)


def test_more_than_twelve_products_keep_the_eleven_largest():
    spend, days = three_kinds()
    for i in range(15):  # 15 small extra products
        spend[f"Item {i:02d}"] = 1.0 + i
    result = find_groups(spend, days)
    assert len(result.product_groups) == MAX_PRODUCT_GROUPS
    assert result.product_groups[-1] == EVERYTHING_ELSE
    assert result.product_groups[:4] == ["Bread", "Apples", "Dates", "Cheese"] or set(result.product_groups[:4]) == {
        "Apples",
        "Bread",
        "Cheese",
        "Dates",
    }
    assert "Many product values" in [c.title for c in result.caveats]


def test_too_few_customers_or_one_product_gives_no_groups():
    spend, days = three_kinds(per_kind=8)
    few = find_groups(spend, days)
    assert few.k is None and "Too few customers to group" in [c.title for c in few.caveats]
    one = find_groups(spend[["Apples"]], days)
    assert one.k is None and "Only one product group" in [c.title for c in one.caveats]


def test_choose_k_takes_the_best_silhouette_that_survives_resampling():
    evidence = pd.DataFrame(
        {
            "silhouette": [0.20, 0.30, 0.25],
            "stability_typical": [0.95, 0.90, 0.97],
            "stability_worst": [0.90, 0.70, 0.85],
        },
        index=[2, 3, 4],
    )
    assert choose_k(evidence) == 4  # 3 has the best silhouette but is not stable
    unstable = evidence.assign(stability_worst=0.5)
    assert choose_k(unstable) == 4  # none survive: the most stable


def test_a_lean_must_be_relative_and_material():
    mix = pd.DataFrame(
        {"Big": [0.50, 0.40, 0.45], "Tiny": [0.02, 0.005, 0.01], "Mid": [0.48, 0.595, 0.54]},
        index=[0, 1, "All customers"],
    )
    names = _names(mix)
    # Tiny doubles in group 0 (2% against 1%) but is only 1 point above: not a lean.
    assert names[0] == "Broad-range buyers (1)"
    assert names[1] == "Broad-range buyers (2)"  # Mid is 1.1 times: not a lean; two broad groups are numbered


def test_spend_by_product_from_a_file():
    table = pd.DataFrame(
        {
            "C": ["A", "A", "A", "B", ""],
            "D": ["2025-01-02", "2025-01-02", "2025-01-09", "2025-01-02", "2025-01-02"],
            "P": ["Gin", "Rum", "", "Gin", "Gin"],
            "M": ["10", "5", "(20)", "7", "1"],
        }
    ).astype(str)
    spend, days, no_product = spend_by_product(table, {"customer": "C", "date": "D", "amount": "M", "product": "P"})
    assert spend.loc["A"].to_dict() == {"Gin": 10.0, "Rum": 5.0}
    assert days.to_dict() == {"A": 1, "B": 1}  # A's second day nets below zero: not an order
    assert no_product == 1


def test_iowa_gives_notebook_04s_groups():
    """On the full Iowa year the written rules choose 3 groups, as notebook 04 did by weighing the evidence,
    and place at least 99% of stores as the notebook did (Development Guide Step 36)."""
    category = pd.read_csv(ROOT / "data" / "processed" / "iowa-store-category.csv.gz", dtype={"store_no": str})
    day = pd.read_csv(ROOT / "data" / "processed" / "iowa-store-day.csv.gz", dtype={"store_no": str})
    stores = pd.read_csv(ROOT / "data" / "processed" / "iowa-stores.csv", dtype={"store_no": str}).set_index("store_no")
    spend = category.assign(family=category["category_name"].map(spirit_family)).pivot_table(
        index="store_no", columns="family", values="dollars", aggfunc="sum", fill_value=0.0
    )
    result = find_groups(spend, day[day["dollars"] > 0].groupby("store_no").size())
    assert result.k == 3
    assert result.groups["customers"].to_dict() == {
        "Leans to Whiskey liqueur": 1067,
        "Broad-range buyers": 799,
        "Leans to Tequila and Brandy": 217,
    }
    notebook = build_groups(category, stores)["table"]
    common = notebook.index.intersection(result.members.index)
    assert len(common) >= 2080
    share, mapping = agreement(notebook.loc[common, "group"].to_numpy(), result.members.loc[common, "group"].to_numpy())
    assert share >= 0.99
    assert mapping == {
        "Leans to Whiskey liqueur": "Whiskey-liqueur buyers",
        "Broad-range buyers": "Broad-range buyers",
        "Leans to Tequila and Brandy": "Tequila-and-brandy buyers",
    }
    assert result.border == 242  # notebook 05: 242 border stores


# ---------- the page ----------


def upload_form(client, data: bytes) -> dict:
    page = client.post("/upload", files={"file": ("sales.csv", data, "text/csv")}).text
    values = {"token": re.search(r'name="token" value="([^"]+)"', page).group(1)}
    for box in re.finditer(r'<select id="(\w+)"[^>]*>(.*?)</select>', page, re.S):
        option = re.search(r'<option value="([^"]*)" selected', box.group(2))
        values[box.group(1)] = option.group(1) if option else ""
    return values


def sales_file() -> bytes:
    spend, _ = three_kinds()
    rows = []
    for customer, row in spend.iterrows():
        for week in range(20):
            day = (pd.Timestamp("2025-01-03") + pd.Timedelta(days=7 * week)).strftime("%Y-%m-%d")
            rows += [(customer, day, product, f"{value / 20:.2f}") for product, value in row.items()]
    return pd.DataFrame(rows, columns=["Customer", "Invoice Date", "Category", "Amount"]).to_csv(index=False).encode()


@pytest.fixture
def client():
    return TestClient(create_app(S.Settings()))


def test_the_page_shows_the_groups(client):
    form = upload_form(client, sales_file())
    assert form["product"] == "Category"
    check = client.post("/check", data=form).text
    assert 'action="/alike"' in check and "Who buys alike?" in check
    page = client.post("/alike", data=form)
    assert page.status_code == 200
    assert page.headers["cache-control"] == "no-store" and page.headers["x-robots-tag"].startswith("noindex")
    html = page.text
    for name in ("Leans to Apples", "Leans to Bread", "Leans to Cheese and Dates"):
        assert f"<h2>{name} (40)</h2>" in html
    assert "3 (chosen)" in html and "A second method agrees on 100%" in html
    assert "Back to the file check" in html


def test_without_a_product_column_the_answer_is_switched_off(client):
    form = {**upload_form(client, sales_file()), "product": ""}
    check = client.post("/check", data=form).text
    button = check.split('action="/alike"')[1].split("</form>")[0]
    assert "disabled" in button and "Needs a product" in button
    page = client.post("/alike", data=form)
    assert page.status_code == 422 and "needs a product" in page.text


def test_the_alike_page_refuses_what_the_others_refuse(client):
    form = upload_form(client, sales_file())
    assert client.post("/alike", data={**form, "token": "gone"}).status_code == 410
    assert client.get("/alike").status_code == 405
    assert client.post("/alike", files={"file": ("x.csv", b"x" * 100_000, "text/csv")}).status_code == 400


def test_a_grouping_with_a_tiny_group_is_not_chosen():
    """A group of one or two customers is an outlier, not a group: the rule skips groupings that make one."""
    evidence = pd.DataFrame(
        {
            "silhouette": [0.20, 0.21, 0.22],
            "stability_typical": [0.80, 0.84, 0.90],
            "stability_worst": [0.50, 0.60, 0.70],
            "smallest_group": [40, 30, 1],
        },
        index=[3, 4, 5],
    )
    assert choose_k(evidence) == 5  # with no size floor the most stable wins, even with a group of one
    assert choose_k(evidence, min_size=6) == 4  # with the floor, the most stable of the rest
    assert choose_k(evidence.assign(smallest_group=1), min_size=6) == 5  # none qualify: fall back to all
    assert min_group_size(278) == 6 and min_group_size(2083) == 42 and min_group_size(100) == 5


def test_the_sample_page_shows_the_independently_checked_groups(client):
    """On the rebuilt sample (300 stores, 12 product groups) the page finds Iowa's three kinds of store.
    The sizes were worked out again with plain pandas and scikit-learn (Development Guide Step 37)."""
    match = client.post("/demo", data={"sample": "iowa"}).text
    form = {"token": re.search(r'name="token" value="([^"]+)"', match).group(1)}
    for box in re.finditer(r'<select id="(\w+)"[^>]*>(.*?)</select>', match, re.S):
        option = re.search(r'<option value="([^"]*)" selected', box.group(2))
        form[box.group(1)] = option.group(1) if option else ""
    assert form["product"] == "Product Group"
    html = client.post("/alike", data=form).text
    for heading in (
        "Leans to Whiskey liqueur (133)",
        "Leans to American whiskey (103)",
        "Leans to Tequila and Brandy (42)",
    ):
        assert f"<h2>{heading}</h2>" in html
    assert "278" in html and "5,376" in html  # customers grouped, and the spend floor
    assert "3 (chosen)" in html and "smaller than 6 customers" in html
    assert "The grouping is not stable" in html  # 300 stores are too few for a stable grouping, and it says so
