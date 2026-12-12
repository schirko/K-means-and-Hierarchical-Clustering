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

---
IntelliDec LLC
