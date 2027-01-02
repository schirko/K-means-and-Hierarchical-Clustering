# Technical Design: K-means and Hierarchical Clustering (Customer Segmentation for Distributors)

- **Last updated:** 2027-01-01
- **Matches code at:** the commit after 18f550c that adds Development Guide Steps 40 and 41 (where each group is; instructions 18 and docs standard 15)
- **Template version:** 5

## 1. Overview

The project has two halves that share one Python package. **The analysis** is six Jupyter notebooks that answer four questions about a distributor's customers: who buys alike, who is slipping away, who doesn't fit their label, and where each group is. They first use a small, checkable dataset (440 UCI wholesale customers), then a year of real wholesale sales (Iowa Liquor Sales 2025, 2,243 stores). **The tool** is a FastAPI web app that lets a small wholesale distributor upload a sales export (a CSV) and get the same answers. The file is held in memory only, never on disk. It is free with no accounts, and is planned as its own Coolify app at `segments.schirko.com` (not deployed yet). A static project page is built from the documents for the owner's portfolio at `schirko.com/scott/customer-segmentation/`. The business view is in [Project-Brief.md](Project-Brief.md); the tool's design in [Tool-Design.md](Tool-Design.md).

## 2. Architecture

```mermaid
flowchart LR
    subgraph data["data\\ (downloads and tables built from them)"]
        raw[raw\\: UCI wholesale CSV,<br/>Iowa download, Census zip file]
        processed[processed\\: Iowa store-day,<br/>store-category, stores]
        sample[sample\\: iowa-sample-sales.csv]
    end
    raw -->|scripts\\build_iowa_tables.py| processed
    raw -->|scripts\\make_sample_sales.py| sample
    processed --> pkg
    raw --> pkg
    pkg[segmentation\\ package:<br/>prep, cluster, mix, attrition,<br/>labelcheck, geo, columns,<br/>filecheck, slipping, alike]
    pkg --> nb[notebooks\\ 01 to 06]
    pkg --> app[app\\: FastAPI tool]
    visitor[Visitor's browser] -->|upload a CSV| app
    app --> store[(MemoryStore:<br/>files in memory,<br/>30 idle minutes)]
    sample --> app
    docs[docs\\ and site\\] -->|scripts\\build_site.py| page[Project page on<br/>schirko.com/scott]
```

How to read it: data flows from left to right. The `segmentation` package is shared, so a rule tested in a notebook is the same code the tool runs. The visitor's file only ever sits in the memory store.

| Part | What it does | Where it lives in the code | Runs on |
|---|---|---|---|
| Iowa table builder | Reads the 653 MB Iowa download in pieces, removes exact repeated lines, writes three small tables | `scripts/build_iowa_tables.py`, `segmentation/iowa.py` | The owner's PC (the download isn't in git) |
| Sample builder | Writes the demonstration file: 300 stores, one row per store, day and product group, with a store type guessed from the name, checked against the processed table | `scripts/make_sample_sales.py` | The owner's PC |
| Analysis package | Preparation, clustering, evidence for the number of groups, stability, mix of spend, attrition, label check, maps, column guessing, file check, the tool's answers | `segmentation/` | PC, Claude's workspace, the server |
| Notebooks | The analysis, step by step: 01 prepare, 02 cluster (wholesale); 03 slipping away, 04 buy alike, 05 doesn't fit the label, 06 where each group is (Iowa) | `notebooks/` | The owner's PC, in PyCharm |
| Web tool | Upload, column matching, file check, the answer pages and their downloads, delete now | `app/main.py`, `app/uploads.py`, `app/store.py`, `app/downloads.py`, `app/settings.py`, `app/templates/` | The server (planned); the PC for development |
| Project page build | Turns the documents and `site/` into static pages for the portfolio | `scripts/build_site.py`, `site/` | The owner's PC; output copied to the portfolio |
| Coding baseline checks | Ruff, gitleaks and the notebook check on commit; tests on push; monthly notebook re-run | `.pre-commit-config.yaml`, `baseline/` | The owner's PC |

## 3. Data model

| Table or file | Key fields | Size | Holds personal data? | Where it lives | Backed up by |
|---|---|---|---|---|---|
| `data/raw/wholesale-customers.csv` | Channel, Region, six spend columns | 440 rows | No | git | GitHub (rebuilt from UCI if lost) |
| `data/raw/iowa_liquor_sales_2025_1262_rows.zip` | invoice line: date, store, category, bottles, dollars | 3,044,689 lines, 653 MB | No (businesses) | The owner's PC only (too big for git) | Re-downloaded from the Iowa Data Hub (data/README.md) |
| `data/raw/2025_Gaz_zcta_national.zip` | zip code, latitude, longitude | 33,791 zip codes; read by the tool at start-up, so it ships with the app | No | git | GitHub |
| `data/processed/iowa-store-day.csv.gz` | store_no, ordered_on, dollars | one row per store per order day | No | git | GitHub; rebuilt by `build_iowa_tables.py` |
| `data/processed/iowa-store-category.csv.gz` | store_no, month, category_name, dollars | one row per store, month and category | No | git | As above |
| `data/processed/iowa-stores.csv` | store_no, name, address, zip, county, order days | 2,243 stores | No (public business addresses) | git | As above |
| `data/sample/iowa-sample-sales.csv` | Sold To, Store Type (guessed from the name), Inv Date, Product Group, Ext Price, Bottles, Zip | 80,372 rows for 300 stores and 12 product groups, 7.4 MB | No | git; shipped with the app | GitHub; rebuilt by `make_sample_sales.py` |
| A visitor's upload | Whatever columns their export has; at least customer, date, amount | Up to 50 MB and 1,000,000 rows (settings) | Possibly: their customers' names | **Memory only**, in `MemoryStore`, for 30 minutes after last use, or until "Delete my file now" | **Never backed up or written to disk, by design** (Security.md) |
| Notebook outputs and charts | Saved results inside each `.ipynb` | Six notebooks | No | git | GitHub |

## 4. Interfaces

| Interface | Kind | Sign-in needed | Purpose |
|---|---|---|---|
| `GET /` | Page | No | Start page: what the tool does, "Try the sample", the upload form |
| `POST /upload` | Page (multipart form) | No | Reads the file into memory, guesses the columns, shows the match page |
| `POST /demo` | Page (small form) | No | Holds the shipped sample like an upload |
| `POST /check` | Page (small form: token and columns) | No | The file check: counts, warnings, the month chart |
| `POST /slipping` | Page (small form) | No | Answer: who is slipping away |
| `POST /alike` | Page (small form) | No | Answer: who buys alike (needs a product column) |
| `POST /labels` | Page (small form) | No | Answer: who doesn't fit their label (needs a product and a label column; `segmentation/misfits.py`) |
| `POST /places` | Page (small form) | No | Answer: where each group is (needs a product and a zip code column; `segmentation/places.py`) |
| `POST /slipping.csv`, `POST /alike.csv`, `POST /labels.csv`, `POST /places.csv` | Download (small form) | No | Each answer's full list as a CSV, built in memory from the same result as the page (`app/downloads.py`) |
| `POST /forget` | Page (small form) | No | Deletes the held file at once |
| `GET /robots.txt`, `GET /health` | Text | No | Lets crawlers read the noindex rule; a health check for the server |
| `python scripts/build_iowa_tables.py` | Command | — | Builds the three Iowa tables from the download |
| `python scripts/make_sample_sales.py` | Command | — | Builds the sample file from the download |
| `python scripts/build_site.py` | Command | — | Builds the project page into `SITE_DIR` (from `.env`) |
| `python -m pytest -q` | Command | — | The test suite |
| `python baseline/rerun_notebooks.py` | Command | — | The monthly notebook re-run |
| `uvicorn app.main:app` | Command | — | Runs the tool locally |
| Files read | — | — | `data/` as above; `.env` for `SITE_DIR` (not a secret; git-ignored because it is a local path) |
| Outside services | — | — | None while anything runs. Downloads are made by hand (data/README.md) |

There is no admin page and no sign-in. Settings (`MAX_UPLOAD_MB`, `MAX_ROWS`, `HOLD_MINUTES`, `MAX_HELD_MB`) come from environment variables (`app/settings.py`). No other project calls this one, so there is no Interface Contract.

## 5. Business rules

The calculations and choices the notebooks and the tool apply. Every rule has a test.

| ID | Rule | Where in code | Test that proves it |
|---|---|---|---|
| BR-1 | Spend amounts are logged, then scaled to mean 0 and spread 1, before clustering | `segmentation/prep.py:prepare_features` | `test_prep.py::test_log_matches_hand_calculation`, `test_scaling_matches_hand_calculation` |
| BR-2 | K-means groups are numbered largest first, with fixed seeds (25 starts, seed 42) | `segmentation/cluster.py:fit_kmeans`, `order_by_size` | `test_cluster.py::test_fit_kmeans_recovers_known_groups_largest_first` |
| BR-3 | The number of groups comes from four kinds of evidence (silhouette, spread removed, gap statistic, stability) | `segmentation/cluster.py:scan_k`, `gap_statistic`, `stability` | `test_cluster.py::test_scan_k_silhouette_peaks_at_the_true_number`, `test_gap_statistic_picks_three_for_three_blobs`, `test_stability_is_high_for_clear_groups` |
| BR-4 | Two groupings agree on the share of items placed together, whatever the group numbers | `segmentation/cluster.py:agreement` | `test_cluster.py::test_agreement_ignores_how_groups_are_numbered` |
| BR-5 | Exact repeated Iowa lines are removed (every line from 2025-10-16 appeared twice) | `segmentation/iowa.py:RepeatFilter` | `test_iowa.py::test_repeat_filter_removes_exact_repeats_within_and_across_pieces`, `test_build_gives_the_same_tables_when_every_line_arrives_twice` |
| BR-6 | Customers are grouped by their spending shares, not amounts | `segmentation/mix.py:family_shares` | `test_mix.py::test_family_shares_by_hand`; `test_alike.py::test_size_does_not_decide_the_groups` |
| BR-7 | A customer is on a border when its margin (1 − nearest distance ÷ runner-up distance) is under 0.10 | `segmentation/mix.py:border_margin`, `segmentation/alike.py:BORDER_AT` | `test_labelcheck.py::test_border_margin_by_hand` |
| BR-8 | A label has an expected group when at least 80% of its customers share one | `segmentation/labelcheck.py:expected_groups` | `test_labelcheck.py::test_expected_groups_needs_a_clear_majority` |
| BR-9 | A customer's usual gap is the median of its gaps; lateness is days since ÷ usual gap; on rhythm ≤ 2, overdue ≤ 4, gone quiet above; too new under 6 order days | `segmentation/attrition.py:rhythm` | `test_attrition.py::test_rhythm_measures_gap_and_lateness_by_hand`, `test_status_bands` |
| BR-10 | Buying less: on rhythm, and the latest 13 weeks are 30% or more below the 13 before, after allowing for the market | `segmentation/attrition.py:spend_change`, `segmentation/slipping.py` | `test_attrition.py::test_spend_change_allows_for_the_market`; `test_slipping.py::test_buying_less_only_on_rhythm_and_against_the_market` |
| BR-11 | The tool judges slipping away as of the last date in the file, not today | `segmentation/slipping.py:find_slipping` | `test_slipping.py::test_judged_as_of_the_last_date_in_the_file_not_today` |
| BR-12 | A day whose lines net to zero or below is not an order; it still counts in spend | `segmentation/slipping.py`, `segmentation/alike.py:spend_by_product` | `test_slipping.py::test_a_returns_only_day_is_not_an_order`; `test_alike.py::test_spend_by_product_from_a_file` |
| BR-13 | Small-account floors scale with the visitor's file: buying less ignores a base quarter under 10% of the median customer's; buy alike ignores customers under 7.5% of the median spend or with fewer than 6 order days | `segmentation/slipping.py`, `segmentation/alike.py:find_groups` | `test_slipping.py::test_the_small_account_floor_scales_with_the_amounts`; `test_alike.py::test_who_is_left_out` |
| BR-14 | The tool chooses 2 to 6 groups, leaving out any grouping with a group under 2% of the customers (and never under 5): the best silhouette among those whose worst 5% of 30 resamples match at 0.80 or better, or else the most stable | `segmentation/alike.py:choose_k`, `min_group_size` | `test_alike.py::test_choose_k_takes_the_best_silhouette_that_survives_resampling`, `test_a_grouping_with_a_tiny_group_is_not_chosen` |
| BR-15 | A group leans to a product group at 1.3 times the average customer's share and 5 points above it; no lean is "Broad-range buyers" | `segmentation/alike.py:_names` | `test_alike.py::test_a_lean_must_be_relative_and_material`, `test_three_clear_kinds_are_found_and_named` |
| BR-16 | More than 12 product values: the 11 largest are kept and the rest become "Everything else" | `segmentation/alike.py:_fold_small_groups` | `test_alike.py::test_more_than_twelve_products_keep_the_eleven_largest` |
| BR-17 | Customers are placed by zip code centre, then city, saying which was used; zip+4 is cut to 5 digits | `segmentation/geo.py` | `test_geo.py::test_places_by_zip_then_by_city_and_says_which`, `test_zip_plus_four_is_cut_to_five_digits` |
| BR-18 | Gathering is tested by shuffling group labels (999 shuffles, seed 0), and within kind of business | `segmentation/geo.py` | `test_geo.py::test_clustering_test_finds_a_group_gathered_in_one_town`, `test_shuffling_within_a_kind_removes_a_pattern_that_is_only_the_kind` |
| BR-19 | Columns are guessed from names and contents; the visitor always confirms; each column is used once | `segmentation/columns.py:guess_roles`, `check_mapping` | `test_columns.py::test_contents_overrule_a_misleading_name`, `test_each_column_is_used_once_and_missing_roles_say_so` |
| BR-20 | Amounts read $, commas, parentheses as credits and decimal commas; dates try formats in order, US month-first on ties | `segmentation/columns.py:parse_amounts`, `parse_dates` | `test_columns.py::test_amounts_are_read`, `test_decimal_commas_are_read`, `test_dates_are_read` |
| BR-21 | The file check warns on repeated lines, unreadable values, future dates, missing or odd months (≥1.75× or ≤0.5× the median), under 330 days or under 30 customers | `segmentation/filecheck.py:check_file` | `test_filecheck.py` (10 tests, one per warning) |
| BR-22 | An upload is read into memory only, refused over 50 MB or 1,000,000 rows, and never written to disk or logs | `app/uploads.py:read_file_field`, `read_table` | `test_app.py::test_the_upload_never_touches_the_disk`, `test_a_file_over_the_size_limit_is_refused`, `test_nothing_from_the_file_reaches_the_logs` |
| BR-23 | A held file is deleted 30 minutes after last use or at once on request; all held files together stay under 300 MB (the shared sample doesn't count) | `app/store.py:MemoryStore` | `test_store.py::test_files_expire_after_the_idle_time_and_use_keeps_them`, `test_the_memory_limit_is_kept`; `test_demo.py::test_each_visitor_gets_their_own_token_and_the_sample_is_shared` |
| BR-24 | Every response, crash pages included, carries the noindex and security headers | `app/main.py:with_security_headers`, `ToolApp` | `test_app.py::test_every_response_carries_the_privacy_and_security_headers`, `test_a_crash_shows_a_plain_page_with_the_headers` |
| BR-26 | A download's text cells that start with `=`, `+`, `-`, `@`, a tab or a carriage return get a leading apostrophe; numbers are left alone | `app/downloads.py:safe_cell` | `test_downloads.py::test_text_that_could_be_a_formula_is_made_plain`, `test_a_customer_named_like_a_formula_downloads_as_plain_text` |
| BR-27 | A download holds every customer of the answer, with the same figures as its page; how firmly a customer sits uses one rule for both (under 0.10 could go either way, under 0.30 leans this way, else firmly) | `app/downloads.py`, `segmentation/alike.py:firmness` | `test_downloads.py::test_the_slipping_away_download_has_every_customer_and_the_pages_figures`, `test_the_buy_alike_download_has_every_grouped_customer`, `test_the_border_count_matches_the_page` |
| BR-28 | A customer's label is the one on their latest dated line that has one; blank labels are ignored; customers with more than one label are counted and the page says so | `segmentation/misfits.py:latest_labels` | `test_misfits.py::test_the_latest_label_is_used_and_changes_are_counted` |
| BR-29 | The tool checks a label only when at least 10 grouped customers carry it and 80% of them share one group (the notebooks keep BR-8 without the 10) | `segmentation/misfits.py:MIN_LABEL_CUSTOMERS`, `labelcheck.py:expected_groups(min_customers=)` | `test_misfits.py::test_the_rules_for_fits_misfits_and_not_judged` |
| BR-30 | A grouped customer in another group than its label's typical one does not fit; firmly at a margin of 0.10 or more, "on a border" below | `segmentation/misfits.py:find_misfits` | `test_misfits.py::test_the_rules_for_fits_misfits_and_not_judged`, `test_the_sample_figures_match_notebook_05s_function` |
| BR-31 | A customer's zip code is the latest on their lines; ZIP+4 and ".0" are dropped and 3- or 4-digit codes padded with leading zeros; anything else is no zip code | `segmentation/places.py:clean_zip`, `columns.py:latest_by_customer` | `test_places.py::test_zip_codes_are_cleaned`, `test_lost_leading_zeros_are_put_back` |
| BR-32 | A group is "gathered in particular places" when, of the customers within 10 miles of its members, the share in the same group is reached by no more than 5 in 1,000 of 999 shuffles (p <= 0.005); repeated within labels when the file has them | `segmentation/places.py:gathering_test` (notebook 06's test on neighbour pairs) | `test_places.py::test_the_fast_test_gives_notebook_06s_figures`, `test_the_sample_gathering_matches_notebook_06s_function` |
| BR-33 | The test runs on at most 3,000 customers (a seeded draw) and uses 199 shuffles above a million neighbour pairs; the page says when | `segmentation/places.py:find_places` | `test_places.py` (the sample is under both limits; the caveats are read in code review) |
| BR-34 | A customer outside the middle 96% of customers widened by a quarter on each side is left off the map and counted | `segmentation/places.py:_extent` | `test_places.py::test_a_customer_far_from_the_rest_is_left_off_the_map_and_counted` |
| BR-35 | A zip area is the first three digits of the zip code; at risk means overdue or gone quiet | `segmentation/places.py:_areas`, `AT_RISK` | `test_places.py::test_the_download_and_the_zip_areas_add_up` |
| BR-25 | The project page names IntelliDec LLC in the footer, has no outside scripts, and never overwrites the portfolio's own files | `scripts/build_site.py` | `test_site.py::test_no_personal_details_and_the_footer_names_the_company`, `test_never_touches_the_portfolio_page`, `test_no_external_scripts` |

## 6. Key design decisions

The full reasons are in the Decisions table of [the Development Guide](Beginning-End-Development-Guide.md#5-decisions).

| Decision | Why, in one line | Decisions table row | Learning Guide (if any) |
|---|---|---|---|
| Log, then scale, before clustering amounts | Scaling alone leaves a long tail that decides the groups | 2026-12-12 | Phase 1 sections |
| Choose the number of groups from four kinds of evidence; the tool uses a written rule | No single measure is reliable; nobody is looking when a visitor uploads | 2026-12-12, 2026-12-13 | "The web tool's fifth piece" |
| Group by spending shares, not amounts | Amounts mostly measure size | 2026-12-13 | Phase 2 sections |
| Remove exact repeated Iowa lines | Every line from 2025-10-16 appeared twice | 2026-12-12 | Iowa data section |
| The sales file is held in memory only | Privacy: nothing of a visitor's to lose or leak | 2026-12-17, 2026-12-21 | Tool pieces |
| FastAPI, with its own in-memory upload reader | Product look; the usual reader writes files over 1 MB to disk | 2026-12-17, 2026-12-19 | Tool pieces |
| No JavaScript in the tool's pages | Simple, and the security policy stays strict | 2026-12-19 | — |
| Guess columns from names and contents; the visitor confirms | Exports name columns many ways | 2026-12-21 | Tool pieces |
| Judge slipping away as of the last date in the file | An old export would show everyone gone quiet | Development Guide Step 35 | "The web tool's fourth piece" |
| One small map per group, drawn on the server as SVG, no base map | Colour can only keep three groups apart on a scatter map and the tool finds up to six; one hue per panel works for colour-blind readers and dark mode; no tiles means no outside service and no script | Development Guide Step 40 | "Where each group is" |
| The gathering test runs on neighbour pairs | Notebook 06's full n x n table would need gigabytes for a large file; pairs give identical figures from the same seed | Development Guide Step 40 | "Where each group is" |
| The label check needs 10 customers per label, and the sample's labels are guessed from names | Two or three customers in one group are not a pattern; public data has no account type, and a guessed one that the page names as a guess shows the answer working | Development Guide Step 39 | "Who doesn't fit their label" |
| Downloads are CSV built in memory, with formula cells made plain | Opens anywhere, needs no new package, and nothing of a visitor's is kept; a native Excel file is item 73 | Development Guide Step 38 | "Downloads" |
| Live tool at `segments.schirko.com`, its own Coolify app | The portfolio is static files | 2026-12-18 | — |

## 7. Quality

- **Tests:** `python -m pytest -q` from the project folder. 296 pass at the commit above, in Claude's workspace (Python 3.13). The owner's PC (Python 3.14) runs the same suite, which needs no local-only data. Every business rule above names its test.
- **Coding baseline (docs standard 14, 3.20):** adopted 2026-12-27 (Development Guide Step 37).
  - Pre-commit runs Ruff, gitleaks and the notebook check on commit, and the tests on push.
  - The Ruff rule set is in `pyproject.toml`; tools are in `requirements-dev.txt`; dependencies are pinned in `requirements.txt`.
  - Seeds are fixed in code and named in the notebooks (k-means 42, resampling 0, shuffles 0, sample 2025).
  - Settings are in `app/settings.py` and environment variables.
  - All six notebooks re-run cleanly from scratch, so none is listed under `no_rerun`.
  - The page figures (sample counts, Iowa reproductions) are pinned by tests.
  - **What's left:** nothing. Ruff reports no findings: the 61 found at adoption were all fixed (task 101).
- **Performance and limits:**
  - **Uploads:** 50 MB and 1,000,000 rows by setting.
  - **Reading:** a million-line file takes about 4 seconds per page to read, almost all of it dates (timed 2026-12-24 in Claude's workspace; task 94).
  - **Who buys alike:** 2.7 seconds on Iowa's 2,083 stores.
  - **Notebooks:** all six re-run in 1 minute 53 seconds.
  - Ward's memory grows with the square of the customers, so the tool caps it at 3,000.
- **Security:** see [Security.md](Security.md) (checklist version 3).
- **Local models used:** none. Reviewed 2026-12-16; the tool's explanations are built by code (Decisions, 2026-12-16).

## 8. Known gaps and code review log

### Known gaps

- Not deployed yet: Dockerfile, Coolify app and checks on the live address (tasks 74, 78, 80, 81).
- No rate limit on uploads and the sample (task 71).
- Each answer page re-reads the whole held file (task 94).
- The map page doesn't test whether customers slipping away are gathered (notebook 06 step 6 found they mostly aren't); task 107.
- Zip areas stand in for territories; a visitor's own territory column isn't read yet (task 108).
- Excel files aren't accepted (task 73).

### Code reviews

No code review yet. The first comes from Local-LLM-Lab under IntelliDec Desk's Code-Review-Agreement.md, saved in `docs/code-reviews/`.

| Date | Reviewer | Scope | Worth doing | Already fine | Wrong | Tasks created | Review |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — |
