"""Load the UCI Wholesale Customers dataset.

Source: https://archive.ics.uci.edu/dataset/292/wholesale+customers
Licence: CC BY 4.0 (credit required; see README.md).
"""

from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

WHOLESALE_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/"
    "00292/Wholesale%20customers%20data.csv"
)

# data/raw/ sits beside the segmentation/ package folder.
# Figures UCI publishes for this dataset, used to confirm a file is the real one.
EXPECTED_ROWS = 440
EXPECTED_COLUMNS = [
    "Channel",
    "Region",
    "Fresh",
    "Milk",
    "Grocery",
    "Frozen",
    "Detergents_Paper",
    "Delicassen",
]
EXPECTED_MIN_MAX = {
    "Fresh": (3, 112151),
    "Milk": (55, 73498),
    "Grocery": (3, 92780),
    "Frozen": (25, 60869),
    "Detergents_Paper": (3, 40827),
    "Delicassen": (3, 47943),
}
EXPECTED_CHANNEL_COUNTS = {1: 298, 2: 142}  # 1 = hotel/restaurant/cafe, 2 = retail
EXPECTED_REGION_COUNTS = {1: 77, 2: 47, 3: 316}  # 1 = Lisbon, 2 = Porto, 3 = other

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "wholesale-customers.csv"


def load_wholesale(path=None, download=True):
    """Return the wholesale customers table as a DataFrame.

    Reads the CSV at ``path`` (default: data/raw/wholesale-customers.csv).
    If the file is not there and ``download`` is True, it is fetched from
    UCI once and saved, so later runs work offline.
    """
    path = Path(path) if path is not None else DEFAULT_PATH

    if not path.exists():
        if not download:
            raise FileNotFoundError(f"Data file not found: {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        urlretrieve(WHOLESALE_URL, path)

    return pd.read_csv(path)


def validate_wholesale(df):
    """Check a table against the figures UCI publishes for this dataset.

    Returns a list of problems in plain words.  An empty list means the
    table matches: right columns, 440 rows, the published smallest and
    largest value in every spend column, and the published customer
    counts by channel and region.
    """
    problems = []

    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        return [f"Missing columns: {missing}"]

    if len(df) != EXPECTED_ROWS:
        problems.append(f"Expected {EXPECTED_ROWS} rows, found {len(df)}")

    for col, (low, high) in EXPECTED_MIN_MAX.items():
        found = (int(df[col].min()), int(df[col].max()))
        if found != (low, high):
            problems.append(f"{col}: expected min/max {(low, high)}, found {found}")

    for col, expected in (("Channel", EXPECTED_CHANNEL_COUNTS), ("Region", EXPECTED_REGION_COUNTS)):
        found = {int(k): int(v) for k, v in df[col].value_counts().items()}
        if found != expected:
            problems.append(f"{col}: expected counts {expected}, found {found}")

    return problems
