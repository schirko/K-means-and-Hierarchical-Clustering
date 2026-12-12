"""Prepare customer spending data for clustering.

Clustering works on distance, so two things matter before any model runs:

1. Skew.  A few very large customers stretch the scale.  Taking the log of
   spend shrinks the gap between a big customer and a huge one.
2. Scale.  A column that runs to 100,000 would outweigh one that runs to
   1,000.  Standardizing gives every column a mean of 0 and a spread of 1.
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

# The six annual-spend columns in the UCI Wholesale Customers data.
SPEND_COLUMNS = [
    "Fresh",
    "Milk",
    "Grocery",
    "Frozen",
    "Detergents_Paper",
    "Delicassen",
]


def select_spend(df, columns=SPEND_COLUMNS):
    """Return only the spend columns, after checking they are usable.

    Label columns such as Channel and Region are left out: they are
    categories, not amounts, and should not feed a distance calculation.
    """
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing spend columns: {missing}")

    spend = df[list(columns)].copy()

    if spend.isna().any().any():
        raise ValueError("Spend columns contain missing values")
    if (spend < 0).any().any():
        raise ValueError("Spend columns contain negative values")

    return spend


def prepare_features(df, columns=SPEND_COLUMNS, log=True):
    """Return the spend columns ready for clustering.

    Steps: keep the spend columns, optionally take log(1 + spend), then
    standardize each column to mean 0 and standard deviation 1.

    Note: this uses the population standard deviation (divide by n), as
    scikit-learn does.  R's scale() divides by n - 1, so values differ
    very slightly from the college R version.
    """
    spend = select_spend(df, columns)

    constant = [c for c in spend.columns if spend[c].nunique() < 2]
    if constant:
        raise ValueError(f"Columns with a single value cannot be scaled: {constant}")

    values = np.log1p(spend) if log else spend.astype(float)
    scaled = StandardScaler().fit_transform(values)

    return pd.DataFrame(scaled, columns=spend.columns, index=spend.index)
