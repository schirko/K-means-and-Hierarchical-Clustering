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

A good result ends with a line like `119 passed`. Any `failed` or `error` line means something is wrong: copy the output and check the Development Guide for the step that added the failing test.

Run the tests for what changed after each change, and the full suite before each push.

## Build the Iowa tables (Phase 2)

Needed once, and again only if the download changes.

1. Download the 2025 file as described in `data\README.md` and leave the zip in `data\raw`.
2. In PyCharm's Terminal:

```powershell
.venv\Scripts\activate
python scripts\build_iowa_tables.py
```

It prints a progress line every 200,000 lines and takes a few minutes. It needs about 1 GB of free memory.

How to tell it worked: four files appear in `data\processed`, and the report ends with two checks that both read `PASSED`. The first says no month looks unusual; the second says the tables add up to the lines kept. A `WARNING` or `FAILED` means do not use the tables until the cause is understood.

For the 2025 download, expect about 553,000 repeats removed, all in October to December. That is a known fault in the state's file, described in `data\README.md`.

## What the code folders are

| Folder | Contents |
|---|---|
| `segmentation\` | The project's Python code |
| `tests\` | The tests |
| `data\raw\` | Data files as downloaded, never edited by hand |
| `data\processed\` | Tables built from the raw files by the project's scripts |
| `scripts\` | Commands run from the Terminal |
| `notebooks\` | Jupyter notebooks (added in Milestone 3) |
| `docs\` | Project documents |
| `r-original\` | Earlier assignment files, kept locally and not in git |

## Run a notebook in PyCharm

1. In the Project panel on the left, open the `notebooks` folder and double-click a notebook. Run them in order: `01-explore-and-prepare.ipynb`, `02-cluster-the-customers.ipynb`, `03-customers-slipping-away.ipynb`, `04-customers-who-buy-alike.ipynb`, `05-customers-who-do-not-fit-their-label.ipynb`, then `06-where-each-group-is.ipynb`. Notebooks 3 to 6 need the Iowa tables in `data\processed`, and notebook 6 also needs the Census zip code file in `data\raw`. All of these are in the repository.
2. If PyCharm asks which interpreter or Jupyter server to use, choose the project's `.venv` (the managed server is fine).
3. Click **Run All** in the notebook toolbar (the double green arrow). The first run takes a little longer while the Jupyter server starts.
4. Scroll down as it runs. Each code cell shows its result underneath, followed by the explanation.

How to tell it worked:
- No cell shows a red error.
- Notebook 1: Step 1 prints `Check against UCI's published figures: PASSED`, and six charts appear (two explaining the methods on made-up shops, then two sets of six histograms, a bar chart and a correlation grid).
- Notebook 2: Step 1 prints `Number of groups the gap statistic rule picks: 2`, Step 2 lists 252 and 188 customers, and four charts appear (a panel of four, a scatter of dots, a tree and a stacked bar chart). Step 1 takes the longest, up to a minute, because it clusters the data several hundred times.
- Notebook 3: Step 0 prints `Stores: 2,243` and `Dollars: 424,814,286`, three charts appear (monthly sales, how often stores order, and what each group did next), and several tables follow. It runs in a few seconds.
- Notebook 4: Step 1 prints `Stores grouped: 2,085`, Step 2 prints `Number of groups the gap statistic rule picks: None` (that is expected and explained in the notebook), and Step 3 lists groups of 1,075, 793 and 217 stores. Two charts appear. Step 2 takes the longest, a minute or two.
- Notebook 5: Step 0 lists groups of 1,075, 793 and 217, Step 1 prints `Stores with a margin under 0.10: 242 of 2,085`, and Step 3 prints `Do not fit: 175 (12%), of which firm: 132`. One chart appears. It runs in a few seconds.
- Notebook 6: Step 1 prints `placed by zip code    2,237` and `Placed stores that fall inside Iowa's bounds: 2,242 of 2,242`, and Step 4 prints `hold 142 of 217 of them (65%)`. Three charts appear. Steps 3 and 6 shuffle labels 999 times, so allow up to a minute.

If a cell fails with `ModuleNotFoundError`, the notebook is not using the `.venv` interpreter. Check Settings > Project > Python Interpreter, then restart the notebook's kernel.

Running a notebook rewrites the results stored inside the file, so git shows it as changed afterwards. That is normal. Commit it when the results are the ones to keep.

## Upkeep

Recurring jobs. Each one done is logged in the Development Guide's change log.

| How often | Job | How |
|---|---|---|
| Monthly | Check for package updates and security fixes | `pip list --outdated`; update one package at a time in `requirements.txt`, run the full test suite, and re-run the notebooks if a numerical package changed |
| Monthly | Confirm the repository still restores | Clone it into an empty folder and run the tests (Disaster-Recovery.md, Restore tests) |
| Quarterly | Check the three data downloads still exist at their addresses | Open each address in `data\README.md` |
| Yearly | Look for a newer Census zip code file | The Census gazetteer page; if a newer year exists, decide whether to switch (item 54) |
| Yearly | Review the goals in Project-Brief.md | Compare with what happened; update the brief |
| Once the tool is live: quarterly | Check the HTTPS certificate, the domain's renewal date and the noindex header | Coolify, the registrar, and a request to the live address |

## Not yet written

These sections are added as the milestones are built:

- Getting the Phase 2 data (Milestone 5)
- Running the segmentation tool (Milestone 10)

---
IntelliDec LLC
