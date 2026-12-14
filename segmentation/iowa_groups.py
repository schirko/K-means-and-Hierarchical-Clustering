"""The Iowa store groups from notebook 4, in one call.

Notebook 4 works through how the groups were chosen.  Later notebooks
need the same groups without repeating that work, and they must get
exactly the same ones.  This module holds the choices made there:

  - stores with at least 5,000 dollars of spend and 6 order days
  - spend as shares across the 12 families of spirits, standardized
  - k-means with 3 groups
  - groups named from what sets them apart
"""

import pandas as pd

from segmentation.cluster import fit_kmeans
from segmentation.mix import border_margin, family_shares, group_centres, standardize

WHISKEY_LIQUEUR = "Whiskey-liqueur buyers"
BROAD_RANGE = "Broad-range buyers"
TEQUILA_BRANDY = "Tequila-and-brandy buyers"
GROUP_ORDER = [WHISKEY_LIQUEUR, BROAD_RANGE, TEQUILA_BRANDY]

MIN_DOLLARS = 5000.0
MIN_ORDER_DAYS = 6


def name_groups(shares, groups):
    """Map k-means group numbers to names, from what each group buys.

    The group with the highest tequila share is the tequila-and-brandy
    group, the one with the highest whiskey-liqueur share is the
    whiskey-liqueur group, and the remaining one is the broad-range group.
    """
    mix = shares.groupby(groups).mean()
    tequila = mix["Tequila"].idxmax()
    liqueur = mix.drop(index=tequila)["Whiskey liqueur"].idxmax()
    broad = next(g for g in mix.index if g not in (tequila, liqueur))
    return {liqueur: WHISKEY_LIQUEUR, broad: BROAD_RANGE, tequila: TEQUILA_BRANDY}


def build_groups(store_category, stores):
    """Group the Iowa stores by what they buy.

    Returns a dict with:

      shares     each grouped store's share of spend by family
      prepared   the same, standardized
      scaler     the scaler, for putting other periods on the same scale
      centres    the three group centres, indexed by group name
      table      one row per grouped store: group, runner_up, margin
    """
    shares = family_shares(store_category, min_dollars=MIN_DOLLARS)
    shares = shares[shares.index.isin(stores.index[stores["order_days"] >= MIN_ORDER_DAYS])]
    prepared, scaler = standardize(shares)

    numbers = pd.Series(fit_kmeans(prepared, 3), index=prepared.index)
    names = numbers.map(name_groups(shares, numbers))
    centres = group_centres(prepared, names).reindex(GROUP_ORDER)

    table = border_margin(prepared, centres)
    return {"shares": shares, "prepared": prepared, "scaler": scaler, "centres": centres, "table": table}
