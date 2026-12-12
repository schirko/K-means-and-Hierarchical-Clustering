# K-means and Hierarchical Clustering

Customer segmentation with k-means and hierarchical clustering, built in three phases: from a small, checkable dataset to real transaction data to a working tool.

## The plan

| Phase | What it delivers | Status |
|---|---|---|
| 1 | 440 wholesale customers segmented step by step: data preparation, choice of the number of groups, two clustering methods compared, groups described in business terms | In progress |
| 2 | Segmentation of real transaction data, with a geographic angle, more methods and stability testing | Planned |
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

## Notebooks

| Notebook | What it covers |
|---|---|
| [01-explore-and-prepare](notebooks/01-explore-and-prepare.ipynb) | What k-means and hierarchical clustering are, then the data, the two things that would distort clustering, and how they are fixed |
| [02-cluster-the-customers](notebooks/02-cluster-the-customers.ipynb) | How many groups the data supports, k-means and hierarchical clustering compared, the groups described and checked |

Each step in a notebook follows the same pattern: what we are looking for, the code and its result, how to read it, what it means, and what's next and why.

## Run it

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
```

Then open a notebook from the `notebooks` folder. Full instructions are in [docs/Training-Guide.md](docs/Training-Guide.md).

## Documents

All project documents are in the `docs/` folder. Start with the Learning Guide for a plain-language overview.

## Data credit

Wholesale customers dataset, UCI Machine Learning Repository, licensed CC BY 4.0: https://archive.ics.uci.edu/dataset/292/wholesale+customers. Details in [data/README.md](data/README.md).

---
IntelliDec LLC
