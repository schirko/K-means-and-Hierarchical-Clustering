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
