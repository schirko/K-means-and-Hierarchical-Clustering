"""Tests for segmentation.iowa, on small made-up invoice lines with known totals."""

import zipfile

import pandas as pd
import pytest

from segmentation.iowa import LINE_COLUMNS, build_tables, check_tables, clean_lines, read_lines


def line(day, store, name, category, bottles, dollars, zip_code="50112"):
    return {
        "invoice_id": "INV-1", "ordered_on": day, "store_no": store, "store_name": name,
        "store_address": "1 MAIN ST" if zip_code else "", "store_city": "GRINNELL" if zip_code else "",
        "store_zip_code": zip_code, "county_fips_code": "19157",
        "county_name": "POWESHIEK" if zip_code else "", "category_code": "1", "category_name": category,
        "vendor_number": "1", "vendor_name": "V", "item_no": "1", "im_desc": "X", "pack": "12",
        "bottle_volume_ml": "750", "state_bottle_cost": "", "state_bottle_retail": "",
        "sales_bottles": str(bottles), "sales_dollars": str(dollars),
        "sales_liters": str(bottles * 0.75), "sales_gallons": "0",
    }


def lines_one():
    return pd.DataFrame([
        line("2025-01-06", "4364", "CORNER STORE", "WHISKEY", 2, 30.00),
        line("2025-01-06", "4364", "CORNER STORE", "VODKA", 1, 10.50),
        line("2025-01-20", "4364", "CORNER STORE", "WHISKEY", 4, 60.00),
        line("2025-01-06", "010368", "OLD NAME", "RUM", 6, 72.00, zip_code=""),
    ]).astype(str)


def lines_two():
    return pd.DataFrame([
        line("2025-01-20", "4364", "CORNER STORE", "VODKA", -1, -10.50),      # a return
        line("2025-02-03", "010368", "NEW NAME", "RUM", 3, 36.00),
        line("2025-02-03", "010368", "NEW NAME", "RUM", 3, 36.00),
    ]).astype(str)


def built():
    chunks = [lines_one()[LINE_COLUMNS], lines_two()[LINE_COLUMNS]]
    return build_tables(chunks)


def test_clean_lines_gives_dates_numbers_and_month():
    out = clean_lines(lines_one())
    assert out["ordered_on"].iloc[0] == pd.Timestamp("2025-01-06")
    assert out["sales_dollars"].sum() == pytest.approx(172.50)
    assert out["month"].iloc[0] == "2025-01"
    assert out["store_no"].iloc[3] == "010368"          # leading zero kept


def test_clean_lines_rejects_an_unreadable_amount():
    bad = lines_one()
    bad.loc[0, "sales_dollars"] = "thirty"
    with pytest.raises(ValueError):
        clean_lines(bad)


def test_store_day_adds_lines_across_pieces_and_nets_returns():
    store_day, _, _, _ = built()
    row = store_day[(store_day.store_no == "4364") & (store_day.ordered_on == "2025-01-20")].iloc[0]
    assert row["dollars"] == pytest.approx(49.50)        # 60.00 sale minus 10.50 returned
    assert row["bottles"] == 3
    assert row["returned_dollars"] == pytest.approx(10.50)
    assert row["lines"] == 2
    assert len(store_day) == 4                           # 4364 twice, 010368 twice


def test_store_category_is_by_month():
    _, store_category, _, _ = built()
    rum = store_category[(store_category.store_no == "010368") & (store_category.category_name == "RUM")]
    assert list(rum["month"]) == ["2025-01", "2025-02"]
    assert list(rum["dollars"]) == [72.00, 72.00]
    vodka = store_category[(store_category.store_no == "4364") & (store_category.category_name == "VODKA")]
    assert vodka["dollars"].iloc[0] == pytest.approx(0.0)   # bought then returned


def test_stores_use_latest_name_and_latest_known_address():
    _, _, stores, _ = built()
    assert list(stores["store_no"]) == ["010368", "4364"]
    renamed = stores[stores.store_no == "010368"].iloc[0]
    assert renamed["store_name"] == "NEW NAME"
    assert renamed["names_used"] == 2
    assert renamed["store_zip_code"] == "50112"          # the January line had none
    assert renamed["order_days"] == 2
    assert renamed["first_order"] == pd.Timestamp("2025-01-06")
    assert renamed["last_order"] == pd.Timestamp("2025-02-03")
    assert renamed["dollars"] == pytest.approx(144.00)


def test_totals_and_check_pass():
    store_day, store_category, stores, totals = built()
    assert totals["lines"] == 7
    assert totals["dollars"] == pytest.approx(234.00)
    assert totals["returned_dollars"] == pytest.approx(10.50)
    assert check_tables(store_day, store_category, stores, totals) == []


def test_check_reports_a_missing_dollar():
    store_day, store_category, stores, totals = built()
    store_day.loc[0, "dollars"] += 5
    problems = check_tables(store_day, store_category, stores, totals)
    assert any("store-day dollars" in p for p in problems)


def test_read_lines_reads_every_csv_in_a_zip(tmp_path):
    path = tmp_path / "iowa_test.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("rows_part_0002.csv", lines_two().to_csv(index=False))
        archive.writestr("rows_part_0001.csv", lines_one().to_csv(index=False))
        archive.writestr("columns.json", "{}")
    chunks = list(read_lines(path, chunk_rows=3))
    assert sum(len(c) for c in chunks) == 7
    assert chunks[0]["ordered_on"].iloc[0] == "2025-01-06"      # part 1 read first
    store_day, store_category, stores, totals = build_tables(chunks)
    assert check_tables(store_day, store_category, stores, totals) == []


def test_read_lines_reads_a_plain_csv(tmp_path):
    path = tmp_path / "iowa_test.csv"
    lines_one().to_csv(path, index=False)
    assert sum(len(c) for c in read_lines(path)) == 4


def test_build_tables_refuses_empty_input():
    with pytest.raises(ValueError):
        build_tables([])
