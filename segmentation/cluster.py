"""Clustering helpers: choosing the number of groups, comparing groupings,
and describing the groups.

Every function here expects data that has already been through
``segmentation.prep.prepare_features``.
"""

from itertools import pairwise

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score


def _values(X):
    return X.to_numpy(dtype=float) if hasattr(X, "to_numpy") else np.asarray(X, dtype=float)


def fit_kmeans(X, k, n_init=25, random_state=42):
    """Run k-means and return group numbers, largest group first.

    K-means numbers its groups arbitrarily.  Renumbering by size (0 is the
    largest group) makes the numbering the same on every run.
    """
    values = _values(X)
    raw = KMeans(n_clusters=k, n_init=n_init, random_state=random_state).fit_predict(values)
    return order_by_size(raw)


def order_by_size(labels):
    """Renumber groups so 0 is the largest, 1 the next largest, and so on."""
    labels = np.asarray(labels)
    counts = pd.Series(labels).value_counts(sort=False)
    # Largest first; ties broken by the original number so the result is repeatable.
    ranked = sorted(counts.index, key=lambda g: (-counts[g], g))
    mapping = {old: new for new, old in enumerate(ranked)}
    return np.array([mapping[g] for g in labels])


def scan_k(X, ks=range(2, 9), n_init=25, random_state=42):
    """Fit k-means for each k and return the evidence used to compare them.

    Columns:
      spread      total within-group spread (lower is tighter; always falls as k rises)
      spread_cut  how much adding this group reduced the spread, as a share of
                  the spread with no grouping at all
      silhouette  how well customers sit in their own group versus the next
                  nearest one (-1 to 1; higher is better)
    """
    values = _values(X)
    total = float(((values - values.mean(axis=0)) ** 2).sum())
    rows = []
    previous = total
    for k in sorted(ks):
        if k < 2:
            raise ValueError("scan_k needs k of 2 or more")
    for k in range(1, max(ks) + 1):
        if k == 1:
            spread = total
        else:
            model = KMeans(n_clusters=k, n_init=n_init, random_state=random_state).fit(values)
            spread = float(model.inertia_)
            if k in ks:
                rows.append(
                    {
                        "k": k,
                        "spread": spread,
                        "spread_cut": (previous - spread) / total,
                        "silhouette": float(silhouette_score(values, model.labels_)),
                    }
                )
        previous = spread
    return pd.DataFrame(rows).set_index("k")


def gap_statistic(X, ks=range(1, 9), n_refs=50, random_state=0):
    """Gap statistic (Tibshirani, Walther and Hastie, 2001).

    Compares the within-group spread of the real data with the spread of
    made-up data that has no groups at all (points scattered evenly over
    the same range).  A large gap means the real data is much more tightly
    grouped than structureless data would be.

    Returns a table with ``gap`` and ``se`` (its uncertainty) for each k.
    """
    values = _values(X)
    rng = np.random.default_rng(random_state)

    # Scatter the reference points in a box lined up with the data's main directions.
    centre = values.mean(axis=0)
    centred = values - centre
    _, _, directions = np.linalg.svd(centred, full_matrices=False)
    rotated = centred @ directions.T
    low, high = rotated.min(axis=0), rotated.max(axis=0)

    def log_spread(data, k, seed, n_init):
        if k == 1:
            return np.log(((data - data.mean(axis=0)) ** 2).sum())
        return np.log(KMeans(n_clusters=k, n_init=n_init, random_state=seed).fit(data).inertia_)

    rows = []
    for k in sorted(ks):
        real = log_spread(values, k, random_state, 10)
        refs = np.empty(n_refs)
        for b in range(n_refs):
            fake = rng.uniform(low, high, size=rotated.shape) @ directions + centre
            refs[b] = log_spread(fake, k, b, 5)
        rows.append({"k": k, "gap": refs.mean() - real, "se": refs.std() * np.sqrt(1 + 1 / n_refs)})
    return pd.DataFrame(rows).set_index("k")


def choose_k_from_gap(gap_table):
    """Smallest k whose gap is within one uncertainty step of the next k's gap.

    This is the rule from the original paper.  It prefers fewer groups
    unless adding one clearly helps.  Returns None if no k qualifies.
    """
    ks = list(gap_table.index)
    for this_k, next_k in pairwise(ks):
        if next_k != this_k + 1:
            raise ValueError("gap table must cover consecutive values of k")
        if gap_table.loc[this_k, "gap"] >= gap_table.loc[next_k, "gap"] - gap_table.loc[next_k, "se"]:
            return this_k
    return None


def stability(X, k, n_boot=100, n_init=10, random_state=0):
    """How well the grouping survives when the customer list is resampled.

    Draws ``n_boot`` random resamples of the customers (with replacement),
    clusters each one afresh, and scores how closely the result matches the
    grouping of the full data, using the adjusted Rand score:
    1.0 = identical groups, about 0 = no better than chance.

    Returns one score per resample.
    """
    values = _values(X)
    rng = np.random.default_rng(random_state)
    reference = KMeans(n_clusters=k, n_init=25, random_state=42).fit_predict(values)
    n = len(values)
    scores = np.empty(n_boot)
    for b in range(n_boot):
        chosen = np.unique(rng.integers(0, n, n))
        labels = KMeans(n_clusters=k, n_init=n_init, random_state=b).fit_predict(values[chosen])
        scores[b] = adjusted_rand_score(reference[chosen], labels)
    return scores


def agreement(labels_a, labels_b):
    """Share of customers that two groupings place in matching groups.

    Group numbers are arbitrary, so the groups are first paired up in the
    way that makes the two groupings agree as much as possible.
    Returns (share, mapping) where mapping turns b's numbers into a's.
    """
    table = pd.crosstab(pd.Series(labels_a, name="a"), pd.Series(labels_b, name="b"))
    rows, cols = linear_sum_assignment(-table.to_numpy())
    matched = table.to_numpy()[rows, cols].sum()
    mapping = {table.columns[c]: table.index[r] for r, c in zip(rows, cols, strict=True)}
    return matched / len(labels_a), mapping


def profile_groups(spend, labels, names=None):
    """Describe each group: size, share of customers, share of total spend,
    and the typical (median) annual spend in each category."""
    labels = pd.Series(np.asarray(labels), index=spend.index)
    total_spend = spend.sum(axis=1)
    table = spend.groupby(labels).median()
    table.insert(0, "Customers", labels.value_counts().sort_index())
    table.insert(1, "Share of customers (%)", table["Customers"] / len(spend) * 100)
    table.insert(2, "Share of total spend (%)", total_spend.groupby(labels).sum() / total_spend.sum() * 100)
    table.index = [names[g] for g in table.index] if names else table.index
    table.index.name = "Group"
    return table
