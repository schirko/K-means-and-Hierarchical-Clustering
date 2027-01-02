"""Question 4 for the web tool: where is each group of customers?

This joins a visitor's zip codes to the method built and tested in notebook 06
(``segmentation.geo``): each customer at the centre of their zip code, from the
Census Bureau's gazetteer file that ships with the tool, so no address leaves
the server; a map per group; a test of whether each group is gathered in
particular places more than chance would give; and a table by zip area.

The written rules:

  - each customer's zip code is the one on their latest dated line that has
    one; a 3- or 4-digit code is taken to have lost its leading zeros (a
    spreadsheet does this to New England codes) and is padded; anything after
    the first five digits (ZIP+4) is ignored;
  - "gathered" uses notebook 06's measure at 10 miles: of the customers within
    10 miles of a group's members, the share in the same group, against 999
    shuffles of the group labels. A group is gathered only when no more than 5
    shuffles in 1,000 reach the real figure (p <= 0.005). When the file has a
    label column, the test is repeated shuffling only among customers with the
    same label, so a pattern that only follows where each kind of business is
    found doesn't count;
  - the test runs on at most 3,000 customers (a fixed random draw), and drops
    to 199 shuffles when the customers have more than a million neighbour
    pairs, so a page stays within seconds; the page says when either happens;
  - a zip area is the first three digits of the zip code (the Postal Service's
    sectional centre, a region of a few counties). It stands in for a sales
    territory, which the file doesn't carry;
  - customers at risk are those overdue or gone quiet on "Who is slipping away".

Nothing here keeps or logs the data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html import escape

import numpy as np
import pandas as pd

from .alike import Alike
from .geo import miles_between
from .slipping import GONE_QUIET, OVERDUE, Caveat, Slipping

GATHER_MILES = 10.0
SHUFFLES = 999
FEWER_SHUFFLES = 199
MANY_PAIRS = 1_000_000
GATHERED_P = 0.005
TEST_MAX_CUSTOMERS = 3_000
MIN_PLACED = 30
SEED = 0
AT_RISK = (OVERDUE, GONE_QUIET)

GATHERED = "Gathered in particular places"
NOT_GATHERED = "Not more gathered than chance"
NO_NEIGHBOURS = "Too spread out to test"


@dataclass
class Places:
    customers: pd.DataFrame  # one row per customer judged: zip, zip_area, lat, lon, group, status, spend_12m
    gathering: pd.DataFrame | None  # one row per group (see gathering_table)
    areas: pd.DataFrame  # one row per zip area
    extent: tuple[float, float, float, float] | None  # lat_min, lat_max, lon_min, lon_max of the map
    no_zip: int = 0  # grouped customers with no zip code on any line
    unknown_zip: int = 0  # grouped customers whose zip code isn't a Census zip area
    outside_map: int = 0  # grouped customers placed far from the rest, left off the map
    changed_zip: int = 0
    tested: int = 0  # customers in the gathering test
    shuffles: int = 0
    by_label: bool = False
    caveats: list[Caveat] = field(default_factory=list)

    @property
    def grouped(self) -> pd.DataFrame:
        return self.customers[self.customers["group"].notna()]

    @property
    def placed(self) -> pd.DataFrame:
        g = self.grouped
        return g[g["lat"].notna()]


def clean_zip(values: pd.Series) -> pd.Series:
    """Five-digit zip codes as text: ZIP+4 and ".0" dropped, lost leading zeros put back; anything else is empty."""
    text = values.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    digits = text.str.extract(r"^(\d{3,5})(?:-\d{4})?$")[0]
    return digits.str.zfill(5)


def neighbour_pairs(lat, lon, miles: float = GATHER_MILES, chunk: int = 1_000) -> tuple[np.ndarray, np.ndarray]:
    """Every ordered pair (i, j), i != j, of points within ``miles`` of each other, worked out in chunks.

    The same pairs as ``geo._neighbour_mask`` without holding an n x n table in memory.
    """
    lat, lon = np.asarray(lat, dtype=float), np.asarray(lon, dtype=float)
    first, second = [], []
    for start in range(0, len(lat), chunk):
        stop = min(start + chunk, len(lat))
        near = miles_between(lat[start:stop, None], lon[start:stop, None], lat[None, :], lon[None, :]) <= miles
        i, j = np.nonzero(near)
        i = i + start
        keep = i != j
        first.append(i[keep])
        second.append(j[keep])
    return np.concatenate(first), np.concatenate(second)


def _same_share(first, second, codes, k):
    from_code = codes[first]
    total = np.bincount(from_code, minlength=k)
    same = np.bincount(from_code[from_code == codes[second]], minlength=k)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(total > 0, same / np.maximum(total, 1), np.nan), total


def gathering_test(first, second, group, within=None, shuffles: int = SHUFFLES, seed: int = SEED) -> pd.DataFrame:
    """Notebook 06's test (``geo.clustering_test``) on neighbour pairs instead of a full table.

    It draws the same shuffles from the same seed, so it gives the same figures; a test checks that.
    Returns, per group: observed, by_chance, p, and neighbours (how many neighbour links its members have).
    """
    labels = pd.Series(group).reset_index(drop=True).to_numpy()
    names = sorted(pd.unique(labels))
    codes = pd.Categorical(labels, categories=names).codes
    k = len(names)
    observed, total = _same_share(first, second, codes, k)
    if within is None:
        blocks = [np.arange(len(labels))]
    else:
        within = pd.Series(within).reset_index(drop=True)
        blocks = [idx.to_numpy() for _, idx in within.groupby(within).groups.items()]
    rng = np.random.default_rng(seed)
    results = np.empty((shuffles, k))
    for n in range(shuffles):
        shuffled = codes.copy()
        for block in blocks:
            shuffled[block] = codes[rng.permutation(block)]
        results[n] = _same_share(first, second, shuffled, k)[0]
    at_least = (results >= observed - 1e-12).sum(axis=0)
    return pd.DataFrame(
        {
            "observed": observed,
            "by_chance": np.nanmean(results, axis=0) if len(first) else np.full(k, np.nan),
            "p": (at_least + 1) / (shuffles + 1),
            "neighbours": total,
        },
        index=names,
    )


def _verdict(row) -> str:
    if row["neighbours"] == 0:
        return NO_NEIGHBOURS
    return GATHERED if row["p"] <= GATHERED_P else NOT_GATHERED


def _extent(lat: pd.Series, lon: pd.Series):
    """The box a customer must be inside to be drawn: the middle 96% of customers, widened by a quarter of its size
    on each side.

    A customer far outside that (a mistyped zip code in another state) would shrink everyone else to a dot,
    so it is left off the map and counted.
    """
    lo_lat, hi_lat = lat.quantile([0.02, 0.98])
    lo_lon, hi_lon = lon.quantile([0.02, 0.98])
    pad_lat = max((hi_lat - lo_lat) * 0.25, 0.1)
    pad_lon = max((hi_lon - lo_lon) * 0.25, 0.1)
    return lo_lat - pad_lat, hi_lat + pad_lat, lo_lon - pad_lon, hi_lon + pad_lon


def find_places(
    groups: Alike,
    slipping: Slipping,
    zips: pd.Series,
    centres: pd.DataFrame,
    labels: pd.Series | None = None,
    changed_zip: int = 0,
) -> Places:
    """Place every customer judged on "Who is slipping away", and test where each group is."""
    people = slipping.customers[["status", "spend_12m"]].copy()
    people["group"] = groups.members["group"].reindex(people.index)
    people["zip"] = clean_zip(zips.reindex(people.index).fillna(""))
    people["zip_area"] = people["zip"].str[:3]
    people["lat"] = people["zip"].map(centres["lat"])
    people["lon"] = people["zip"].map(centres["lon"])
    people = people[["zip", "zip_area", "lat", "lon", "group", "status", "spend_12m"]]

    grouped = people[people["group"].notna()]
    no_zip = int(grouped["zip"].isna().sum())
    unknown_zip = int((grouped["zip"].notna() & grouped["lat"].isna()).sum())
    placed = grouped[grouped["lat"].notna()]
    result = Places(people, None, _areas(people, groups), None, no_zip, unknown_zip, changed_zip=changed_zip)
    if placed.empty:
        result.caveats = _caveats(result)
        return result

    box = _extent(placed["lat"], placed["lon"])
    inside = placed["lat"].between(box[0], box[1]) & placed["lon"].between(box[2], box[3])
    result.outside_map = int((~inside).sum())
    # The map is drawn around the customers kept, with a small margin, so they fill the frame.
    lat, lon = placed.loc[inside, "lat"], placed.loc[inside, "lon"]
    m_lat, m_lon = max((lat.max() - lat.min()) * 0.03, 0.05), max((lon.max() - lon.min()) * 0.03, 0.05)
    result.extent = (lat.min() - m_lat, lat.max() + m_lat, lon.min() - m_lon, lon.max() + m_lon)

    if len(placed) >= MIN_PLACED and placed["group"].nunique() > 1:
        tested = placed.sample(TEST_MAX_CUSTOMERS, random_state=SEED) if len(placed) > TEST_MAX_CUSTOMERS else placed
        first, second = neighbour_pairs(tested["lat"], tested["lon"])
        shuffles = SHUFFLES if len(first) <= MANY_PAIRS else FEWER_SHUFFLES
        table = gathering_test(first, second, tested["group"], shuffles=shuffles)
        table["verdict"] = table.apply(_verdict, axis=1)
        table["customers"] = tested["group"].value_counts().reindex(table.index).fillna(0).astype(int)
        if labels is not None:
            label = labels.reindex(tested.index)
            if label.notna().all() and label.nunique() > 1:
                within = gathering_test(first, second, tested["group"], within=label, shuffles=shuffles)
                table["by_chance_same_label"] = within["by_chance"]
                table["p_same_label"] = within["p"]
                table["verdict_same_label"] = within.apply(_verdict, axis=1)
                result.by_label = True
        result.gathering = table.reindex([g for g in groups.groups.index if g in table.index])
        result.tested, result.shuffles = len(tested), shuffles
    result.caveats = _caveats(result)
    return result


def _areas(people: pd.DataFrame, groups: Alike) -> pd.DataFrame:
    """One row per zip area: customers, spend, the mix of groups among the grouped ones, and spend at risk."""
    known = people[people["zip"].notna()]
    if known.empty:
        return pd.DataFrame()
    risk = known["status"].isin(AT_RISK)
    areas = pd.DataFrame(
        {
            "customers": known.groupby("zip_area").size(),
            "spend_12m": known.groupby("zip_area")["spend_12m"].sum(),
            "at_risk": risk.groupby(known["zip_area"]).sum(),
            "spend_at_risk": known["spend_12m"].where(risk, 0.0).groupby(known["zip_area"]).sum(),
            "grouped": known["group"].notna().groupby(known["zip_area"]).sum(),
        }
    )
    mix = pd.crosstab(known["zip_area"], known["group"], normalize="index") if known["group"].notna().any() else None
    for name in groups.groups.index if groups.groups is not None else []:
        areas[name] = mix[name].reindex(areas.index).fillna(0.0) if mix is not None and name in mix else 0.0
    areas = areas.astype({"customers": int, "at_risk": int, "grouped": int})
    return areas.sort_values("spend_12m", ascending=False)


def _caveats(result: Places) -> list[Caveat]:
    caveats = []
    grouped = len(result.grouped)
    not_placed = result.no_zip + result.unknown_zip
    if grouped and not_placed / grouped > 0.10:
        caveats.append(
            Caveat(
                "Many customers could not be placed",
                f"{not_placed:,} of {grouped:,} grouped customers ({not_placed / grouped:.0%}) are not on the map: "
                f"{result.no_zip:,} have no zip code and {result.unknown_zip:,} have one that isn't a US zip code "
                "area (a post office box, a mistyped code, or an address outside the US).",
            )
        )
    if result.outside_map:
        caveats.append(
            Caveat(
                "Some customers are far from the rest",
                f"{result.outside_map:,} customers are placed far outside the area where nearly all the others are, "
                "so the map leaves them off to keep the rest readable. Check their zip codes; they still count in "
                "the tables.",
            )
        )
    if result.gathering is None and len(result.placed):
        caveats.append(
            Caveat(
                "Too few customers to test",
                f"Whether a group is gathered is only tested with at least {MIN_PLACED} placed customers in two or "
                "more groups.",
            )
        )
    if result.tested and result.tested < len(result.placed):
        caveats.append(
            Caveat(
                "The test used a sample",
                f"The gathering test used {result.tested:,} of the {len(result.placed):,} placed customers, drawn "
                "at random, to keep the page quick. The map and tables use them all.",
            )
        )
    if result.shuffles == FEWER_SHUFFLES:
        caveats.append(
            Caveat(
                "Fewer shuffles",
                f"The customers are so close together that the test used {FEWER_SHUFFLES} shuffles instead of "
                f"{SHUFFLES}. A group is still only called gathered when no more than 5 in 1,000 would match it.",
            )
        )
    if result.changed_zip:
        caveats.append(
            Caveat(
                "Some zip codes changed during the file",
                f"{result.changed_zip:,} customers carry more than one zip code. Each is placed by the zip code on "
                "their latest line.",
            )
        )
    return caveats


# ---------- the maps ----------


def group_map_svg(result: Places, group: str, width: int = 400) -> str:
    """One group on a map, as inline SVG: its customers in the accent colour, everyone else pale.

    One circle per zip code, sized by the number of customers there. No base map: the customers trace the
    region, as in notebook 06. Each circle has a hover title. No script, so it works under the strict CSP.
    """
    lat_min, lat_max, lon_min, lon_max = result.extent
    scale_x = np.cos(np.radians((lat_min + lat_max) / 2))  # keeps distances east-west and north-south alike
    span_x, span_y = (lon_max - lon_min) * scale_x, lat_max - lat_min
    pad = 8
    plot = width - 2 * pad
    height = int(min(max(plot * span_y / span_x, 160), 520)) + 2 * pad
    unit = min(plot / span_x, (height - 2 * pad) / span_y)
    off_x = pad + (plot - span_x * unit) / 2
    off_y = pad + (height - 2 * pad - span_y * unit) / 2

    def xy(lat, lon):
        return off_x + (lon - lon_min) * scale_x * unit, off_y + (lat_max - lat) * unit

    placed = result.placed
    inside = placed[placed["lat"].between(lat_min, lat_max) & placed["lon"].between(lon_min, lon_max)]
    mine = inside["group"] == group
    parts = [
        f'<svg class="map" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Map of {escape(group)}: {int(mine.sum()):,} customers, with all other customers shown pale">'
    ]
    for cls, part in (("others", inside[~mine]), ("mine", inside[mine])):
        points = part.groupby("zip").agg(lat=("lat", "first"), lon=("lon", "first"), n=("lat", "size"))
        for zip_code, p in points.sort_values("n", ascending=False).iterrows():
            x, y = xy(p.lat, p.lon)
            r = 2.5 + 1.6 * np.sqrt(p.n - 1) if cls == "mine" else 2.0
            who = "customer" if p.n == 1 else "customers"
            what = escape(group) if cls == "mine" else "in other groups"
            parts.append(
                f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}">'
                f"<title>Zip {zip_code}: {p.n:,} {who} {what}</title></circle>"
            )
    parts.append("</svg>")
    return "".join(parts)
