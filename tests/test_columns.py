"""Tests for guessing which column holds what (segmentation/columns.py)."""

import pandas as pd
import pytest

from segmentation.columns import check_mapping, content_fits, guess_roles, name_score, parse_amounts, parse_dates


def table(**columns):
    return pd.DataFrame({k: [str(v) for v in vals] for k, vals in columns.items()})


def test_common_export_headers_are_recognised():
    t = table(
        **{
            "Inv No": range(1000, 1012),
            "Customer Name": ["A", "B", "C"] * 4,
            "Invoice Date": [f"2025-01-0{i % 9 + 1}" for i in range(12)],
            "Ext Price": ["12.50"] * 12,
            "Item Category": ["Gin", "Rum"] * 6,
            "Customer Type": ["Bar", "Shop"] * 6,
            "Ship To Zip": ["50309"] * 12,
        }
    )
    g = guess_roles(t)
    assert g["customer"].column == "Customer Name"
    assert g["date"].column == "Invoice Date"
    assert g["amount"].column == "Ext Price"
    assert g["product"].column == "Item Category"
    assert g["account_type"].column == "Customer Type"
    assert g["zip"].column == "Ship To Zip"


def test_contents_overrule_a_misleading_name():
    # "Sales Date" sounds like an amount column but holds dates; "Sales" holds the money.
    t = table(**{"Account": ["A", "B"] * 5, "Sales Date": ["03/31/2025"] * 10, "Sales": ["$1,200.00"] * 10})
    g = guess_roles(t)
    assert g["date"].column == "Sales Date"
    assert g["amount"].column == "Sales"


def test_an_invoice_number_is_not_taken_for_an_amount():
    t = table(**{"Customer": ["A", "B"] * 10, "Date": ["2025-02-01"] * 20, "Total Invoice Number": range(5000, 5020)})
    assert guess_roles(t)["amount"].column is None


def test_a_customer_type_column_is_not_the_customer():
    assert name_score("Customer Type", "customer") == 0
    assert name_score("Customer", "customer") == 5


def test_each_column_is_used_once_and_missing_roles_say_so():
    t = table(Customer=["A", "B"] * 5, Date=["2025-01-01"] * 10, Amount=["5"] * 10)
    g = guess_roles(t)
    used = [x.column for x in g.values() if x.column]
    assert len(used) == len(set(used)) == 3
    assert g["zip"].column is None and "no column" in g["zip"].reason


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("$1,234.50", 1234.50),
        ("1234.5", 1234.5),
        ("(12.00)", -12.0),
        ("-7", -7.0),
        (" € 99 ", 99.0),
        ("", None),
        ("n/a", None),
    ],
)
def test_amounts_are_read(raw, expected):
    value = parse_amounts(pd.Series([raw]))[0]
    assert (pd.isna(value) and expected is None) or value == pytest.approx(expected)


def test_decimal_commas_are_read():
    assert list(parse_amounts(pd.Series(["12,50", "3,05", "100,00"]))) == [12.5, 3.05, 100.0]


def test_thousands_commas_are_not_mistaken_for_decimal_commas():
    assert list(parse_amounts(pd.Series(["1,250", "12,000.50", "7"]))) == [1250.0, 12000.5, 7.0]


@pytest.mark.parametrize(
    "values,first",
    [
        (["2025-03-31", "2025-04-01"], "2025-03-31"),
        (["03/31/2025", "04/01/2025"], "2025-03-31"),
        (["31/03/2025", "01/04/2025"], "2025-03-31"),  # only day-first fits 31/03
        (["01/02/2025", "03/04/2025"], "2025-01-02"),  # ambiguous: month first, the US custom
        (["2025-03-31 14:05:00"], "2025-03-31"),
    ],
)
def test_dates_are_read(values, first):
    dates, _ = parse_dates(pd.Series(values))
    assert dates[0] == pd.Timestamp(first)


def test_zip_codes_and_dates_are_judged_by_contents():
    assert content_fits(pd.Series(["50309", "52240-1234"]), "zip") == 1.0
    assert content_fits(pd.Series(["Iowa", "52240"]), "zip") == 0.5
    assert content_fits(pd.Series(["not a date"] * 3), "date") == 0.0


def test_mapping_problems_are_explained():
    cols = ["a", "b", "c"]
    assert check_mapping({"customer": "a", "date": "b", "amount": "c"}, cols) == []
    problems = check_mapping({"customer": "a", "date": "a", "amount": None}, cols)
    assert any("amount" in p for p in problems)
    assert any("more than one thing" in p for p in problems)
    assert check_mapping({"customer": "a", "date": "b", "amount": "zzz"}, cols) == [
        "One of the chosen columns is not in the file."
    ]


def test_the_sample_sales_file_is_guessed_correctly():
    from pathlib import Path

    sample = Path(__file__).resolve().parents[1] / "data" / "sample" / "iowa-sample-sales.csv"
    t = pd.read_csv(sample, dtype=str, keep_default_na=False)
    g = guess_roles(t)
    assert (g["customer"].column, g["date"].column, g["amount"].column, g["product"].column, g["zip"].column) == (
        "Sold To",
        "Inv Date",
        "Ext Price",
        "Product Group",
        "Zip",
    )
    assert g["account_type"].column == "Store Type"
    assert len(t) == 80_372 and t["Sold To"].nunique() == 300 and t["Product Group"].nunique() == 12
