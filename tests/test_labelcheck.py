"""Tests for segmentation.labelcheck and the border margin."""

import numpy as np
import pandas as pd
import pytest

from segmentation.labelcheck import check_labels, expected_groups
from segmentation.mix import border_margin, group_centres


def example():
    # 10 shops: 9 buy like group A, 1 like B.  5 cafes: 3 in A, 2 in B.  2 depots: both B.
    label = pd.Series(["shop"] * 10 + ["cafe"] * 5 + ["depot"] * 2, index=[f"c{i}" for i in range(17)])
    group = pd.Series(["A"] * 9 + ["B"] + ["A"] * 3 + ["B"] * 2 + ["B"] * 2, index=label.index)
    return label, group


def test_expected_groups_needs_a_clear_majority():
    label, group = example()
    table = expected_groups(label, group, min_share=0.8)
    assert table.loc["shop", "expected"] == "A"            # 9 of 10
    assert table.loc["shop", "share"] == pytest.approx(0.9)
    assert table.loc["depot", "expected"] == "B"           # 2 of 2
    assert pd.isna(table.loc["cafe", "expected"])          # 3 of 5 is not clear enough
    assert table.loc["cafe", "most_common_group"] == "A"
    assert table.loc["cafe", "customers"] == 5


def test_check_labels_verdicts():
    label, group = example()
    table = check_labels(label, group)
    assert table.loc["c0", "verdict"] == "Fits"
    assert table.loc["c9", "verdict"] == "Does not fit"    # the one shop in group B
    assert table.loc["c12", "verdict"] == "Not judged"     # a cafe
    assert table["verdict"].value_counts().to_dict() == {"Fits": 11, "Not judged": 5, "Does not fit": 1}


def test_check_labels_marks_border_customers_as_not_firm():
    label, group = example()
    margin = pd.Series(0.5, index=label.index)
    margin["c9"] = 0.02
    table = check_labels(label, group, margin=margin, border_below=0.10)
    assert not table.loc["c9", "firm"]
    assert table.loc["c0", "firm"]


def test_border_margin_by_hand():
    scaled = pd.DataFrame({"x": [0.0, 10.0, 5.0, 1.0]}, index=["left", "right", "middle", "near_left"])
    centres = pd.DataFrame({"x": [0.0, 10.0]}, index=["L", "R"])
    table = border_margin(scaled, centres)
    assert table.loc["near_left", "group"] == "L"
    assert table.loc["near_left", "runner_up"] == "R"
    assert table.loc["near_left", "margin"] == pytest.approx(1 - 1 / 9)
    assert table.loc["middle", "margin"] == pytest.approx(0.0)      # exactly on the border
    assert table.loc["left", "margin"] == pytest.approx(1.0)        # exactly on its centre


def test_border_margin_agrees_with_group_centres():
    scaled = pd.DataFrame({"x": [0.0, 0.2, 5.0, 5.2], "y": [0.0, 0.1, 5.0, 4.9]}, index=list("abcd"))
    centres = group_centres(scaled, ["low", "low", "high", "high"])
    table = border_margin(scaled, centres)
    assert list(table["group"]) == ["low", "low", "high", "high"]
    assert (table["margin"] > 0.9).all()
