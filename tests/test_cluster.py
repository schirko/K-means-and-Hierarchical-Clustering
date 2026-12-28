"""Tests for segmentation.cluster, using made-up data where the answer is known."""

import numpy as np
import pandas as pd
import pytest

from segmentation.cluster import (
    agreement,
    choose_k_from_gap,
    fit_kmeans,
    gap_statistic,
    order_by_size,
    profile_groups,
    scan_k,
    stability,
)


def three_blobs(sizes=(60, 40, 20), seed=0):
    """Three tight, well-separated clumps of points in two dimensions."""
    rng = np.random.default_rng(seed)
    centres = [(0, 0), (10, 0), (0, 10)]
    points = [rng.normal(c, 0.5, size=(n, 2)) for c, n in zip(centres, sizes, strict=True)]
    truth = np.repeat([0, 1, 2], sizes)
    return np.vstack(points), truth


def test_order_by_size_puts_largest_group_first():
    labels = np.array([5, 5, 7, 7, 7, 9])
    assert list(order_by_size(labels)) == [1, 1, 0, 0, 0, 2]


def test_fit_kmeans_recovers_known_groups_largest_first():
    X, truth = three_blobs()
    labels = fit_kmeans(X, 3)
    assert list(np.bincount(labels)) == [60, 40, 20]
    assert agreement(truth, labels)[0] == 1.0


def test_fit_kmeans_accepts_a_dataframe():
    X, _ = three_blobs()
    labels = fit_kmeans(pd.DataFrame(X, columns=["a", "b"]), 3)
    assert len(labels) == 120


def test_scan_k_silhouette_peaks_at_the_true_number():
    X, _ = three_blobs()
    table = scan_k(X, ks=range(2, 7))
    assert table["silhouette"].idxmax() == 3
    assert list(table.index) == [2, 3, 4, 5, 6]


def test_scan_k_spread_always_falls_and_cuts_add_up():
    X, _ = three_blobs()
    table = scan_k(X, ks=range(2, 7))
    assert table["spread"].is_monotonic_decreasing
    total = ((X - X.mean(axis=0)) ** 2).sum()
    # The cuts from k=2 to k=6 account for exactly the spread removed.
    assert np.isclose(table["spread_cut"].sum(), (total - table["spread"].iloc[-1]) / total)


def test_scan_k_rejects_k_below_two():
    X, _ = three_blobs()
    with pytest.raises(ValueError):
        scan_k(X, ks=[1, 2])


def test_gap_statistic_picks_three_for_three_blobs():
    X, _ = three_blobs()
    table = gap_statistic(X, ks=range(1, 7), n_refs=10)
    assert choose_k_from_gap(table) == 3


def test_gap_statistic_picks_one_for_structureless_data():
    rng = np.random.default_rng(1)
    X = rng.uniform(0, 1, size=(200, 2))
    table = gap_statistic(X, ks=range(1, 5), n_refs=10)
    assert choose_k_from_gap(table) == 1


def test_choose_k_from_gap_hand_example():
    table = pd.DataFrame({"gap": [0.1, 0.5, 0.52, 0.4], "se": [0.05, 0.05, 0.05, 0.05]}, index=[1, 2, 3, 4])
    # k=1: 0.1 >= 0.5 - 0.05? no.  k=2: 0.5 >= 0.52 - 0.05? yes.
    assert choose_k_from_gap(table) == 2


def test_stability_is_high_for_clear_groups():
    X, _ = three_blobs()
    scores = stability(X, 3, n_boot=10)
    assert len(scores) == 10
    assert scores.min() > 0.99


def test_stability_is_lower_for_structureless_data():
    rng = np.random.default_rng(2)
    X = rng.normal(size=(200, 2))
    assert stability(X, 4, n_boot=10).mean() < 0.9


def test_agreement_ignores_how_groups_are_numbered():
    a = np.array([0, 0, 0, 1, 1, 2])
    b = np.array([2, 2, 2, 0, 0, 1])
    share, mapping = agreement(a, b)
    assert share == 1.0
    assert mapping == {2: 0, 0: 1, 1: 2}


def test_agreement_counts_mismatches():
    a = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    b = np.array([1, 1, 1, 0, 0, 0, 0, 0])
    assert agreement(a, b)[0] == 7 / 8


def test_profile_groups_hand_example():
    spend = pd.DataFrame({"Fresh": [10, 30, 100], "Milk": [1, 3, 50]})
    table = profile_groups(spend, [0, 0, 1], names={0: "Small", 1: "Big"})
    assert list(table.index) == ["Small", "Big"]
    assert table.loc["Small", "Customers"] == 2
    assert table.loc["Small", "Fresh"] == 20  # median of 10 and 30
    assert np.isclose(table.loc["Big", "Share of total spend (%)"], 150 / 194 * 100)
    assert np.isclose(table["Share of customers (%)"].sum(), 100)
