"""Find customers whose label and whose buying disagree.

A wholesaler usually has a label for each account: restaurant, retailer,
convenience store.  The label says what kind of business the customer is.
The groups found from buying habits say how the customer buys.  Most of
the time the two agree.  The customers where they do not are worth a
look: they are being treated as one thing and behave like another.

Nothing here decides which is right.  A mismatch can be a customer who
really is unusual, or a label that is wrong.  Both are worth knowing.
"""

import pandas as pd


def expected_groups(label, group, min_share=0.8, min_customers=1):
    """For each label, the group most of its customers belong to.

    A label gets an expected group only when at least ``min_share`` of
    its customers share one group, and it has at least ``min_customers``
    customers (the web tool uses 10: two customers in one group are not a
    pattern; the notebooks use the default of 1).  A label whose customers are spread
    across groups tells us nothing about where a customer "should" be,
    so it gets no expectation and its customers are not judged.

    Returns a table indexed by label: customers, the most common group,
    the share of the label's customers in it, and expected (the group, or
    empty when the share is below ``min_share``).
    """
    counts = pd.crosstab(pd.Series(label, name="label"), pd.Series(group, name="group"))
    top = counts.idxmax(axis=1)
    share = counts.max(axis=1) / counts.sum(axis=1)
    return pd.DataFrame(
        {
            "customers": counts.sum(axis=1),
            "most_common_group": top,
            "share": share,
            "expected": top.where((share >= min_share) & (counts.sum(axis=1) >= min_customers), None),
        }
    )


def check_labels(label, group, margin=None, min_share=0.8, border_below=0.10):
    """Compare each customer's group with the one expected for its label.

    ``label`` and ``group`` are Series sharing an index.  ``margin`` is
    optional: how firmly each customer sits in its group (see
    ``segmentation.mix.border_margin``).

    Returns one row per customer:

      label, group
      expected   the group expected for the label, or empty if not judged
      verdict    "Fits", "Does not fit", or "Not judged"
      firm       True when the customer is clearly inside its group
                 (margin at or above ``border_below``); a mismatch that is
                 not firm may only be a customer sitting on a border
    """
    label = pd.Series(label, name="label")
    group = pd.Series(group, name="group").reindex(label.index)
    expectation = expected_groups(label, group, min_share)["expected"]

    table = pd.DataFrame({"label": label, "group": group})
    table["expected"] = table["label"].map(expectation)
    table["verdict"] = "Fits"
    table.loc[table["expected"].notna() & (table["group"] != table["expected"]), "verdict"] = "Does not fit"
    table.loc[table["expected"].isna(), "verdict"] = "Not judged"
    if margin is not None:
        table["margin"] = pd.Series(margin).reindex(table.index)
        table["firm"] = table["margin"] >= border_below
    return table
