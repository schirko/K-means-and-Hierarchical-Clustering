"""Tests for segmentation.mix, on a few made-up stores."""

import numpy as np
import pandas as pd
import pytest

from segmentation.labels import FAMILY_NAMES
from segmentation.mix import buying_style, family_shares, group_centres, nearest_group, standardize


def row(store, month, category, dollars, bottles=10, liters=7.5):
    return {
        "store_no": store,
        "month": month,
        "category_name": category,
        "dollars": dollars,
        "bottles": bottles,
        "liters": liters,
    }


def purchases():
    return pd.DataFrame(
        [
            row("A", "2025-01", "AMERICAN VODKAS", 6000.0),
            row("A", "2025-02", "IMPORTED VODKAS", 2000.0),
            row("A", "2025-07", "100% AGAVE TEQUILA", 2000.0),
            row("B", "2025-01", "WHISKEY LIQUEUR", 9000.0, bottles=600, liters=30.0),
            row("B", "2025-07", "AMERICAN VODKAS", 1000.0, bottles=100, liters=75.0),
            row("B", "2025-07", "SCOTCH WHISKIES", -500.0),  # returned more than bought
            row("TINY", "2025-01", "AMERICAN VODKAS", 100.0),
        ]
    )


def test_family_shares_by_hand():
    shares = family_shares(purchases())
    assert list(shares.columns) == FAMILY_NAMES
    assert shares.loc["A", "Vodka"] == pytest.approx(0.8)  # 8,000 of 10,000
    assert shares.loc["A", "Tequila"] == pytest.approx(0.2)
    assert shares.loc["B", "Whiskey liqueur"] == pytest.approx(0.9)
    assert shares.loc["B", "Scotch and Irish"] == 0  # a net return counts as zero
    assert np.allclose(shares.sum(axis=1), 1.0)


def test_family_shares_leaves_out_small_customers():
    assert "TINY" not in family_shares(purchases()).index
    assert "TINY" in family_shares(purchases(), min_dollars=50).index


def test_family_shares_for_part_of_the_year():
    first_half = family_shares(purchases(), months=["2025-01", "2025-02"])
    assert first_half.loc["A", "Vodka"] == pytest.approx(1.0)  # the tequila came in July
    assert first_half.loc["B", "Whiskey liqueur"] == pytest.approx(1.0)


def test_buying_style_by_hand():
    style = buying_style(purchases())
    # B: 9,500 dollars net, 710 bottles, 112.5 liters.
    assert style.loc["B", "price_per_liter"] == pytest.approx(9500 / 112.5)
    assert style.loc["B", "liters_per_bottle"] == pytest.approx(112.5 / 710)


def test_standardize_and_reuse_of_the_scaler():
    table = pd.DataFrame({"x": [1.0, 3.0, 5.0], "y": [10.0, 20.0, 60.0]}, index=["a", "b", "c"])
    scaled, scaler = standardize(table)
    assert np.allclose(scaled.mean(), 0) and np.allclose(scaled.std(ddof=0), 1)
    assert list(scaled.index) == ["a", "b", "c"]
    # The middle value of x is its average, so it scales to 0 with the same scaler.
    assert scaler.transform(pd.DataFrame({"x": [3.0], "y": [30.0]}))[0, 0] == pytest.approx(0)


def test_nearest_group_places_points_with_the_closest_centre():
    scaled = pd.DataFrame({"x": [0.0, 0.2, 5.0, 5.2], "y": [0.0, 0.1, 5.0, 4.9]}, index=list("abcd"))
    centres = group_centres(scaled, ["low", "low", "high", "high"])
    assert centres.loc["low", "x"] == pytest.approx(0.1)
    newcomers = pd.DataFrame({"x": [1.0, 4.0], "y": [0.5, 4.5]}, index=["p", "q"])
    assert nearest_group(newcomers, centres).to_dict() == {"p": "low", "q": "high"}
    assert (nearest_group(scaled, centres) == ["low", "low", "high", "high"]).all()
