"""Question 1 for the web tool: which customers buy alike?

This joins a visitor's file to the method built and tested in notebook 04
(``segmentation.mix``, ``segmentation.cluster``): spend turned into shares
by product group, so size does not decide the groups; shares put on one
scale; k-means; a second method (Ward) as a cross-check; and the border
margin from notebook 05, with 0.10 as the line.

What notebook 04 decided by looking, this module decides by a written rule,
because nobody is looking when a visitor uploads a file:

  - which customers are judged: at least 6 order days and at least 7.5% of
    the median customer's spend (Iowa's 5,000 dollars was 7.4% of its median);
  - the product groups: the visitor's own column, the 11 largest kept and
    the rest put together, so a list of thousands of items cannot spread
    the shares too thin (notebook 04 gathered 48 names into 12 by hand);
  - how many groups: of 2 to 6, leaving out any grouping with a group smaller
    than 2% of the customers (or 5), the one with the best silhouette among
    those that survive resampling (worst 5% of redraws at 0.80 or better).
    On Iowa that rule picks 3, as notebook 04 did;
  - the names: from the product groups each group leans to, against the
    average customer (at least 1.3 times the average share and 5 points
    above it). On Iowa this gives notebook 04's three names in other words.

Nothing here keeps or logs the data.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import silhouette_score

from .cluster import agreement, fit_kmeans, order_by_size, stability
from .columns import parse_amounts, parse_dates
from .mix import border_margin, group_centres, standardize

MIN_ORDER_DAYS = 6
MIN_SPEND_OF_MEDIAN = 0.075
MAX_PRODUCT_GROUPS = 12  # the 11 largest plus "Everything else"
EVERYTHING_ELSE = "Everything else"
KS = range(2, 7)
STABLE_AT = 0.80  # worst 5% of resamples
BORDER_AT = 0.10  # notebook 05
LEAN_AT = 1.3  # a group "leans to" a product group at 1.3 times the average share or more
LEAN_POINTS = 0.05  # ... and at least 5 percentage points above it
MIN_CUSTOMERS = 30
MIN_GROUP_SHARE = 0.02  # no group smaller than 2% of the customers grouped ...
MIN_GROUP_SIZE = 5  # ... or 5 customers: one or two customers are outliers, not a group
WARD_SAMPLE = 3000  # Ward's memory grows with the square of the customers
RESAMPLES = 30  # notebook 04 used 100; 30 keeps a page under a few seconds


@dataclass
class Caveat:
    title: str
    detail: str


@dataclass
class Alike:
    product_groups: list[str]
    customers_judged: int
    customers_left_out: int
    spend_left_out_share: float
    min_spend: float
    k: int | None = None
    evidence: pd.DataFrame | None = None  # one row per k: silhouette, spread removed, stability
    groups: pd.DataFrame | None = None  # one row per group: name, customers, shares, typical spend
    mix: pd.DataFrame | None = None  # average share of each product group, per group and overall
    members: pd.DataFrame | None = None  # one row per judged customer: group, runner_up, margin, spend
    ward_agreement: float | None = None
    ward_customers: int = 0
    min_group: int = 0  # the smallest group size allowed when choosing k
    shares: pd.DataFrame | None = None  # each grouped customer's share of spend by product group
    border: int = 0
    caveats: list[Caveat] = field(default_factory=list)

    def members_of(self, name: str) -> pd.DataFrame:
        return self.members[self.members["group"] == name].sort_values("spend", ascending=False)

    def on_the_border(self) -> pd.DataFrame:
        return self.members[self.members["margin"] < BORDER_AT].sort_values("spend", ascending=False)


FIRMLY_AT = 0.30  # a border margin of 0.30 or more is "Firmly"; under BORDER_AT is "Could go either way"


def firmness(margin: float) -> str:
    """How firmly a customer sits in its group, in the words the page and the download use."""
    if margin < BORDER_AT:
        return "Could go either way"
    if margin < FIRMLY_AT:
        return "Leans this way"
    return "Firmly"


def spend_by_product(table: pd.DataFrame, mapping: dict[str, str | None]) -> tuple[pd.DataFrame, pd.Series, int]:
    """Each customer's spend by product group, and their number of order days.

    Returns (spend: customers x product groups, order_days, lines without a product group).
    Order days count days whose lines net above zero, as on the slipping-away page.
    """
    customer = table[mapping["customer"]].astype(str).str.strip()
    dates, _ = parse_dates(table[mapping["date"]])
    amounts = parse_amounts(table[mapping["amount"]])
    product = table[mapping["product"]].astype(str).str.strip()
    usable = (customer != "") & dates.notna() & amounts.notna()
    no_product = int((usable & (product == "")).sum())
    lines = pd.DataFrame({"customer": customer, "day": dates.dt.normalize(), "product": product, "dollars": amounts})[
        usable
    ]
    daily = lines.groupby(["customer", "day"])["dollars"].sum()
    order_days = (daily > 0).groupby(level="customer").sum()
    lines = lines[lines["product"] != ""].astype({"dollars": float})
    spend = lines.pivot_table(index="customer", columns="product", values="dollars", aggfunc="sum", fill_value=0.0)
    return spend, order_days, no_product


def _fold_small_groups(spend: pd.DataFrame) -> pd.DataFrame:
    if spend.shape[1] <= MAX_PRODUCT_GROUPS:
        return spend[spend.sum().sort_values(ascending=False).index]
    keep = spend.sum().sort_values(ascending=False).index[: MAX_PRODUCT_GROUPS - 1]
    folded = spend[keep].copy()
    folded[EVERYTHING_ELSE] = spend.drop(columns=keep).sum(axis=1)
    return folded


def _evidence(prepared: pd.DataFrame) -> pd.DataFrame:
    """Silhouette, spread removed, stability and the smallest group's size, for each k in KS."""
    values = prepared.to_numpy()
    total = ((values - values.mean(axis=0)) ** 2).sum()
    rows, previous = [], total
    for k in KS:
        model = KMeans(n_clusters=k, n_init=10, random_state=42).fit(values)
        scores = stability(values, k, n_boot=RESAMPLES, n_init=5)
        rows.append(
            {
                "k": k,
                "silhouette": silhouette_score(
                    values, model.labels_, sample_size=min(len(values), 5000), random_state=0
                ),
                "spread_removed": (previous - model.inertia_) / total,
                "stability_typical": float(np.median(scores)),
                "stability_worst": float(np.quantile(scores, 0.05)),
                "smallest_group": int(np.bincount(model.labels_).min()),
            }
        )
        previous = model.inertia_
    return pd.DataFrame(rows).set_index("k")


def min_group_size(customers: int) -> int:
    """The smallest group the page will show: 2% of the customers grouped, and never under 5."""
    return max(MIN_GROUP_SIZE, int(np.ceil(customers * MIN_GROUP_SHARE)))


def choose_k(evidence: pd.DataFrame, min_size: int = 0) -> int:
    """Of the groupings whose smallest group has ``min_size`` customers or more (all of them if none has):
    the best silhouette among those that survive resampling; if none do, the most stable."""
    sized = evidence[evidence["smallest_group"] >= min_size] if "smallest_group" in evidence else evidence
    if sized.empty:
        sized = evidence
    stable = sized[sized["stability_worst"] >= STABLE_AT]
    if len(stable):
        return int(stable["silhouette"].idxmax())
    return int(sized["stability_typical"].idxmax())


def _names(mix: pd.DataFrame) -> dict[int, str]:
    """Name each group from what sets it apart from the average customer.

    A group "leans to" a product group when its average share is both at least 1.3 times the average
    customer's and at least 5 percentage points above it: relative, so a big product does not name every
    group, and material, so a product with 1% of spend cannot name one. Up to two leans go in a name, the
    larger first. A group with no lean is "Broad-range buyers".
    """
    overall = mix.loc["All customers"]
    names = {}
    for group in mix.index.drop("All customers"):
        points = (mix.loc[group] - overall).drop(index=[EVERYTHING_ELSE], errors="ignore")
        lift = mix.loc[group].div(overall.where(overall > 0)).reindex(points.index)
        leans = points[(lift >= LEAN_AT) & (points >= LEAN_POINTS)].sort_values(ascending=False)
        names[group] = ("Leans to " + " and ".join(leans.index[:2])) if len(leans) else "Broad-range buyers"
    # Two groups with the same name are numbered, largest first.
    for name in set(names.values()):
        same = sorted(g for g, n in names.items() if n == name)
        if len(same) > 1:
            for i, g in enumerate(same, start=1):
                names[g] = f"{name} ({i})"
    return names


def find_groups(spend: pd.DataFrame, order_days: pd.Series) -> Alike:
    spend = _fold_small_groups(spend)
    total = spend.clip(lower=0).sum(axis=1)
    median = float(total[total > 0].median()) if (total > 0).any() else 0.0
    min_spend = median * MIN_SPEND_OF_MEDIAN
    days = order_days.reindex(spend.index).fillna(0)
    judged = spend[(total >= min_spend) & (total > 0) & (days >= MIN_ORDER_DAYS)]
    left_out = len(spend) - len(judged)
    all_spend = total.sum()
    result = Alike(
        list(spend.columns),
        len(judged),
        left_out,
        float(1 - total[judged.index].sum() / all_spend) if all_spend > 0 else 0.0,
        min_spend,
    )
    if spend.shape[1] < 2:
        result.caveats.append(
            Caveat(
                "Only one product group",
                "The product column holds a single value, so every "
                "customer buys the same mix. Choose a column with product groups or categories.",
            )
        )
        return result
    if len(judged) < MIN_CUSTOMERS:
        result.caveats.append(
            Caveat(
                "Too few customers to group",
                f"Only {len(judged)} customers have at least "
                f"{MIN_ORDER_DAYS} order days and enough spend to judge; grouping needs "
                f"{MIN_CUSTOMERS} or more.",
            )
        )
        return result

    shares = judged.clip(lower=0)
    shares = shares.div(shares.sum(axis=1), axis=0)
    result.shares = shares
    prepared, _ = standardize(shares)
    prepared = prepared.loc[:, prepared.std() > 0]

    result.evidence = _evidence(prepared)
    result.min_group = min_group_size(len(prepared))
    result.k = choose_k(result.evidence, result.min_group)
    numbers = pd.Series(order_by_size(fit_kmeans(prepared, result.k)), index=prepared.index)

    mix = shares.groupby(numbers).mean()
    mix.loc["All customers"] = shares.mean()
    names = _names(mix)
    mix = mix.rename(index=names)
    labels = numbers.map(names)
    centres = group_centres(prepared, labels)
    table = border_margin(prepared, centres)
    table["spend"] = total[table.index]
    # The member's group comes from k-means; the margin is measured against the k-means centres, so they agree.
    result.members = table
    result.border = int((table["margin"] < BORDER_AT).sum())
    result.mix = mix

    order = labels.value_counts().index
    rows = []
    for name in order:
        members = table[table["group"] == name]
        biggest = mix.loc[name].drop(index=[EVERYTHING_ELSE], errors="ignore").sort_values(ascending=False)
        rows.append(
            {
                "name": name,
                "customers": len(members),
                "spend": members["spend"].sum(),
                "typical_spend": members["spend"].median(),
                "top": [(p, mix.loc[name, p], mix.loc["All customers", p]) for p in biggest.index[:3]],
                "border": int((members["margin"] < BORDER_AT).sum()),
            }
        )
    groups = pd.DataFrame(rows).set_index("name")
    groups["share_of_spend"] = groups["spend"] / groups["spend"].sum()
    result.groups = groups

    # Second method on up to WARD_SAMPLE customers.
    picked = (
        prepared.sample(min(len(prepared), WARD_SAMPLE), random_state=0) if len(prepared) > WARD_SAMPLE else prepared
    )
    ward = AgglomerativeClustering(n_clusters=result.k, linkage="ward").fit_predict(picked.to_numpy())
    result.ward_agreement, _ = agreement(numbers[picked.index].to_numpy(), ward)
    result.ward_customers = len(picked)
    result.caveats = _caveats(result, spend.shape[1])
    return result


def _caveats(result: Alike, columns: int) -> list[Caveat]:
    caveats = []
    if EVERYTHING_ELSE in result.product_groups:
        caveats.append(
            Caveat(
                "Many product values",
                "The product column has more than 12 values, so the 11 with "
                'the most spend are kept and the rest are counted together as "Everything else". '
                "A column of product groups or categories works better than one of single items.",
            )
        )
    best = result.evidence.loc[result.k]
    if best["silhouette"] < 0.15:
        caveats.append(
            Caveat(
                "The groups overlap a lot",
                f"The silhouette is {best['silhouette']:.2f}. The groups "
                "are real tendencies, not sharp types; read them as leanings.",
            )
        )
    if best["stability_worst"] < STABLE_AT:
        caveats.append(
            Caveat(
                "The grouping is not stable",
                "No number of groups from 2 to 6 survived resampling well, so the most stable was used "
                f"(of those whose every group has at least {result.min_group} customers). "
                "Treat the groups as a first look.",
            )
        )
    if result.ward_agreement is not None and result.ward_agreement < 0.75:
        caveats.append(
            Caveat(
                "The two methods disagree",
                f"A second method placed only {result.ward_agreement:.0%} of customers in matching groups.",
            )
        )
    return caveats
