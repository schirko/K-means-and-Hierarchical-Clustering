"""Guessing which column of a sales file holds what.

A distributor's export has its own column names ("Sold To", "Inv Date",
"Ext Price"). The tool guesses which column is the customer, the date, the
amount and, when present, the product, the account type and the zip code,
then asks the visitor to confirm. The guess uses two kinds of evidence:

1. the column's name, against a list of words each role is usually called;
2. the column's contents: dates must read as dates, amounts as numbers,
   zip codes as five digits, and customers must repeat (one customer has
   many invoice lines).

A column is used for one role at most. Nothing here decides for the visitor:
the guess is only a starting point on the matching page.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd

REQUIRED = ("customer", "date", "amount")
OPTIONAL = ("product", "account_type", "zip")
ROLES = REQUIRED + OPTIONAL

LABELS = {
    "customer": "Customer",
    "date": "Invoice date",
    "amount": "Amount (sales value)",
    "product": "Product or category",
    "account_type": "Account type",
    "zip": "Zip code",
}

HELP = {
    "customer": "Who bought: a customer name or number. Needed for every answer.",
    "date": "When they bought. Needed for every answer.",
    "amount": "How much the line was worth, in money. Needed for every answer.",
    "product": "What they bought. Lets the tool group customers who buy alike.",
    "account_type": "How you label the customer (for example convenience store, restaurant). Lets the tool find customers who don't fit their label.",
    "zip": "Where the customer is. Lets the tool put customers on a map.",
}

# Words each role is usually called, strongest first. Matched against the
# column name lowered, with punctuation turned into spaces.
NAME_WORDS = {
    "customer": [
        ("customer", 5),
        ("cust", 4),
        ("client", 4),
        ("sold to", 4),
        ("ship to", 3),
        ("bill to", 3),
        ("account", 3),
        ("acct", 3),
        ("store", 3),
        ("buyer", 3),
        ("outlet", 2),
        ("retailer", 2),
    ],
    "date": [
        ("invoice date", 6),
        ("order date", 5),
        ("inv date", 5),
        ("ship date", 4),
        ("date", 4),
        ("ordered", 3),
        ("posted", 2),
        ("day", 1),
    ],
    "amount": [
        ("extended", 5),
        ("ext price", 5),
        ("ext amount", 5),
        ("amount", 5),
        ("sales", 4),
        ("revenue", 4),
        ("net", 3),
        ("total", 3),
        ("dollars", 4),
        ("value", 2),
        ("sale", 3),
        ("price", 1),
    ],
    "product": [
        ("category", 5),
        ("product", 5),
        ("item", 4),
        ("sku", 4),
        ("family", 3),
        ("description", 3),
        ("class", 1),
        ("brand", 2),
    ],
    "account_type": [
        ("account type", 6),
        ("customer type", 6),
        ("cust type", 6),
        ("channel", 5),
        ("segment", 4),
        ("store type", 5),
        ("trade", 2),
        ("type", 2),
        ("class", 2),
    ],
    "zip": [("zip", 6), ("postal", 5), ("postcode", 5), ("post code", 5)],
}
# Words that rule a column out of a role (an "account type" column is not the customer).
NOT_WORDS = {
    "customer": ["type", "class", "channel", "segment", "zip", "date", "city", "state", "address"],
    "amount": ["date", "zip", "qty", "quantity", "id", "number", "no"],
    "date": ["update", "due"],
}


def _norm(name: str) -> str:
    return " " + re.sub(r"[^a-z0-9]+", " ", str(name).lower()).strip() + " "


def name_score(column: str, role: str) -> int:
    norm = _norm(column)
    if any(f" {w} " in norm for w in NOT_WORDS.get(role, [])):
        return 0
    best = 0
    for word, weight in NAME_WORDS[role]:
        if f" {word} " in norm or norm.strip().startswith(word) or norm.strip().endswith(word):
            best = max(best, weight)
    return best


# ---------- reading values ----------

DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%m/%d/%y", "%d.%m.%Y", "%Y%m%d", "%m-%d-%Y"]


def parse_dates(values: pd.Series) -> tuple[pd.Series, str | None]:
    """Read a column of dates. Tries common formats and keeps the one that reads the most values.

    Ties go to the earlier format in the list, so 01/02/2025 is read as January 2 (month first, the US
    custom). Returns the dates (NaT where unreadable) and the format used.
    """
    text = values.astype(str).str.strip().str.slice(0, 10)
    best, best_fmt, best_n = None, None, -1
    for fmt in DATE_FORMATS:
        parsed = pd.to_datetime(text, format=fmt, errors="coerce")
        n = int(parsed.notna().sum())
        if n > best_n:
            best, best_fmt, best_n = parsed, fmt, n
    return best, (best_fmt if best_n > 0 else None)


_BLANKS = ("", "nan", "none", "null")


def latest_by_customer(table: pd.DataFrame, customer: str, column: str, date: str) -> tuple[pd.Series, int]:
    """Each customer's value of ``column`` from their latest dated line that has one, and how many have more than one.

    Used for a customer's label and zip code, which an export repeats on every line and which can change
    (an account re-classed, a store moved): the latest is the one the business uses now. Blank values are ignored.
    Undated lines only decide when a customer has no dated line with a value.
    """
    who = table[customer].astype(str).str.strip()
    value = table[column].astype(str).str.strip()
    value = value.where(~value.str.lower().isin(_BLANKS))
    dates, _ = parse_dates(table[date])
    lines = pd.DataFrame({"customer": who, "value": value, "day": dates})
    lines = lines[(lines["customer"] != "") & lines["value"].notna()]
    if lines.empty:
        return pd.Series(dtype=object), 0
    changed = int((lines.groupby("customer")["value"].nunique() > 1).sum())
    lines = lines.assign(order=range(len(lines))).sort_values(["day", "order"], na_position="first")
    return lines.groupby("customer")["value"].last(), changed


_AMOUNT_CLEAN = re.compile(r"[\s$€£]")


def parse_amounts(values: pd.Series) -> pd.Series:
    """Read a column of money amounts: "$1,234.50", "(12.00)" for a credit, "12,50" with a decimal comma."""
    text = values.astype(str).str.strip()
    negative = text.str.startswith("(") & text.str.endswith(")")
    text = text.str.strip("()").str.replace(_AMOUNT_CLEAN, "", regex=True)
    sample = text[text != ""].head(2000)
    decimal_comma = (
        len(sample) > 0
        and sample.str.contains(",").mean() > 0.5
        and not sample.str.contains(r"\.").any()
        and sample.str.contains(r",\d{1,2}$").mean() > 0.5
    )
    text = text.str.replace(",", "." if decimal_comma else "", regex=False)
    numbers = pd.to_numeric(text, errors="coerce")
    return numbers.where(~negative, -numbers)


def _share(mask: pd.Series) -> float:
    return float(mask.mean()) if len(mask) else 0.0


def content_fits(values: pd.Series, role: str) -> float:
    """How well a column's contents fit a role, from 0 (not at all) to 1."""
    sample = values.head(5000)
    filled = sample[sample.astype(str).str.strip() != ""]
    if len(filled) == 0:
        return 0.0
    if role == "date":
        parsed, _ = parse_dates(filled)
        return _share(parsed.notna())
    if role == "amount":
        numbers = parse_amounts(filled)
        fits = _share(numbers.notna())
        whole_ids = numbers.dropna()
        if (
            len(whole_ids)
            and (whole_ids == whole_ids.round()).mean() > 0.99
            and whole_ids.nunique() > 0.9 * len(whole_ids)
        ):
            fits *= 0.3  # unique whole numbers look like invoice numbers, not money
        return fits
    if role == "zip":
        return _share(filled.astype(str).str.strip().str.match(r"^\d{5}(-\d{4})?$"))
    if role == "customer":
        distinct = filled.nunique()
        repeats = distinct < 0.8 * len(filled) or len(filled) < 20
        not_numbers_only = True
        return 1.0 if repeats and distinct > 1 and not_numbers_only else 0.2
    if role in ("product", "account_type"):
        distinct = filled.nunique()
        numeric = _share(pd.to_numeric(filled, errors="coerce").notna())
        if numeric > 0.9:
            return 0.1
        if role == "account_type":
            return 1.0 if 1 < distinct <= 50 else 0.3
        return 1.0 if distinct > 1 else 0.2
    return 0.0


@dataclass
class Guess:
    role: str
    column: str | None
    reason: str


def guess_roles(table: pd.DataFrame) -> dict[str, Guess]:
    """Guess one column per role. Required roles are filled first, strongest evidence first."""
    scores = []
    for role in ROLES:
        for column in table.columns:
            by_name = name_score(column, role)
            if by_name == 0:
                continue
            fits = content_fits(table[column], role)
            if fits < 0.6:
                continue
            scores.append((by_name * fits, role, column, fits))
    scores.sort(key=lambda s: (-s[0], ROLES.index(s[1])))
    taken_roles: dict[str, Guess] = {}
    taken_columns: set[str] = set()
    for _score, role, column, fits in scores:
        if role in taken_roles or column in taken_columns:
            continue
        taken_roles[role] = Guess(role, column, f"from its name, and {fits:.0%} of its values fit")
        taken_columns.add(column)
    for role in ROLES:
        taken_roles.setdefault(role, Guess(role, None, "no column looked right"))
    return {role: taken_roles[role] for role in ROLES}


def check_mapping(mapping: dict[str, str | None], columns: list[str]) -> list[str]:
    """Problems with a visitor's choice of columns, in plain words (empty when it is fine)."""
    problems = [
        f"Choose the column that holds the {LABELS[role].lower()}." for role in REQUIRED if not mapping.get(role)
    ]
    chosen = [c for c in mapping.values() if c]
    for column in chosen:
        if column not in columns:
            problems.append("One of the chosen columns is not in the file.")
            break
    duplicates = sorted({c for c in chosen if chosen.count(c) > 1})
    problems.extend(
        f'The column "{column}" is chosen for more than one thing. Each column can be used once.'
        for column in duplicates
    )
    return problems
