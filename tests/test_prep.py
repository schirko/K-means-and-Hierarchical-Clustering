"""Tests for segmentation.prep, using tiny tables that can be checked by hand."""

import numpy as np
import pandas as pd
import pytest

from segmentation.prep import SPEND_COLUMNS, prepare_features, select_spend


def small_table():
    """Three customers; every spend column holds 1, 3, 5 times a multiplier."""
    data = {"Channel": [1, 2, 1], "Region": [3, 3, 1]}
    for i, col in enumerate(SPEND_COLUMNS, start=1):
        data[col] = [1 * i, 3 * i, 5 * i]
    return pd.DataFrame(data)


def test_select_spend_drops_label_columns():
    spend = select_spend(small_table())
    assert list(spend.columns) == SPEND_COLUMNS


def test_select_spend_does_not_change_the_original():
    df = small_table()
    spend = select_spend(df)
    spend.iloc[0, 0] = 999
    assert df["Fresh"].iloc[0] == 1


def test_missing_column_is_reported():
    df = small_table().drop(columns=["Milk"])
    with pytest.raises(ValueError, match="Milk"):
        select_spend(df)


def test_missing_values_are_rejected():
    df = small_table().astype({"Fresh": float})
    df.loc[0, "Fresh"] = np.nan
    with pytest.raises(ValueError, match="missing"):
        select_spend(df)


def test_negative_spend_is_rejected():
    df = small_table()
    df.loc[0, "Fresh"] = -1
    with pytest.raises(ValueError, match="negative"):
        select_spend(df)


def test_scaling_gives_mean_zero_and_spread_one():
    out = prepare_features(small_table(), log=False)
    assert np.allclose(out.mean(), 0)
    assert np.allclose(out.std(ddof=0), 1)


def test_scaling_matches_hand_calculation():
    # Values 1, 3, 5: mean 3, population std = sqrt(8/3).
    out = prepare_features(small_table(), log=False)
    expected = np.array([-2, 0, 2]) / np.sqrt(8 / 3)
    assert np.allclose(out["Fresh"], expected)


def test_scaling_puts_all_columns_on_equal_footing():
    # Columns differ only by a multiplier, so after scaling they are identical.
    out = prepare_features(small_table(), log=False)
    assert np.allclose(out["Fresh"], out["Delicassen"])


def test_log_shrinks_the_gap_to_a_large_customer():
    df = small_table()
    df.loc[2, "Fresh"] = 5000  # one very large customer
    plain = prepare_features(df, log=False)["Fresh"]
    logged = prepare_features(df, log=True)["Fresh"]
    # Without the log, customers 0 and 1 look nearly identical next to the giant.
    assert abs(plain[1] - plain[0]) < 0.01
    assert abs(logged[1] - logged[0]) > 0.1


def test_log_matches_hand_calculation():
    df = small_table()
    out = prepare_features(df, log=True)
    logs = np.log1p(np.array([1, 3, 5]))
    expected = (logs - logs.mean()) / logs.std()
    assert np.allclose(out["Fresh"], expected)


def test_constant_column_is_rejected():
    df = small_table()
    df["Frozen"] = 7
    with pytest.raises(ValueError, match="Frozen"):
        prepare_features(df)


def test_row_labels_are_kept():
    df = small_table()
    df.index = ["a", "b", "c"]
    assert list(prepare_features(df).index) == ["a", "b", "c"]
