"""Question 3 for the web tool: which customers don't fit their label?

A distributor labels each account: convenience store, restaurant, grocery.
"Who buys alike" groups customers by the make-up of what they buy. Most of
the time a label and a group go together; this module finds the customers
where they don't. It joins the visitor's own label column to the method
built and tested in notebook 05 (``segmentation.labelcheck``).

The written rules:

  - each customer's label is the one on their latest line with a label,
    because labels change (a store is re-classed) and the latest is the one
    the business uses now;
  - a label gets an expected group only when it has at least 10 grouped
    customers and at least 80% of them are in one group (notebook 05's 80%);
    otherwise its customers are "not judged";
  - a customer in another group than its label's expected one does not fit;
    it does not fit firmly when its border margin is 0.10 or more (notebook
    05's line), and is "on a border" otherwise.

The wording never says a label is wrong or a customer is odd: it says the
two disagree, and either can be the one to look at.

Nothing here keeps or logs the data.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .alike import BORDER_AT, Alike
from .columns import latest_by_customer
from .labelcheck import expected_groups
from .places import clean_zip
from .slipping import Caveat

MIN_SHARE = 0.80  # notebook 05: a label is consistent when 80% of its customers share a group
MIN_LABEL_CUSTOMERS = 10  # fewer customers than this cannot set an expectation

FITS = "Fits its label"
MISFIT = "Does not fit its label"
MISFIT_BORDER = "Does not fit, but on a border"
NOT_JUDGED = "Not judged"
NO_LABEL = "No label"
VERDICTS = [MISFIT, MISFIT_BORDER, FITS, NOT_JUDGED, NO_LABEL]

TOO_FEW = "Too few customers"
SPREAD = "Spread across groups"


@dataclass
class Misfits:
    grouped: int  # customers "Who buys alike" grouped; only they can be judged
    labels: pd.DataFrame  # one row per label: customers, most_common_group, share, expected, why_not
    members: pd.DataFrame  # one row per grouped customer: label, group, expected, verdict, margin, runner_up, spend
    counts: dict[str, int]  # customers per verdict, in VERDICTS order
    changed_label: int = 0  # customers with more than one label in the file
    has_zip: bool = False  # the file has a zip code column, shown beside each customer
    caveats: list[Caveat] = field(default_factory=list)

    def with_verdict(self, verdict: str) -> pd.DataFrame:
        return self.members[self.members["verdict"] == verdict].sort_values("spend", ascending=False)


def latest_labels(table: pd.DataFrame, mapping: dict[str, str | None]) -> tuple[pd.Series, int]:
    """Each customer's label from their latest line that has one, and how many customers have more than one.

    Lines with no readable date still count when a customer has no dated line with a label.
    """
    labels, changed = latest_by_customer(table, mapping["customer"], mapping["account_type"], mapping["date"])
    return labels.rename("label"), changed


def find_misfits(groups: Alike, labels: pd.Series, changed_label: int = 0, zips: pd.Series | None = None) -> Misfits:
    """Compare each grouped customer's group with the one expected for its label.

    ``zips`` (optional) is each customer's zip code, shown beside them: notebook 06 found that a customer who
    doesn't fit its label often buys like the customers around it.
    """
    members = groups.members[["group", "runner_up", "margin", "spend"]].copy()
    members["label"] = labels.reindex(members.index)
    labelled = members[members["label"].notna()]

    table = expected_groups(labelled["label"], labelled["group"], MIN_SHARE, MIN_LABEL_CUSTOMERS)
    table["why_not"] = ""
    table.loc[table["expected"].isna() & (table["customers"] < MIN_LABEL_CUSTOMERS), "why_not"] = TOO_FEW
    table.loc[table["expected"].isna() & (table["customers"] >= MIN_LABEL_CUSTOMERS), "why_not"] = SPREAD
    table = table.sort_values(["customers", "share"], ascending=False)
    table.index.name = "label"

    members["expected"] = members["label"].map(table["expected"])
    members["verdict"] = NOT_JUDGED
    members.loc[members["label"].isna(), "verdict"] = NO_LABEL
    judged = members["expected"].notna()
    members.loc[judged & (members["group"] == members["expected"]), "verdict"] = FITS
    differs = judged & (members["group"] != members["expected"])
    members.loc[differs & (members["margin"] >= BORDER_AT), "verdict"] = MISFIT
    members.loc[differs & (members["margin"] < BORDER_AT), "verdict"] = MISFIT_BORDER
    members["zip"] = clean_zip(zips.reindex(members.index).fillna("")) if zips is not None else None
    members = members[["label", "group", "expected", "verdict", "margin", "runner_up", "spend", "zip"]]

    counts = {v: int((members["verdict"] == v).sum()) for v in VERDICTS}
    result = Misfits(len(members), table, members, counts, changed_label, has_zip=zips is not None)
    result.caveats = _caveats(result)
    return result


def _caveats(result: Misfits) -> list[Caveat]:
    caveats = []
    if result.labels["expected"].notna().sum() == 0:
        caveats.append(
            Caveat(
                "No label has a typical group",
                f"For a label to be checked, at least {MIN_LABEL_CUSTOMERS} of the grouped customers must carry it "
                f"and {MIN_SHARE:.0%} of them must be in one group. None does, so no customer is judged. "
                "Your labels may describe something other than what customers buy (a region or a sales rep), "
                "or customers with the same label really do buy in different ways.",
            )
        )
    if result.counts[NO_LABEL]:
        caveats.append(
            Caveat(
                "Some customers have no label",
                f"{result.counts[NO_LABEL]:,} grouped customers have no value in the label column on any line, "
                "so they cannot be checked.",
            )
        )
    if result.changed_label:
        caveats.append(
            Caveat(
                "Some labels changed during the file",
                f"{result.changed_label:,} customers carry more than one label. Each is checked against the label "
                "on their latest line.",
            )
        )
    if len(result.labels) > 30:
        caveats.append(
            Caveat(
                "Many different labels",
                f"The label column has {len(result.labels):,} different values. A column of a few account types "
                "works best; with many, most labels have too few customers to check.",
            )
        )
    return caveats
