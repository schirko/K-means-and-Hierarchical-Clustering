"""Tests for segmentation.iowa_groups."""

from pathlib import Path

import pandas as pd
import pytest

from segmentation.iowa_groups import (
    BROAD_RANGE,
    GROUP_ORDER,
    TEQUILA_BRANDY,
    WHISKEY_LIQUEUR,
    build_groups,
    name_groups,
)
from segmentation.labels import FAMILY_NAMES

PROCESSED = Path(__file__).resolve().parent.parent / "data" / "processed"


def test_name_groups_uses_what_each_group_buys():
    shares = pd.DataFrame(0.0, index=list("abcdef"), columns=FAMILY_NAMES)
    shares.loc[["a", "b"], "Whiskey liqueur"] = 0.6
    shares.loc[["c", "d"], "Tequila"] = 0.7
    shares.loc[["e", "f"], "American whiskey"] = 0.5
    groups = pd.Series([7, 7, 3, 3, 5, 5], index=shares.index)
    assert name_groups(shares, groups) == {7: WHISKEY_LIQUEUR, 3: TEQUILA_BRANDY, 5: BROAD_RANGE}


@pytest.mark.skipif(not (PROCESSED / "iowa-stores.csv").exists(), reason="Iowa tables not built")
def test_build_groups_reproduces_notebook_4():
    store_category = pd.read_csv(PROCESSED / "iowa-store-category.csv.gz", dtype={"store_no": str})
    stores = pd.read_csv(
        PROCESSED / "iowa-stores.csv", dtype={"store_no": str, "store_zip_code": str}, keep_default_na=False
    ).set_index("store_no")
    built = build_groups(store_category, stores)
    sizes = built["table"]["group"].value_counts().reindex(GROUP_ORDER)
    assert list(sizes) == [1075, 793, 217]
    assert list(built["centres"].index) == GROUP_ORDER
    assert built["table"]["margin"].between(0, 1).all()
