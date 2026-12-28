"""Putting customers on a map from their zip code.

The Census Bureau publishes the centre point of every ZIP Code Tabulation
Area in the United States. Joining on the zip code gives each customer a
position that is right to within a few miles, for any state, with no
geocoding service and no address leaving the user's computer.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

EARTH_RADIUS_MILES = 3958.8

BY_ZIP = "zip code"
BY_CITY = "city"
NOT_PLACED = "not placed"


def load_zip_centres(path) -> pd.DataFrame:
    """Read the Census ZCTA gazetteer file (zipped or not).

    Returns one row per zip code area, indexed by the 5-digit code as text,
    with ``lat``, ``lon`` and ``land_sq_miles``.
    """
    path = Path(path)
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            names = [n for n in archive.namelist() if n.lower().endswith(".txt")]
            if len(names) != 1:
                raise ValueError(f"expected one .txt file in {path.name}, found {len(names)}")
            raw = archive.read(names[0])
    else:
        raw = path.read_bytes()
    first_line = raw.split(b"\n", 1)[0]
    separator = "|" if b"|" in first_line else "\t"  # the Census changed from tabs to bars in 2025
    table = pd.read_csv(io.BytesIO(raw), sep=separator, dtype=str)
    table.columns = [c.strip() for c in table.columns]
    needed = {"GEOID", "INTPTLAT", "INTPTLONG", "ALAND_SQMI"}
    if not needed <= set(table.columns):
        raise ValueError(f"gazetteer file is missing columns: {sorted(needed - set(table.columns))}")
    centres = pd.DataFrame(
        {
            "lat": table["INTPTLAT"].astype(float).to_numpy(),
            "lon": table["INTPTLONG"].astype(float).to_numpy(),
            "land_sq_miles": table["ALAND_SQMI"].astype(float).to_numpy(),
        },
        index=table["GEOID"].str.strip().rename("zip_code"),
    )
    if not centres.index.is_unique:
        raise ValueError("gazetteer file lists a zip code more than once")
    if not (centres["lat"].between(-90, 90).all() and centres["lon"].between(-180, 180).all()):
        raise ValueError("gazetteer file has a latitude or longitude out of range")
    return centres


def place_customers(zip_code: pd.Series, city: pd.Series, centres: pd.DataFrame) -> pd.DataFrame:
    """Give each customer a latitude and longitude.

    First choice is the centre of the customer's zip code. Some zip codes are
    not areas (post office boxes, single buildings) or are mistyped; those
    customers get the average position of the other customers in the same
    city. ``placed_by`` records which was used, so nothing is hidden.
    """
    zip_code = zip_code.astype(str).str.strip().str[:5]
    out = pd.DataFrame(index=zip_code.index)
    out["lat"] = zip_code.map(centres["lat"])
    out["lon"] = zip_code.map(centres["lon"])
    out["placed_by"] = np.where(out["lat"].notna(), BY_ZIP, NOT_PLACED)

    city = city.astype(str).str.strip().str.upper()
    known = out["placed_by"] == BY_ZIP
    city_centre = out[known].groupby(city[known])[["lat", "lon"]].mean()
    fallback = ~known & city.isin(city_centre.index) & (city != "")
    if fallback.any():
        out.loc[fallback, "lat"] = city[fallback].map(city_centre["lat"]).astype(float)
        out.loc[fallback, "lon"] = city[fallback].map(city_centre["lon"]).astype(float)
        out.loc[fallback, "placed_by"] = BY_CITY
    return out


def miles_between(lat1, lon1, lat2, lon2):
    """Straight-line distance in miles between points (haversine formula)."""
    lat1, lon1, lat2, lon2 = (np.radians(np.asarray(v, dtype=float)) for v in (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_MILES * np.arcsin(np.sqrt(a))


def _neighbour_mask(lat: np.ndarray, lon: np.ndarray, miles: float) -> np.ndarray:
    distance = miles_between(lat[:, None], lon[:, None], lat[None, :], lon[None, :])
    mask = distance <= miles
    np.fill_diagonal(mask, False)
    return mask


def same_group_nearby(lat, lon, group, miles: float = 10.0) -> pd.Series:
    """For each group: of the customers near one of its members, the share in the same group.

    "Near" means within ``miles``. If a group were scattered at random, this
    share would equal the group's share of all customers.
    """
    lat, lon = np.asarray(lat, dtype=float), np.asarray(lon, dtype=float)
    group = pd.Series(group).reset_index(drop=True)
    mask = _neighbour_mask(lat, lon, miles)
    return _same_share(mask, group.to_numpy(), sorted(group.unique()))


def _same_share(mask: np.ndarray, labels: np.ndarray, names) -> pd.Series:
    neighbours = mask.sum(axis=1)
    shares = {}
    for name in names:
        member = labels == name
        same = (mask[member][:, member]).sum()
        total = neighbours[member].sum()
        shares[name] = same / total if total else np.nan
    return pd.Series(shares)


def clustering_test(
    lat, lon, group, within=None, miles: float = 10.0, shuffles: int = 999, seed: int = 0
) -> pd.DataFrame:
    """Is each group gathered in places more than chance would produce?

    The group labels are shuffled many times and the same-group-nearby share
    is recomputed each time. If ``within`` is given (for example the kind of
    business), labels are only shuffled among customers that share it, so a
    pattern that merely follows where each kind of business is found does not
    count as gathering.

    Returns, per group: the share observed, the average share from the
    shuffles, and ``p``: the share of shuffles (counting the real one) at
    least as high as observed.
    """
    lat, lon = np.asarray(lat, dtype=float), np.asarray(lon, dtype=float)
    labels = pd.Series(group).reset_index(drop=True).to_numpy()
    names = sorted(pd.unique(labels))
    mask = _neighbour_mask(lat, lon, miles)
    observed = _same_share(mask, labels, names)

    if within is None:
        blocks = [np.arange(len(labels))]
    else:
        within = pd.Series(within).reset_index(drop=True)
        blocks = [idx.to_numpy() for _, idx in within.groupby(within).groups.items()]
    rng = np.random.default_rng(seed)
    results = np.empty((shuffles, len(names)))
    for i in range(shuffles):
        shuffled = labels.copy()
        for block in blocks:
            shuffled[block] = labels[rng.permutation(block)]
        results[i] = _same_share(mask, shuffled, names).to_numpy()
    at_least = (results >= observed.to_numpy() - 1e-12).sum(axis=0)
    return pd.DataFrame(
        {
            "observed": observed,
            "by_chance": results.mean(axis=0),
            "p": (at_least + 1) / (shuffles + 1),
        }
    )
