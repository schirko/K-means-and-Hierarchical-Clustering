# K-means and Hierarchical Clustering

Customer segmentation with k-means and hierarchical clustering, built in three phases: from a small, checkable dataset to real transaction data to a working tool.

## The plan

| Phase | What it delivers | Status |
|---|---|---|
| 1 | 440 wholesale customers segmented step by step: data preparation, choice of the number of groups, two clustering methods compared, groups described in business terms | In progress |
| 2 | Segmentation of real transaction data, with a geographic angle, more methods and stability testing | Planned |
| 3 | A customer segmentation tool: upload a sales file, get segments explained in plain language | Planned |

Progress is tracked in [docs/Site-Milestones.md](docs/Site-Milestones.md). The full record of what was built and why is in [docs/Beginning-End-Development-Guide.md](docs/Beginning-End-Development-Guide.md).

## Notebooks

| Notebook | What it covers |
|---|---|
| [01-explore-and-prepare](notebooks/01-explore-and-prepare.ipynb) | The data, the two things that would distort clustering, and how they are fixed |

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
