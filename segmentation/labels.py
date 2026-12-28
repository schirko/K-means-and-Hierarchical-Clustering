"""Put customers into broad types, and products into families, by name.

Two look-ups used in Phase 2:

  store_type      a broad kind of business, worked out from the store's name
  spirit_family   one of eleven families for the 48 category names

The store type is a rough label.  It reads words in a name, so it will be
wrong for some stores and cannot place a store whose name gives nothing
away.  It is never fed to a clustering method.  Its job is to be an
outside check: if groups found from buying habits line up with it, the
groups reflect something real.
"""

import re

import pandas as pd

BIG_BOX = "Big-box store"
PHARMACY = "Pharmacy"
LIQUOR = "Liquor store"
CONVENIENCE = "Convenience store"
TOBACCO = "Tobacco shop"
GROCERY = "Grocery store"
OTHER = "Other or unknown"
STORE_TYPES = [CONVENIENCE, GROCERY, LIQUOR, BIG_BOX, PHARMACY, TOBACCO, OTHER]

# Checked in this order; the first rule whose pattern appears in the name wins.
# Order matters: "PIT STOP LIQUORS" is a liquor store, "WAL-MART" is not a mart.
_STORE_RULES = [
    (BIG_BOX, r"WAL-?MART|SAM'?S CLUB|COSTCO|\bTARGET\b"),
    (PHARMACY, r"WALGREENS|\bCVS\b|PHARMACY|DRUG"),
    (LIQUOR, r"LIQUOR|SPIRITS|\bWINES?\b|BEVERAGE|BOTTLE|CELLAR|DISTILL"),
    (TOBACCO, r"TOBACCO|SMOKE|SMOKIN|CIGAR|VAPOR"),
    (
        CONVENIENCE,
        r"CASEY'?S|KWIK|QUIK|QUICK|MAVERIK|KUM ?& ?GO|YESWAY|CIRCLE K|BREW OIL|^BREW\b|FAST (AND|&) FRESH"
        r"|C[- ]STORE|\bGAS\b|\bBP\b|\bOIL\b|PETRO|FUEL|MART\b|\bSTOP\b|TRAVEL|TRUCK|EXPRESS|SPEEDEE|PUMP",
    ),
    (GROCERY, r"FAREWAY|HY-?VEE|FOODS?\b|GROCER|MARKET|DOLLAR FRESH|SUPERVALU"),
]
_STORE_PATTERNS = [(label, re.compile(pattern)) for label, pattern in _STORE_RULES]


def store_type(name):
    """Return a broad type of business for one store name."""
    text = str(name).upper()
    for label, pattern in _STORE_PATTERNS:
        if pattern.search(text):
            return label
    return OTHER


def store_types(names):
    """Return the type for each name in a pandas Series."""
    return pd.Series([store_type(n) for n in names], index=names.index, name="store_type")


FAMILIES = {
    "Vodka": ["AMERICAN VODKAS", "IMPORTED VODKAS", "AMERICAN FLAVORED VODKA", "IMPORTED FLAVORED VODKA"],
    "American whiskey": [
        "STRAIGHT BOURBON WHISKIES",
        "TENNESSEE WHISKIES",
        "BLENDED WHISKIES",
        "STRAIGHT RYE WHISKIES",
        "SINGLE BARREL BOURBON WHISKIES",
        "BOTTLED IN BOND BOURBON",
        "CORN WHISKIES",
    ],
    "Canadian whisky": ["CANADIAN WHISKIES"],
    "Scotch and Irish": ["IRISH WHISKIES", "SCOTCH WHISKIES", "SINGLE MALT SCOTCH"],
    "Tequila": ["100% AGAVE TEQUILA", "MIXTO TEQUILA", "MEZCAL"],
    "Rum": ["SPICED RUM", "FLAVORED RUM", "WHITE RUM", "AGED DARK RUM", "GOLD RUM"],
    "Whiskey liqueur": ["WHISKEY LIQUEUR"],
    "Liqueurs and schnapps": [
        "AMERICAN SCHNAPPS",
        "IMPORTED SCHNAPPS",
        "CREAM LIQUEURS",
        "COFFEE LIQUEURS",
        "TRIPLE SEC",
        "IMPORTED CORDIALS & LIQUEUR",
        "IMPORTED CORDIALS & LIQUEURS",
        "AMERICAN CORDIALS & LIQUEUR",
        "AMERICAN CORDIALS & LIQUEURS",
    ],
    "Gin": ["IMPORTED DRY GINS", "AMERICAN DRY GINS", "FLAVORED GIN", "AMERICAN SLOE GINS"],
    "Brandy": ["IMPORTED BRANDIES", "AMERICAN BRANDIES"],
    "Ready-to-drink cocktails": ["COCKTAILS/RTD"],
}
OTHER_FAMILY = "Other"
FAMILY_NAMES = list(FAMILIES) + [OTHER_FAMILY]
_FAMILY_OF = {category: family for family, categories in FAMILIES.items() for category in categories}


def spirit_family(category_name):
    """Return the family for one category name; anything unlisted is 'Other'."""
    return _FAMILY_OF.get(str(category_name).strip().upper(), OTHER_FAMILY)
