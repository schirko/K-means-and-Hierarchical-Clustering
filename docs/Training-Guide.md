# Training Guide — K-means and Hierarchical Clustering

Step-by-step instructions to get the project working from a known-good state.

## What you need

- Windows PC with PyCharm and Git installed
- A GitHub account with access to the repository

## Set up from the repository

In a terminal, in the folder where projects are kept:

```powershell
git clone https://github.com/schirko/K-means-and-Hierarchical-Clustering.git
cd K-means-and-Hierarchical-Clustering
python -m venv .venv
.venv\Scripts\activate
```

Then open the folder in PyCharm (File > Open) and confirm the interpreter is the `.venv` one (Settings > Project > Python Interpreter).

## Install the packages

In PyCharm's Terminal, from the project folder:

```powershell
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

This takes a few minutes the first time. It installs the exact versions listed in `requirements.txt`.

## Run the tests

```powershell
.venv\Scripts\activate
python -m pytest
```

A good result ends with a line like `14 passed`. Any `failed` or `error` line means something is wrong: copy the output and check the Development Guide for the step that added the failing test.

Run the tests for what changed after each change, and the full suite before each push.

## What the code folders are

| Folder | Contents |
|---|---|
| `segmentation\` | The project's Python code |
| `tests\` | The tests |
| `data\raw\` | Data files as downloaded, never edited by hand |
| `notebooks\` | Jupyter notebooks (added in Milestone 3) |
| `docs\` | Project documents |
| `r-original\` | The college R files, kept locally and not in git |

## Not yet written

These sections are added as the milestones are built:

- Running the notebooks in PyCharm (Milestone 3)
- Getting the Phase 2 data (Milestone 5)
- Running the segmentation tool (Milestone 10)

---
IntelliDec LLC
