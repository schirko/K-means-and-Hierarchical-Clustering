"""Tests for putting customers on a map (segmentation/geo.py)."""

import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from segmentation.geo import (BY_CITY, BY_ZIP, NOT_PLACED, clustering_test, load_zip_centres,
                              miles_between, place_customers, same_group_nearby)

GAZETTEER = Path(__file__).resolve().parents[1] / "data" / "raw" / "2025_Gaz_zcta_national.zip"

BARS = ("GEOID|GEOIDFQ|ALAND|AWATER|ALAND_SQMI|AWATER_SQMI|INTPTLAT|INTPTLONG\n"
        "50309|860Z200US50309|1|1|2.5|0.1|41.585|-93.621\n"
        "52240|860Z200US52240|1|1|30.0|0.5|41.654|-91.501\n")


def test_reads_a_bar_separated_file(tmp_path):
    path = tmp_path / "gaz.txt"
    path.write_text(BARS)
    centres = load_zip_centres(path)
    assert list(centres.index) == ["50309", "52240"]
    assert centres.loc["50309", "lat"] == pytest.approx(41.585)
    assert centres.loc["52240", "lon"] == pytest.approx(-91.501)
    assert centres.loc["52240", "land_sq_miles"] == pytest.approx(30.0)


def test_reads_the_older_tab_separated_layout_inside_a_zip(tmp_path):
    path = tmp_path / "gaz.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("gaz.txt", BARS.replace("|", "\t"))
    centres = load_zip_centres(path)
    assert centres.loc["50309", "lat"] == pytest.approx(41.585)


def test_keeps_leading_zeros_in_zip_codes(tmp_path):
    path = tmp_path / "gaz.txt"
    path.write_text(BARS + "00601|860Z200US00601|1|1|64.4|0.3|18.18|-66.75\n")
    assert "00601" in load_zip_centres(path).index


def test_rejects_a_file_without_the_needed_columns(tmp_path):
    path = tmp_path / "gaz.txt"
    path.write_text("GEOID|SOMETHING\n50309|1\n")
    with pytest.raises(ValueError, match="missing columns"):
        load_zip_centres(path)


def test_rejects_an_impossible_latitude(tmp_path):
    path = tmp_path / "gaz.txt"
    path.write_text(BARS + "99999|x|1|1|1.0|0.0|141.0|-93.0\n")
    with pytest.raises(ValueError, match="out of range"):
        load_zip_centres(path)


def _centres():
    return pd.DataFrame({"lat": [41.0, 41.2, 42.0], "lon": [-93.0, -93.2, -91.0],
                         "land_sq_miles": [10.0, 10.0, 10.0]}, index=["50001", "50002", "52001"])


def test_places_by_zip_then_by_city_and_says_which():
    zips = pd.Series(["50001", "50002", "59999", "58888", ""], index=list("abcde"))
    city = pd.Series(["Ames", "AMES", "ames ", "Nowhere", ""], index=list("abcde"))
    placed = place_customers(zips, city, _centres())
    assert list(placed["placed_by"]) == [BY_ZIP, BY_ZIP, BY_CITY, NOT_PLACED, NOT_PLACED]
    # the fallback is the average of the two customers placed in the same city
    assert placed.loc["c", "lat"] == pytest.approx(41.1)
    assert placed.loc["c", "lon"] == pytest.approx(-93.1)
    assert placed.loc[["d", "e"], "lat"].isna().all()


def test_a_blank_city_is_never_used_as_a_fallback():
    zips = pd.Series(["50001", "59999"])
    city = pd.Series(["", ""])
    placed = place_customers(zips, city, _centres())
    assert placed["placed_by"].tolist() == [BY_ZIP, NOT_PLACED]


def test_zip_plus_four_is_cut_to_five_digits():
    placed = place_customers(pd.Series(["50001-1234"]), pd.Series(["X"]), _centres())
    assert placed["placed_by"].iloc[0] == BY_ZIP


def test_distance_matches_known_values():
    # one degree of latitude is about 69.1 miles everywhere
    assert miles_between(41.0, -93.0, 42.0, -93.0) == pytest.approx(69.09, abs=0.05)
    assert miles_between(41.0, -93.0, 41.0, -93.0) == pytest.approx(0.0)
    # Des Moines to Cedar Rapids is a little over 100 miles in a straight line
    assert 95 < miles_between(41.5868, -93.6250, 41.9779, -91.6656) < 110


def test_same_group_nearby_worked_by_hand():
    # Two tight pairs far apart. Pair 1 is A, A. Pair 2 is A, B.
    lat = [41.0, 41.0, 43.0, 43.0]
    lon = [-93.0, -93.01, -93.0, -93.01]
    share = same_group_nearby(lat, lon, ["A", "A", "A", "B"], miles=5)
    # A members have 3 neighbours between them (1 + 1 + 1), 2 of them A
    assert share["A"] == pytest.approx(2 / 3)
    assert share["B"] == pytest.approx(0.0)


def _two_towns(seed=0):
    rng = np.random.default_rng(seed)
    lat = np.r_[41.0 + rng.normal(0, 0.01, 60), 43.0 + rng.normal(0, 0.01, 60)]
    lon = np.r_[-93.0 + rng.normal(0, 0.01, 60), -93.0 + rng.normal(0, 0.01, 60)]
    return lat, lon, rng


def test_clustering_test_finds_a_group_gathered_in_one_town():
    lat, lon, _ = _two_towns()
    group = ["A"] * 50 + ["B"] * 10 + ["B"] * 60          # A only in the first town
    result = clustering_test(lat, lon, group, miles=5, shuffles=199, seed=1)
    assert result.loc["A", "observed"] > result.loc["A", "by_chance"] + 0.2
    assert result.loc["A", "p"] == pytest.approx(1 / 200)


def test_clustering_test_does_not_cry_wolf_on_scattered_groups():
    lat, lon, rng = _two_towns()
    group = rng.choice(["A", "B"], size=120)
    result = clustering_test(lat, lon, group, miles=5, shuffles=199, seed=1)
    assert (result["p"] > 0.05).all()
    assert (result["observed"] - result["by_chance"]).abs().max() < 0.08


def test_shuffling_within_a_kind_removes_a_pattern_that_is_only_the_kind():
    lat, lon, _ = _two_towns()
    kind = ["shop"] * 60 + ["bar"] * 60                   # each town has one kind of business
    group = ["A"] * 60 + ["B"] * 60                       # and the group simply follows the kind
    plain = clustering_test(lat, lon, group, miles=5, shuffles=99, seed=1)
    held = clustering_test(lat, lon, group, within=kind, miles=5, shuffles=99, seed=1)
    assert plain.loc["A", "p"] == pytest.approx(0.01)
    assert held.loc["A", "p"] == pytest.approx(1.0)       # nothing left once the kind is held fixed


def test_clustering_test_is_repeatable():
    lat, lon, rng = _two_towns()
    group = rng.choice(["A", "B"], size=120)
    first = clustering_test(lat, lon, group, shuffles=50, seed=7)
    second = clustering_test(lat, lon, group, shuffles=50, seed=7)
    pd.testing.assert_frame_equal(first, second)


@pytest.mark.skipif(not GAZETTEER.exists(), reason="Census zip code file not downloaded")
def test_the_real_file_places_the_iowa_stores():
    centres = load_zip_centres(GAZETTEER)
    assert len(centres) > 30_000
    stores = pd.read_csv(GAZETTEER.parents[1] / "processed" / "iowa-stores.csv",
                         dtype={"store_no": str, "store_zip_code": str}, keep_default_na=False)
    placed = place_customers(stores["store_zip_code"], stores["store_city"], centres)
    counts = placed["placed_by"].value_counts()
    assert counts[BY_ZIP] == 2237 and counts[BY_CITY] == 5 and counts[NOT_PLACED] == 1
    on_map = placed[placed["placed_by"] != NOT_PLACED]
    assert on_map["lat"].between(40.3, 43.6).all() and on_map["lon"].between(-96.7, -90.1).all()
