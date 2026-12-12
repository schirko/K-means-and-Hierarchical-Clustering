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

A good result ends with a line like `31 passed`. Any `failed` or `error` line means something is wrong: copy the output and check the Development Guide for the step that added the failing test.

Run the tests for what changed after each change, and the full suite before each push.

## What the code folders are

| Folder | Contents |
|---|---|
| `segmentation\` | The project's Python code |
| `tests\` | The tests |
| `data\raw\` | Data files as downloaded, never edited by hand |
| `notebooks\` | Jupyter notebooks (added in Milestone 3) |
| `docs\` | Project documents |
| `r-original\` | Earlier assignment files, kept locally and not in git |

## Run a notebook in PyCharm

1. In the Project panel on the left, open the `notebooks` folder and double-click a notebook. Run them in order: `01-explore-and-prepare.ipynb`, then `02-cluster-the-customers.ipynb`.
2. If PyCharm asks which interpreter or Jupyter server to use, choose the project's `.venv` (the managed server is fine).
3. Click **Run All** in the notebook toolbar (the double green arrow). The first run takes a little longer while the Jupyter server starts.
4. Scroll down as it runs. Each code cell shows its result underneath, followed by the explanation.

How to tell it worked:
- No cell shows a red error.
- Notebook 1: Step 1 prints `Check against UCI's published figures: PASSED`, and six charts appear (two explaining the methods on made-up shops, then two sets of six histograms, a bar chart and a correlation grid).
- Notebook 2: Step 1 prints `Number of groups the gap statistic rule picks: 2`, Step 2 lists 252 and 188 customers, and four charts appear (a panel of four, a scatter of dots, a tree and a stacked bar chart). Step 1 takes the longest, up to a minute, because it clusters the data several hundred times.

If a cell fails with `ModuleNotFoundError`, the notebook is not using the `.venv` interpreter. Check Settings > Project > Python Interpreter, then restart the notebook's kernel.

Running a notebook rewrites the results stored inside the file, so git shows it as changed afterwards. That is normal. Commit it when the results are the ones to keep.

## Not yet written

These sections are added as the milestones are built:

- Getting the Phase 2 data (Milestone 5)
- Running the segmentation tool (Milestone 10)

---
IntelliDec LLC
