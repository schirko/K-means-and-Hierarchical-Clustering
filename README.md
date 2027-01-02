# K-means and Hierarchical Clustering

Customer segmentation with k-means and hierarchical clustering, built in three phases: from a small, checkable dataset to real transaction data to a working tool.

## The plan

| Phase | What it delivers | Status |
|---|---|---|
| 1 | 440 wholesale customers segmented step by step: data preparation, choice of the number of groups, two clustering methods compared, groups described in business terms | Done |
| 2 | A wholesaler's real transactions (Iowa Liquor Sales, 2.49 million invoice lines, 2,243 stores): which customers are slipping away, which buy alike, where they are | Done |
| 3 | A customer segmentation tool: upload a sales file, get segments explained in plain language | Planned |

Progress is tracked in [docs/Site-Milestones.md](docs/Site-Milestones.md). The full record of what was built and why is in [docs/Beginning-End-Development-Guide.md](docs/Beginning-End-Development-Guide.md).

## Phase 1 result

The 440 customers fall into two groups, defined by what they buy.

| Group | Customers | Share of spend | Buys | Mostly |
|---|---|---|---|---|
| Fresh-and-frozen buyers | 252 (57%) | 42% | Fresh and frozen produce, little else | Hotels, restaurants, cafes (97%) |
| Shelf-goods buyers | 188 (43%) | 58% | Grocery, milk, detergents and paper, in volume | Retailers (71%) |

Why it can be trusted: four kinds of evidence on the number of groups agree on two; k-means and Ward hierarchical clustering place 90% of customers the same way; the groups match the sales channel for 86% of customers, though the method never saw it; and redrawing the customer list 100 times gives nearly the same groups each time.

The limit: the groups overlap (silhouette 0.29). About one customer in ten sits near the border.

## Phase 2 results

- **A fault found in the source data.** The state's 2025 file holds every invoice line twice from 16 October onward. It was noticed as an implausible jump in monthly sales, proven by a parity test (every count was even from that date), and removed in the build. See [docs/Beginning-End-Development-Guide.md](docs/Beginning-End-Development-Guide.md), Step 18.
- **Customers slipping away.** Measuring each store's wait against its own ordering rhythm found nearly the same stores that went on to stop as a fixed "no order in 21 days" rule, with 16 to 56 fewer false alarms. Stores flagged as overdue were many times more likely to stop than stores on rhythm.
- **Customers who buy alike.** Three groups by the make-up of each store's spend: whiskey-liqueur buyers (1,075 stores, mostly convenience stores), broad-range buyers (793 stores, 75% of spend) and tequila-and-brandy buyers (217 stores, concentrated in the larger cities). K-means and Ward agree on 86% of stores, 91% of stores stay in the same group across both halves of the year, and the groups differ on store type, bottle size and price, none of which the method was shown.
- **Customers who do not fit their label.** Each store gets a margin saying how firmly it sits in its group; stores with a low margin are the ones a second method places differently and the ones that change group over time. Of 1,447 stores whose kind of business has a typical group, 88% fit it and 132 clearly do not, including 54 convenience stores that buy like tequila-and-brandy buyers and spend over two and a half times the convenience-store norm.
- **Where each group is.** 2,242 of 2,243 stores were placed on a map from their zip code using a public Census file. Tequila-and-brandy buyers are strongly gathered: three times as many same-group neighbours within 5 miles as chance gives, with six cities holding 65% of them. Neighbouring cities differ sharply (Waterloo 58%, Cedar Falls none). Customers slipping away, by contrast, are spread across the state.

## Notebooks

| Notebook | What it covers |
|---|---|
| [01-explore-and-prepare](notebooks/01-explore-and-prepare.ipynb) | What k-means and hierarchical clustering are, then the data, the two things that would distort clustering, and how they are fixed |
| [02-cluster-the-customers](notebooks/02-cluster-the-customers.ipynb) | How many groups the data supports, k-means and hierarchical clustering compared, the groups described and checked |
| [03-customers-slipping-away](notebooks/03-customers-slipping-away.ipynb) | Two warning signs for customers who stop or shrink, each tested against what those customers did in the following three months |
| [04-customers-who-buy-alike](notebooks/04-customers-who-buy-alike.ipynb) | 2,085 stores grouped by what they buy, checked with a second method, three outside measures and a half-year comparison |
| [05-customers-who-do-not-fit-their-label](notebooks/05-customers-who-do-not-fit-their-label.ipynb) | A tested measure of how firmly each store sits in its group, and the stores whose kind of business and buying disagree |
| [06-where-each-group-is](notebooks/06-where-each-group-is.ipynb) | Stores placed on a map from their zip codes; a test of whether each group, and the customers slipping away, are gathered in places |

Each step in a notebook follows the same pattern: what we are looking for, the code and its result, how to read it, what it means, and what's next and why.

## Run it

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
python -m pre_commit install
python -m pytest
```

Then open a notebook from the `notebooks` folder. Full instructions are in [docs/Training-Guide.md](docs/Training-Guide.md).

## The web tool

The tool is being built in `app/` (FastAPI). Today a visitor uploads a sales file (or tries the built-in sample), confirms which column holds what, gets a file check and four answers (who is slipping away; who buys alike, when the file has a product column; who doesn't fit their label, when it also has the customer's own label; and where each group is, when it has zip codes, with a map per group drawn on the server), each downloadable as a CSV; the file is held in memory only and deleted after 30 idle minutes or on request. Press **Try the sample** on the start page to see it work without uploading anything (a year of orders from 300 Iowa liquor stores, made from public data). Run it with `uvicorn app.main:app --reload`; details in [docs/Training-Guide.md](docs/Training-Guide.md).

## Project page

A page for the owner's portfolio is generated from the notebooks and documents by `scripts/build_site.py`. How to build and publish it is in [docs/Training-Guide.md](docs/Training-Guide.md).

## Documents

All project documents are in the `docs/` folder. Start with the Learning Guide for a plain-language overview.

## Data credit

Wholesale customers dataset, UCI Machine Learning Repository, licensed CC BY 4.0: https://archive.ics.uci.edu/dataset/292/wholesale+customers. Details in [data/README.md](data/README.md).

Iowa Liquor Sales, Iowa Department of Revenue, published on the Iowa Data Hub, licensed CC BY 4.0. The tables in `data/processed` are derived from it; repeated lines were removed (see [data/README.md](data/README.md)).

Zip code centre points: U.S. Census Bureau, 2025 Gazetteer Files (ZIP Code Tabulation Areas), public domain.

---
IntelliDec LLC
