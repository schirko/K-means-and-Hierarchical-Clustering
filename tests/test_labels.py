"""Tests for segmentation.labels."""

import pandas as pd
import pytest

from segmentation.labels import (
    BIG_BOX,
    CONVENIENCE,
    FAMILIES,
    FAMILY_NAMES,
    GROCERY,
    LIQUOR,
    OTHER,
    OTHER_FAMILY,
    PHARMACY,
    TOBACCO,
    spirit_family,
    store_type,
    store_types,
)


@pytest.mark.parametrize(
    "name, expected",
    [
        ("CASEY'S GENERAL STORE #2420 / DUBUQUE", CONVENIENCE),
        ("KUM & GO #22", CONVENIENCE),
        ("KWIK STAR #537", CONVENIENCE),
        ("DOWNTOWN GAS AND GROCERY / DUBUQUE", CONVENIENCE),  # gas outranks grocery
        ("HY-VEE GAS #1", CONVENIENCE),
        ("HY-VEE FOOD STORE #2 / AMES", GROCERY),
        ("FAREWAY STORES #166/ ANAMOSA", GROCERY),
        ("JEFF'S MARKET", GROCERY),
        ("WAL-MART 0647 / BETTENDORF", BIG_BOX),  # not a "mart"
        ("SAM'S CLUB 6344 / WINDSOR HEIGHTS", BIG_BOX),
        ("COSTCO WHOLESALE #788", BIG_BOX),
        ("WALGREENS #05042", PHARMACY),
        ("HY-VEE DRUGSTORE", PHARMACY),  # drug outranks Hy-Vee
        ("CENTRAL CITY LIQUOR, INC.", LIQUOR),
        ("HY-VEE WINE AND SPIRITS / BETTENDORF", LIQUOR),  # spirits outranks Hy-Vee
        ("PIT STOP LIQUORS / NEWTON", LIQUOR),  # liquor outranks stop
        ("KWIK SPIRITS #537 / IOWA CITY", LIQUOR),
        ("UPTOWN LIQUOR & TOBACCO / CEDAR RAPIDS", LIQUOR),  # liquor outranks tobacco
        ("HAWKEYE SMOKE SHOP / FAIRFIELD", TOBACCO),
        ("TOBACCO OUTLET PLUS #507 - URBANDALE", TOBACCO),
        ("THE BOONEDOCKS", OTHER),
        ("", OTHER),
    ],
)
def test_store_type(name, expected):
    assert store_type(name) == expected


def test_store_type_ignores_letter_case():
    assert store_type("corner liquor") == LIQUOR


def test_store_types_keeps_the_index():
    names = pd.Series({"4364": "CORNER LIQUOR", "010003": "KUM & GO #22"})
    out = store_types(names)
    assert out.to_dict() == {"4364": LIQUOR, "010003": CONVENIENCE}


@pytest.mark.parametrize(
    "category, expected",
    [
        ("AMERICAN VODKAS", "Vodka"),
        ("STRAIGHT BOURBON WHISKIES", "American whiskey"),
        ("CANADIAN WHISKIES", "Canadian whisky"),
        ("SINGLE MALT SCOTCH", "Scotch and Irish"),
        ("100% AGAVE TEQUILA", "Tequila"),
        ("WHISKEY LIQUEUR", "Whiskey liqueur"),
        ("IMPORTED CORDIALS & LIQUEUR", "Liqueurs and schnapps"),
        ("IMPORTED CORDIALS & LIQUEURS", "Liqueurs and schnapps"),  # both spellings occur in the data
        ("COCKTAILS/RTD", "Ready-to-drink cocktails"),
        ("TEMPORARY & SPECIALTY PACKAGES", OTHER_FAMILY),
        ("SOMETHING NEW NEXT YEAR", OTHER_FAMILY),
    ],
)
def test_spirit_family(category, expected):
    assert spirit_family(category) == expected


def test_no_category_is_listed_in_two_families():
    listed = [c for categories in FAMILIES.values() for c in categories]
    assert len(listed) == len(set(listed))
    assert len(FAMILY_NAMES) == 12
