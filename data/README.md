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

**Size, confirmed 2026-12-12.** 3,044,689 rows, 2,243 stores, 311 days with orders, 520.7 million dollars of sales. The full summary is in `data/iowa-summary.txt`.

---
IntelliDec LLC
