# Data

## raw/wholesale-customers.csv

**What it is.** Annual spending of 440 customers of a wholesale distributor in Portugal, in six product categories, with a sales channel and a region for each customer.

| Column | Meaning |
|---|---|
| Channel | 1 = hotel, restaurant or cafe; 2 = retail |
| Region | 1 = Lisbon; 2 = Porto; 3 = other |
| Fresh, Milk, Grocery, Frozen, Detergents_Paper, Delicassen | Annual spend in money units on that product category. "Delicassen" is the dataset's own spelling |

**Source.** Wholesale customers, UCI Machine Learning Repository.
https://archive.ics.uci.edu/dataset/292/wholesale+customers

**Licence.** Creative Commons Attribution 4.0 International (CC BY 4.0). Sharing and adapting are allowed for any purpose with credit.

**How this copy was obtained.** From the `datasetsICR` package on CRAN, which redistributes the UCI data, saved as CSV on 2026-12-12 with no changes to the values.

**How it was checked.** Against the figures published on the UCI page: 440 rows; the smallest value, largest value, average and standard deviation of each of the six spend columns; 298 and 142 customers by channel; 77, 47 and 316 by region. All matched. The project's `validate_wholesale` function repeats the row count, smallest and largest values and customer counts every time the tests run.

**Rule.** Files in `raw/` are never edited by hand.

## raw/iowa_liquor_sales_2025_1262_rows.zip (not in the repository)

**What it is.** Spirits purchases by Iowa stores from the state, by product and date, for 2025. In Iowa the state is the wholesaler, so each row is a wholesale sale to a store.

**Why it is not in the repository.** It is expected to be too large for GitHub, which rejects files over 100 MB. `.gitignore` excludes `data/raw/iowa*`. The download is 653 MB.

**Source.** Iowa Department of Revenue, Alcohol Operations Bureau, published on the Iowa Data Hub.
https://data.iowa.gov/catalog/dataset/1262

**Licence.** Creative Commons Attribution 4.0 International (CC BY 4.0), as listed in the data.gov catalogue.

**How to get it.** Open the source page, download the CSV, and save the file into `data/raw/` without renaming it. It arrives as a zip. Leave it zipped; the project's code reads inside it.

**How to summarize it.** Run `python scripts/inspect_iowa.py` from the project folder. It writes `data/iowa-summary.txt`.

**What is in it.** Five CSV files inside one zip, 23 columns each. One row is one product on one invoice to one store.

| Columns | Meaning |
|---|---|
| invoice_id, ordered_on | The invoice and its date |
| store_no, store_name | The store (the customer) |
| store_address, store_city, store_zip_code, county_fips_code, county_name | Where the store is. There is no latitude and longitude column |
| category_code, category_name | The type of spirit |
| vendor_number, vendor_name | The supplier |
| item_no, im_desc, pack, bottle_volume_ml | The product |
| state_bottle_cost, state_bottle_retail | Cost and retail price per bottle; filled in 60% of rows |
| sales_bottles, sales_dollars, sales_liters, sales_gallons | What was sold. Negative values are returns |

**Size.** 3,044,689 rows in the download, 2,243 stores, 311 days with orders.

**Known fault in the download.** Every invoice line appears twice from 2025-10-16 to 2025-12-31. With the 554,076 repeats removed the year is 2,490,613 lines and 424,814,286.01 dollars, not the 3,044,689 lines and 520.7 million dollars the raw file adds up to. `data/iowa-summary.txt` describes the raw file and so carries the inflated totals. The tables in `processed/` have the repeats removed.

## processed/ (built from the Iowa download)

Made by `python scripts/build_iowa_tables.py`. Never edited by hand; rebuild them instead.

| File | One row per | Columns |
|---|---|---|
| iowa-store-day.csv.gz | Store per day it ordered | store_no, ordered_on, dollars, bottles, liters, returned_dollars, lines |
| iowa-store-category.csv.gz | Store per month per type of spirit | store_no, month, category_name, dollars, bottles, liters |
| iowa-stores.csv | Store | store_no, store_name, names_used, store_address, store_city, store_zip_code, county_name, first_order, last_order, order_days, dollars |
| iowa-build-report.txt | | Totals, and a check that the tables add up to the invoice lines |

Repeated lines are removed during the build; `iowa-build-report.txt` shows how many, by month. Dollars are net of returns. `returned_dollars` is the amount returned, as a positive number. `store_no` must be read as text: some start with a zero.

Derived from Iowa Liquor Sales, Iowa Department of Revenue, CC BY 4.0.

## raw/2025_Gaz_zcta_national.zip

**What it is.** The Census Bureau's 2025 gazetteer file for ZIP Code Tabulation Areas: one row per zip code area in the United States (33,791 of them) with the latitude and longitude of its centre and its land area.

**Why it is needed.** The Iowa file has each store's zip code and no coordinates. This file turns a zip code into a point on a map, and works for any US business. Notebook 6 uses it, and since 2026-12-30 the tool does too: "Where is each group?" reads it once when the app starts (`app/settings.py: ZIP_CENTRES_FILE`), so **it must ship with the app** (in the Docker image, item 74). Without it, only that page stops working, and it says so.

**Source.** U.S. Census Bureau, Gazetteer Files, downloaded 2026-12-14 from
https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/

**Licence.** A work of the US government, in the public domain.

**The file.** 952,026 bytes. It holds one text file, `2025_Gaz_zcta_national.txt`, dated 2025-09-08.
SHA-256: `51516a4283bab5cd2376eec75609ddc4b363a18297e8adeeaac7b03cf7c84dbe`

**Columns used.** `GEOID` (the 5-digit code, read as text because some start with zero), `INTPTLAT`, `INTPTLONG`, `ALAND_SQMI`. The 2025 file separates columns with bars (`|`); earlier years used tabs. `segmentation/geo.py` reads both.

**Checked.** Every code is 5 digits and appears once; every latitude and longitude is in range; 2,237 of 2,243 Iowa stores match a code, and all of them fall inside Iowa.

**In the repository?** Yes. It is small and free to share, and having it lets notebook 6 and the tool run from a fresh clone. A test checks its row count and size, so a replaced file is noticed.

## sample/iowa-sample-sales.csv

**What it is.** A small sales export for trying the tool: 80,372 rows for 300 Iowa stores across 2025, one row per store, order day and product group, with export-style column names and formats (`Sold To`, `Store Type`, `Inv Date` as MM/DD/YYYY, `Product Group`, `Ext Price` with a dollar sign and commas, `Bottles`, `Zip`). The product group is one of the 12 spirit families from notebook 04, the way a distributor's export carries an item class. The store type stands in for a distributor's own account type, which public data does not have: it is **guessed from the store's name** by the rules in `segmentation/labels.py` (`store_type`), so some are wrong, and the tool says so on the sample. 7.4 MB.

**How it was made.** `scripts/make_sample_sales.py`, from the raw Iowa download (read in pieces, with the same repeat filter as the processed tables) and `iowa-stores.csv`, for the same 300 stores as before, drawn at random with a fixed seed (2025) from `iowa-store-day.csv.gz`, so it is the same every time. First made 2026-12-21 (one row per store per order day, 10,931 rows); rebuilt with product groups on the owner's PC on 2026-12-24. The script stops unless every store-day adds up to the processed table to the cent. All 10,931 store-days, and the total of 45,678,561.96, match the first version exactly. The `Store Type` column was added on 2026-12-30 (item 96) in Claude's workspace, where the raw download isn't available: each row's type was worked out from its store name with `store_type`, exactly as the updated script does, and a check confirmed every other column is unchanged byte for byte.

**Licence.** Derived from Iowa Liquor Sales (Iowa Department of Revenue, CC BY 4.0), like the processed tables.

**Checked.** Tests read it and check that the tool guesses its seven columns correctly, that each Store Type is the guess from the store's name, that it holds 80,372 rows for 300 stores and 12 product groups, and that the tool's pages show its figures (`tests/test_columns.py`, `test_demo.py`, `test_slipping.py`, `test_alike.py`, `test_misfits.py`).

---
IntelliDec LLC
