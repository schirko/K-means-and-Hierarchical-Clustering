"""What each customer buys: the make-up of their spend, ready for clustering.

Phase 1 clustered on how much each customer spent in each category.  That
mixes two things: what a customer buys and how big the customer is.  With
2,000 customers ranging from a few thousand dollars a year to millions,
size would swamp everything.  So here each customer's spend is turned
into shares that add up to 1, which describes the mix alone.  Size is
kept out of the clustering and looked at separately.
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from segmentation.labels import FAMILY_NAMES, spirit_family


def family_shares(store_category, min_dollars=5000.0, months=None):
    """Each customer's share of spend in each family of spirits.

    ``store_category`` has one row per customer, month and category name,
    with dollars.  Customers who spent less than ``min_dollars`` in total
    are left out: a mix worked out from a handful of bottles is noise.
    Pass ``months`` (for example ["2025-01", "2025-02"]) to use only part
    of the year.

    A category a customer returned more of than they bought counts as
    zero.  Each row of the result adds up to 1.
    """
    rows = store_category
    if months is not None:
        rows = rows[rows["month"].isin(months)]
    family = rows["category_name"].map(spirit_family)
    dollars = (
        rows.assign(family=family)
        .pivot_table(index="store_no", columns="family", values="dollars", aggfunc="sum", fill_value=0.0)
        .reindex(columns=FAMILY_NAMES, fill_value=0.0)
        .clip(lower=0.0)
    )
    total = dollars.sum(axis=1)
    dollars = dollars[total >= min_dollars]
    return dollars.div(dollars.sum(axis=1), axis=0)


def buying_style(store_category):
    """Two measures of how a customer buys, kept out of the clustering.

      price_per_liter     dollars per liter across everything bought
      liters_per_bottle   average bottle size

    They are used afterwards as an outside check on the groups.
    """
    totals = store_category.groupby("store_no")[["dollars", "bottles", "liters"]].sum()
    return pd.DataFrame(
        {
            "price_per_liter": totals["dollars"] / totals["liters"].where(totals["liters"] > 0),
            "liters_per_bottle": totals["liters"] / totals["bottles"].where(totals["bottles"] > 0),
        }
    )


def standardize(table):
    """Put every column on the same scale: average 0, spread 1.

    Returns (scaled table, scaler).  Keep the scaler to put other data,
    such as another period, on exactly the same scale.
    """
    scaler = StandardScaler().fit(table)
    scaled = pd.DataFrame(scaler.transform(table), index=table.index, columns=table.columns)
    return scaled, scaler


def group_centres(scaled, groups):
    """The centre of each group: the average of its members, column by column."""
    return scaled.groupby(np.asarray(groups)).mean()


def nearest_group(scaled, centres):
    """Place each row with the group whose centre is closest.

    This is the rule for putting a new customer, or the same customer in
    another period, into groups that already exist.
    """
    points = scaled[centres.columns].to_numpy()
    distance = np.linalg.norm(points[:, None, :] - centres.to_numpy()[None, :, :], axis=2)
    return pd.Series(centres.index.to_numpy()[distance.argmin(axis=1)], index=scaled.index)


def border_margin(scaled, centres):
    """How firmly each row sits in its group.

    For every row this finds the nearest group centre and the next
    nearest, and compares the two distances:

      group       the nearest group
      runner_up   the next nearest
      margin      1 - (distance to nearest / distance to runner-up)

    A margin near 0 means the row is about as close to a second group as
    to its own: it sits on the border and could go either way.  A margin
    near 1 means it is deep inside its group.
    """
    points = scaled[centres.columns].to_numpy()
    distance = np.linalg.norm(points[:, None, :] - centres.to_numpy()[None, :, :], axis=2)
    order = distance.argsort(axis=1)
    rows = np.arange(len(points))
    nearest, second = distance[rows, order[:, 0]], distance[rows, order[:, 1]]
    labels = centres.index.to_numpy()
    return pd.DataFrame(
        {
            "group": labels[order[:, 0]],
            "runner_up": labels[order[:, 1]],
            "margin": 1 - nearest / np.where(second > 0, second, np.nan),
        },
        index=scaled.index,
    )
