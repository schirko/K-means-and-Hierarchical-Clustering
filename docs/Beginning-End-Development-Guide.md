# Beginning-to-End Development Guide — K-means and Hierarchical Clustering

The main record of this project: every step, what was built, why, and how it was checked. The change log is at the end.

## 1. Purpose

Build a customer segmentation project around k-means and hierarchical clustering that serves three goals: learning, a professional portfolio piece, and a business product under IntelliDec LLC. The idea began as a 2020 graduate-school assignment on the same dataset. This project is a fresh build that does the analysis properly; it does not reproduce the assignment.

### The goal, stated plainly

Build a customer segmentation tool: a small business uploads its sales records and gets back its customers sorted into groups, each described in plain language with suggested actions. The three phases are the route to it. Phase 1 proves the method on a small dataset where the answer can be checked. Phase 2 applies it to real transactions over time, with locations. Phase 3 builds the tool on that tested pipeline.

### How the goal was set, and two cautions (recorded 2026-12-12)

- **The goal began as a proposal from Claude.** The owner asked how to make an earlier assignment into a much bigger project. Claude proposed the three phases ending in a tool, and the owner agreed. On 2026-12-12 the owner was asked directly whether the tool should stay as the end point, and confirmed that it does.
- **The business case was thin.** Until 2026-12-12 nothing recorded who would use the tool, what they would pay for, or what it would do better than existing products. The owner asked for that to be researched before the Phase 2 dataset is chosen. The result is in Market-Research.md and summarized in Step 12.

## 2. Starting point and working rules

**The data for Phase 1.** The UCI Wholesale Customers dataset: 440 customers of a wholesale distributor in Portugal, with annual spending in six product categories (Fresh, Milk, Grocery, Frozen, Detergents_Paper, Delicassen) plus Channel and Region labels. It is small enough that results can be checked by hand.

**Working rules for the analysis.** These hold for every notebook and, later, the tool.

| # | Rule | Why |
|---|---|---|
| 1 | Models run only on the output of `prepare_features` | Clustering measures distance. Unscaled columns and long tails distort distance, so the prepared table is the only one a model may see |
| 2 | Log first, then scale | Scaling a column that still has a long tail leaves the tail in place |
| 3 | The number of groups is chosen from several kinds of evidence | Within-group spread always falls as groups are added, so it cannot pick a winner alone. Elbow, silhouette, gap statistic and stability are weighed together |
| 4 | Every method is named exactly as run | A linkage or distance named in the text must be the one in the code |
| 5 | Every notebook runs top to bottom from a clean start | A notebook that only works in the order its author happened to run it cannot be trusted or handed over |
| 6 | Label columns are held out of clustering and used as an outside check | Category codes are not distances, and a held-out label is independent evidence that the groups are real |

## 3. The plan

Agreed 2026-12-11.

- **Phase 1: segment the wholesale customers properly.** Notebook 1 explores and prepares the data. Notebook 2 chooses the number of groups, runs k-means and hierarchical clustering, compares them and describes the groups in business terms.
- **Phase 2: real transaction data.** Tens of thousands of customers, features built from buying behaviour (recency, frequency, spend) and location, more methods (Gaussian mixtures, DBSCAN), and a stability test that checks whether segments survive resampling. The geographic angle is included.
- **Phase 3: a customer segmentation tool.** A small business uploads a sales file and gets segments described in plain language with suggested actions.

**Why this order.** Phase 1 is small and proves the method on data where the right answer can be checked by hand. Phase 2 is where the portfolio value is. Phase 3 is the largest piece and depends on the Phase 2 pipeline.

**Known risks.**
- Customer segmentation is a common portfolio topic. Stability testing, geography and a working tool are what set this one apart.
- Phase 3 is a real product with hosting, upload handling and security work.
- The candidate Phase 2 dataset (Olist Brazilian e-commerce, about 100,000 orders with zip-code coordinates) has an unconfirmed licence. See Enhancements-and-Bugs.md item 13.

## 4. Tech stack and outside services

Added 2026-12-18 when the project adopted the documents standard, version 9.

| Part | What is used | Notes |
|---|---|---|
| Language | Python 3.14 on the project PC; Python 3.13 in Claude's build workspace | Both run the full test suite |
| Analysis packages | numpy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, scipy 1.18.1, matplotlib 3.11.2, seaborn 0.13.2 | Pinned exactly in `requirements.txt` |
| Notebooks and tests | jupyter 1.1.1 (run in PyCharm), pytest 9.2.0, httpx2 2.18.1, nbformat 5.11.1, nbclient 0.11.0, ipykernel 7.4.0 | In `requirements-dev.txt` since 2026-12-27, so the deployed app never installs them |
| Coding baseline tools | Ruff 0.17.8, pre-commit 4.7.0, pip-audit 2.10.1 (in `requirements-dev.txt`); gitleaks 8.30.1 or later, installed on the PC as a program | Adopted 2026-12-27 (Step 37); Technical-Design.md section 7 |
| Tool framework | FastAPI 0.168.4 (0.168.3 until 2026-12-22) (with Starlette 1.11.2 and Pydantic 2.14.4), uvicorn 0.58.0, Jinja2 3.1.6, python-multipart 0.0.37; tests use httpx2 2.18.1 | Pinned 2026-12-19; Pydantic's compiled part has a Windows wheel for Python 3.14, checked before pinning |
| Code hosting | GitHub, public repository | See Disaster-Recovery.md |
| Project page (planned) | The portfolio at schirko.com/scott/customer-segmentation, static files served by the Schirko site | Rules in Tool-Design.md |
| Live tool hosting (planned) | Its own Coolify app on the owner's VPS at segments.schirko.com | Decided 2026-12-18; recorded in Disaster-Recovery.md when created |

**Outside services and data.** No outside service is called while anything runs. The data comes from three downloads (UCI wholesale customers, Iowa Liquor Sales 2025, the Census 2025 zip code file), listed with their licences in `data\README.md` and Disaster-Recovery.md. No keys or accounts are needed beyond GitHub.

**Data sources.** Added 2026-12-27 (docs standard 12, 3.3). Full details, and how each was checked, in `data\README.md`.

| Dataset | Source | Terms or licence | Downloaded | Used for |
|---|---|---|---|---|
| Wholesale customers (440 customers) | [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/292/wholesale+customers), via the `datasetsICR` package on CRAN | CC BY 4.0 | 2026-12-12 | Phase 1: notebooks 01 and 02 |
| Iowa Liquor Sales 2025 (3,044,689 lines) | [Iowa Data Hub, Iowa Department of Revenue](https://data.iowa.gov/catalog/dataset/1262) | CC BY 4.0 | 2026-12-12 | Phase 2: the processed tables, notebooks 03 to 06, the tool's sample |
| 2025 Gazetteer, zip code areas (33,791) | [U.S. Census Bureau](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/) | Public domain (US government work) | 2026-12-14 | Notebook 06: placing stores by zip code |

**Local AI models.** None used. Reviewed 2026-12-16: an embedding model for grouping product names and a language model for sorting store names into kinds of business were proposed as optional notebooks and not yet started. Any model used later is recorded here: which one, why, and how it was tested.

## 5. Decisions

Added 2026-12-18. One row per significant choice. The first rows were written down at the time in the Steps below; "Not recorded" marks what was not.

| Date | Decision | Options considered | Why | Revisit if |
|---|---|---|---|---|
| 2026-12-11 | A new repository without the earlier assignment | Reuse the Using-R repository; start a new one | The earlier files carry the owner's name; a fresh history keeps them out | — |
| 2026-12-11 | Three phases: a small checkable dataset, real transaction data, a tool | Not recorded | Prove the method where answers can be checked by hand before scaling up | — |
| 2026-12-12 | Do the analysis properly, not reproduce the earlier assignment | Reproduce then correct; start clean | The owner's direction: the project is to do it right | — |
| 2026-12-12 | Log, then scale, before clustering amounts | Scale only; log then scale | Scaling leaves a long tail in place | A dataset without long tails |
| 2026-12-12 | Choose the number of groups from four kinds of evidence | Elbow alone; several measures | No single measure can pick a winner | — |
| 2026-12-12 | Audience: small wholesale distributors | A general upload tool; online shops; distributors | General tools already exist for little or nothing; distributors are underserved (Market-Research.md) | Distributor conversations (item 28) say otherwise |
| 2026-12-12 | Phase 2 data: Iowa Liquor Sales 2025 | Olist (non-commercial licence, ruled out); Iowa | Store-level wholesale invoices, zip codes, CC BY 4.0 | — |
| 2026-12-12 | Build "slipping away" first | Any order of the four questions | A sales manager can act on it the same day | — |
| 2026-12-12 | Remove exact repeated lines from the Iowa file | Keep; remove | Every line from 2025-10-16 was repeated; proven by even line counts | A new download without repeats (item 38) |
| 2026-12-13 | Group Iowa stores by their spending shares, not amounts | Amounts; shares | Amounts mostly measure store size | — |
| 2026-12-13 | Three groups for the Iowa stores | 2 to 8 | Stability, agreement with Ward and readable profiles; the gap statistic abstained | A second year of data (item 39) |
| 2026-12-14 | A store is on a border below a margin of 0.10; a label has an expected group at 80% | Other cut-offs | Tested against two independent signs of a shaky placement | Settings in the tool (item 48) |
| 2026-12-14 | Place customers by zip code centre | Geocoding addresses; zip centres | Works in any state, no outside service, no address leaves the computer | Delivery routing is wanted (item 51) |
| 2026-12-16 | No AI-written explanations in the tool | Model-written text; text built by code | Explanations carry numbers people act on; models can be confidently wrong | — |
| 2026-12-17 | The sales file is held in memory only | Hosted and stored; hosted in memory; in the browser; installed program | Simplest privacy promise to keep | Distributors say the upload stops them (item 57) |
| 2026-12-17 | First version free, no accounts or payment | Build accounts and billing first | Show it before building the costliest parts | Distributors ask to pay |
| 2026-12-17 | Build the tool with FastAPI | Streamlit (recommended); FastAPI | Product look, same framework as the owner's other apps, a base for accounts later (owner's choice) | — |
| 2026-12-17 | Project page on the owner's portfolio | Own domain; portfolio | Shown to employers alongside the owner's other work | The tool becomes a business |
| 2026-12-18 | Live tool at segments.schirko.com, its own Coolify app | A subdomain; a path under /scott/ | Keeps the tool and the portfolio independent; the portfolio's protections only cover its own app | — |
| 2026-12-18 | One portfolio card, in Data Science Projects | One card; a separate Live Sites card | Live Sites is for businesses the owner runs | The tool becomes a business |
| 2026-12-18 | Footer: "an IntelliDec LLC project" | Under Cornerpost Labs; IntelliDec LLC alone | Owner's choice | — |
| 2026-12-19 | The app reads uploads itself, into memory | FastAPI's usual upload handling; its own reader | The usual handling writes files over 1 MB to disk, which breaks the promise | A future framework version keeps uploads in memory |
| 2026-12-19 | CSV only in the first version | CSV; CSV and Excel | Reading Excel safely needs its own care (item 73); CSV covers every system's export | Distributors mostly have Excel files |
| 2026-12-21 | Hold an uploaded file in memory between pages, for up to 30 idle minutes, with "Delete my file now" | Re-upload on every page; hold in memory; store on disk | Matching the columns needs a second page; this is what decision 1 (2026-12-17) already allowed; disk was ruled out | Visitors ask for files to be kept longer |
| 2026-12-21 | Guess columns from names and contents; the visitor always confirms | Ask for every column; guess silently | A good guess saves time; a silent guess could be wrong without anyone noticing | — |
| 2026-12-21 | The project is a "business" in the documents standard's sense | Project; business | The tool serves the public at segments.schirko.com | — |
| 2026-12-19 | No JavaScript in the tool's pages so far | Plain HTML forms; a script-driven interface | Simpler, safer under a strict Content-Security-Policy, works everywhere | A page needs interaction that forms cannot give |

## 6. Steps completed

### Step 1 — Connect the PyCharm project to GitHub (2026-12-11)

**What was done.**
1. Inspected the local folder: only `.idea`, `.venv` and PyCharm's sample `main.py`; no git repository.
2. Added `.gitignore` covering the virtual environment, Python caches, PyCharm settings, R session files, `.env` files and OS clutter.
3. First connected to the existing repo `K-means-and-Hierarchical-Clustering-Using-R` and pulled its two files. Pushed the `.gitignore` there.
4. Decision: start a new repo, `K-means-and-Hierarchical-Clustering`, without the R name or files, and leave the old repo as the original.
5. Removed the local `.git`, moved the two college files into `r-original\` (ignored by git), ran `git init -b main`, added the new remote, committed `.gitignore` and pushed.

**Why.** The new project is Python and will outgrow the "Using R" name. Keeping the old repo separate preserves the college version as its own before-and-after reference. A clean history keeps the college files, which carry the author's name, out of the new repo.

**How it was checked.**
- `git push -u origin main` reported the branch tracking `origin/main`.
- `git status` reported "up to date with origin/main" and a clean working tree.
- The local folder listing showed `.git`, `.gitignore`, `.idea`, `.venv` and `r-original` only.

**Snags.** The first push to the new address failed with "repository not found" because the repo had not been created on GitHub yet. Creating it (empty, no README) fixed it.

### Step 2 — Agree the plan (2026-12-11)

Read the 2020 assignment files for background and agreed the three-phase plan in section 3.

### Step 3 — Docs folder and README (2026-12-11)

Created `README.md` and the `docs\` folder with the standard documents. Documents for later phases are short for now and say what they will cover; they are filled in as each milestone is built.

**How it was checked.** Each file was written to the project folder and the folder listing confirmed all files present. Dataset facts were checked against the UCI page on 2026-12-11: 440 instances, licence CC BY 4.0.

### Step 4 — Python environment, first code and tests (2026-12-11, Milestone 2)

**What was built.**

| File | What it is |
|---|---|
| `requirements.txt` | The packages the project needs, pinned to exact versions |
| `pytest.ini` | Tells pytest where the tests are and how to find the project code |
| `segmentation\prep.py` | Prepares spending data for clustering: keeps the six spend columns, optionally takes the log, then standardizes |
| `segmentation\data.py` | Loads the UCI wholesale data from `data\raw\`, downloading it once if it is not there |
| `tests\test_prep.py` | 12 tests of the preparation code |
| `tests\test_data.py` | 2 tests of the loader (no network needed) |

**Why.**
- Preparation is the step most easily got wrong in clustering work: it is easy to scale a copy of the data and then model the original. Putting it in one tested function means every notebook and, later, the tool use the same checked code.
- `prepare_features` refuses bad input (missing columns, missing values, negative spend, a column with one value) instead of silently producing wrong numbers.
- Exact version pins mean the environment can be rebuilt the same way later.
- The tests use three-customer tables so each expected value can be worked out by hand. One test shows the reason for the log step: with one very large customer, two ordinary customers look identical without the log and distinct with it.

**Package versions** (latest available on 2026-12-11): numpy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, scipy 1.18.1, matplotlib 3.11.2, seaborn 0.13.2, jupyter 1.1.1, pytest 9.2.0.

**A detail worth knowing.** scikit-learn standardizes with the population standard deviation (divide by n). R's `scale()` divides by n - 1. With 440 customers the two differ by about 0.1 percent, so results from the two tools will not match to the last digit.

**How it was checked.**
- All 14 tests passed in the build environment (Python 3.13.18) with the pinned versions installed.
- Checked 2026-12-12 on the project PC (Python 3.14.7): the pytest record in the project folder lists all 14 tests and no failures from the latest run. The same 14 tests also passed on a fresh clone of the public repo in the build environment. Milestone 2 is Done.
- Not yet checked: the download path in `data.py`. The build environment cannot reach the UCI site. It is exercised the first time the Phase 1 notebook runs (item 18).

### Step 5 — Remove a personal email address from the public history (2026-12-11 to 2026-12-12)

**What was found.** The repository is public. Git stamps every commit with an author name and email, and the commits pushed so far carried a personal email address. GitHub's "Keep my email addresses private" setting was already on, but it only covers actions taken on the GitHub website; commits made on the PC use git's own setting.

**What was done.**
1. Set git's global author name to the GitHub username and its email to the GitHub noreply address.
2. Re-stamped every commit with `git rebase -r --root --exec "git commit --amend --no-edit --reset-author"`.
3. Replaced the history on GitHub with `git push --force`.

**Snags, and what they taught.**
- First attempt: the address given to git was the personal one again, so nothing changed. The check step (`git config user.email`) is there to catch this before the push.
- Second attempt: the instruction's placeholder text was pasted in as the address. Instructions for a value the reader must supply now give the exact value where it can be worked out, or name the placeholder in capitals and say to replace it.
- GitHub's noreply address has the form `ID+username@users.noreply.github.com` for accounts created after mid-2017.

**Trade-off accepted.** Force-pushing replaces history. That is safe on a new single-user repository. GitHub may keep the replaced commits reachable by their old IDs for a time; deleting and recreating the repository would remove them fully and was not done.

**How it was checked.** A fresh clone of the public repository on 2026-12-12 showed the noreply address as both author and committer on all 4 commits, and a search of the files for the old address found nothing. The 14 tests passed on that clone.

### Step 6 — Change of direction for Phase 1 (2026-12-12)

**Decision.** Phase 1 was first planned as a before-and-after: reproduce the 2020 assignment in Python, then correct it. That was dropped. The project is not about the assignment; it is about doing the analysis properly. Milestones 3 and 4 were reworded to match (the numbers did not change): Milestone 3 is now notebook 1, explore and prepare; Milestone 4 is notebook 2, the clustering.

**What changed in the docs.** The review of the assignment in section 2 was replaced by the working rules that came out of it. The README no longer describes or links to the assignment.

**Trade-off.** A before-and-after makes a good story about growth. A clean build is simpler to follow, keeps the focus on the method, and has nothing in it that needs explaining away.

### Step 7 — Notebook 1: explore and prepare the data (2026-12-12, Milestone 3)

**What was built.**

| File | What it is |
|---|---|
| `notebooks\01-explore-and-prepare.ipynb` | The first notebook, eight steps |
| `data\raw\wholesale-customers.csv` | The dataset, 440 rows |
| `data\README.md` | Where the data came from, its licence and how it was checked |
| `segmentation\style.py` | One look and one set of colours for every chart |
| `segmentation\data.py` | Added `validate_wholesale`, which checks a table against the figures UCI publishes |
| `tests\test_data.py` | 3 more tests, 17 in total |

**What the notebook found.**

| Finding | Figure |
|---|---|
| Long tails | The largest customer spends 13 to 50 times the typical amount, depending on the category. Skew is between 2.6 and 11.2 |
| Unequal scales | As recorded, Fresh carries 44.6% of the influence on distance and Delicassen 2.2%. Fresh, Grocery and Milk together carry 85% |
| After log and scaling | Every category carries 16.67%. Skew is between -1.6 and -0.2 |
| Unusual customers | Scaled only: 43 values far above typical, across 26 customers. Log then scaled: 21 values across 18 customers, 20 of them on the low side |
| What moves together | Grocery, Milk and Detergents_Paper (correlations 0.68 to 0.80). Fresh and Frozen form a weaker pair (0.39) |

**Decisions.**
- **Log before scaling** (rule 2). The cost is recorded honestly in the notebook: the log trades a few very large customers for 18 customers who stand out because they buy almost nothing in one category. That is tracked as Enhancements-and-Bugs.md item 21.
- **Channel and Region held out** (rule 6), to be used in notebook 2 as an outside check.
- **The data file ships with the project.** The build environment cannot reach the UCI site, so the file was taken from the `datasetsICR` package on CRAN (via CRAN's mirror on GitHub), which redistributes the UCI data. It was then checked against the figures on the UCI page: 440 rows, the smallest, largest, average and standard deviation of all six spend columns, and the customer counts by channel and region. All matched. The licence (CC BY 4.0) allows redistribution with credit.
- **Chart colours are fixed in one file**, so a category or group keeps its colour across notebooks. Positive-versus-negative charts use blue and red with a neutral grey middle.

**How it was checked.**
- The notebook was run from a clean start in the build environment and finished without errors.
- Every figure quoted in the notebook's text was compared with the output of its code cell.
- Each chart was opened and looked at for overlapping labels and readable axes.
- All 17 tests passed. One of them runs `validate_wholesale` on the shipped data file.
- Not yet checked: a run inside PyCharm on the project PC (item 3).

### Step 8 — Notebook 2: cluster the customers (2026-12-12, Milestone 4)

**What was built.**

| File | What it is |
|---|---|
| `notebooks\02-cluster-the-customers.ipynb` | The second notebook, eight steps |
| `segmentation\cluster.py` | Tested helpers: `fit_kmeans`, `order_by_size`, `scan_k`, `gap_statistic`, `choose_k_from_gap`, `stability`, `agreement`, `profile_groups` |
| `tests\test_cluster.py` | 14 tests, 31 in total |

**The result.** Two groups.

| Group | Customers | Share of spend | Typical annual spend |
|---|---|---|---|
| Fresh-and-frozen buyers | 252 (57%) | 42% | Fresh 10,348; Frozen 2,225; Grocery 2,406; Milk 1,871; Detergents_Paper 328 |
| Shelf-goods buyers | 188 (43%) | 58% | Grocery 11,527; Milk 7,690; Detergents_Paper 4,495; Fresh 5,406 |

**The evidence for two groups** (rule 3: several kinds of evidence).

| Evidence | 2 groups | 3 groups | 4 groups |
|---|---|---|---|
| Spread removed by adding the group | 30% | 11% | 6% |
| Silhouette | 0.29 | 0.26 | 0.19 |
| Gap statistic rule | picks 2 | | |
| Stability, typical redraw | 0.96 | 0.88 | 0.71 |
| Stability, worst 5% of redraws | 0.70 | 0.34 | 0.37 |

**The checks on the result.**

| Check | Result |
|---|---|
| Second method (Ward hierarchical) | Same group for 396 of 440 customers (90%) |
| Held-out label (sales channel) | Group matches channel for 378 of 440 (86%). 97% of fresh-and-frozen buyers are hotels, restaurants or cafes; 94% of retailers are shelf-goods buyers |
| Unusual customers left out | 2 of the other 422 change group. Closes Enhancements-and-Bugs.md item 21 |
| Ward dendrogram | The last join (height 35.2) is the tallest step; the one before is 24.5 |

**Decisions.**
- **Two groups, with k-means as the working answer.** K-means was the more stable method, and "nearest centre" gives a simple rule for placing a new customer later.
- **Ward linkage for the hierarchical method.** Single, average and complete linkage split off a few isolated customers (439/1, 438/2, 402/38) instead of dividing the list. The notebook shows all four and names each exactly (rule 4).
- **Groups are named in code from what they buy**, not from a group number, because k-means numbers its groups arbitrarily. `fit_kmeans` also renumbers groups largest first so runs are repeatable.
- **Stability is measured by resampling**: 100 random redraws of the customer list, each clustered from scratch and scored against the full-data grouping with the adjusted Rand score.
- **The gap statistic is written in the project** (`gap_statistic`), because scikit-learn does not provide one. It follows the 2001 paper by Tibshirani, Walther and Hastie, and is tested on made-up data with a known number of groups and on data with none.
- **Three groups is reported as a secondary view only.** It reads sensibly (the shelf-goods group divides into big all-round buyers and shelf-goods-only buyers), but one redraw in twenty matches it poorly. It is carried to Phase 2 as item 22.

**Limits recorded in the notebook.** A silhouette of 0.29 means the groups overlap: about one customer in ten sits near the border. The data is one distributor, one year, in unnamed money units, with nothing on margin, order frequency or location.

**How it was checked.**
- The notebook was run from a clean start in the build environment and finished without errors, in about 15 seconds.
- Every figure quoted in the notebook's text was compared with the output of its code cell. Four were wrong in the first draft (the dendrogram heights, one share of spend, one ratio and one description of the gap chart) and were corrected.
- Each chart was opened and looked at. Three had labels or legends overlapping other marks and were fixed.
- All 31 tests passed.
- Not yet checked: a run inside PyCharm on the project PC (items 3 and 4).

### Step 9 — Background section added to notebook 1 (2026-12-12)

**Why.** Notebook 1 went straight into the data. A reader who has not met clustering before had nothing explaining what k-means and hierarchical clustering are, so the reason for preparing the data had no context.

**What was added.** A "Background" section after the setup step and before Step 1, in five parts:

| Part | Content |
|---|---|
| The problem they solve | What clustering is, why there is no right answer to check against (unsupervised learning), and why everything rests on distance |
| K-means | The assign-and-move loop, with a four-panel picture of it correcting a bad start on 14 made-up shops |
| Hierarchical clustering | Joining the closest groups, with seven made-up shops shown as points and as a dendrogram |
| The two side by side | A table comparing direction, number of groups, output, repeatability, weaknesses, speed and best use |
| What they share | Both see only distances, which is why data preparation gets its own notebook |

**Decisions.**
- **Made-up examples, labelled as made-up in the chart titles and the text.** Six-dimensional data cannot be drawn, and a small two-measure example lets the steps be followed by eye. The label keeps anyone from mistaking them for project results.
- **The k-means example computes its own steps** (assign, move, assign) in the notebook, so the picture is the method running, not a drawing of it. It also prints whether the groups stopped changing.
- **The start in the k-means example is deliberately poor**, so the first assignment is visibly wrong for four shops and the correction can be seen.

**How it was checked.**
- The notebook was re-run from a clean start with no errors; it now has 38 cells and six charts.
- The first choice of starting centres left one centre with no shops at all. It was replaced, and the printed check confirms the groups stop changing after the second round.
- The description of the dendrogram was compared with the join heights the code produces (A with B at 0.58, D with E at 0.64, C at 1.68, F at 1.94, G at 3.27, the final join at 8.97).
- Both pictures were opened and looked at. Panel titles that ran into each other were put on two lines.
- All 31 tests passed.

### Step 10 — Phase 1 closed (2026-12-12)

**What was confirmed.** Both notebooks were run in PyCharm on the project PC (Python 3.14.7) by the project owner, who reported that they ran. With that, Milestones 3 and 4 are Done and Phase 1 is complete.

**What that confirmation does and does not cover.** The build environment ran both notebooks cleanly on Python 3.13 and all 31 tests pass there and on a fresh clone of the repository. The run on the project PC is confirmed by report, not by output seen in the build environment: the notebook files in the repository still hold the results from the build run. Enhancements-and-Bugs.md item 24 tracks committing a copy with results from the project PC.

**Phase 1 in one paragraph.** 440 wholesale customers were prepared (log, then scale), and four kinds of evidence agreed on two groups: 252 fresh-and-frozen buyers and 188 shelf-goods buyers. K-means and Ward hierarchical clustering agree on 90% of customers, the groups match the held-out sales channel for 86%, and the result is stable under resampling. The groups overlap, and that limit is stated in the notebook.

### Step 11 — Phase 2 dataset research (2026-12-12, Milestone 5)

**What we were looking for.** A dataset of real transactions for Phase 2 that meets four tests: a licence that allows commercial use (so it could sit inside a paid product), customers who buy repeatedly (so buying behaviour over time can be measured), customer locations (for the geographic angle), and more customers than Phase 1's 440.

**What was compared.** Sources were read on 2026-12-12.

| Dataset | Licence | Commercial use | Repeat buying | Location | Size |
|---|---|---|---|---|---|
| Iowa Liquor Sales (State of Iowa) | CC BY 4.0, per the data.gov catalogue entries | Yes, with credit | Yes: stores reorder continuously, 2012 to the present | Store address, city, zip, county, and a store location field (per a 2015 write-up; not confirmed on the official page) | Not shown on the official pages |
| Online Retail II (UCI) | CC BY 4.0, per the UCI page | Yes, with credit | Yes: two years, many customers are wholesalers | Country only | 1,067,371 rows |
| Olist Brazilian E-Commerce (Kaggle) | CC BY-NC-SA 4.0, per a course site and an OpenML listing; Kaggle page not readable | No | Believed weak: most customers appear once (from prior knowledge, not checked) | Zip code coordinates | About 100,000 orders |
| Instacart 2017 | Instacart's own terms | No: "non-commercial purposes" only | Yes | None | About 3 million orders, 200,000 users |

**Recommendation: Iowa Liquor Sales.**
- It is the only candidate that passes the licence, repeat-buying and location tests together.
- It has the same shape as Phase 1: a wholesaler (here the state) selling to business customers (the stores). The tested Phase 1 steps carry over directly.
- It is still being updated, so Phase 3 could run on current data.
- It connects to the supply chain and mapping work in other projects.

**Its weaknesses, stated plainly.**
- The customers are stores, and there are believed to be a few thousand of them, not tens of thousands. That is several times Phase 1, with far more transactions per customer, but it is fewer customers than the plan first said. The exact count is unconfirmed (item 25).
- One product family (spirits), so "what they buy" means types of spirits, price levels and bottle sizes.
- The full file is large. Phase 2 would start with one or two years.
- The column list and row count could not be read from the official pages today. The first task after a decision is to download one year and confirm them (item 25).

**Runner-up: Online Retail II.** Same licence, confirmed size, and a good second test for the Phase 3 tool on a different kind of business. It was not chosen as the main dataset because location is country only and it is very widely used in tutorials.

**Ruled out.** Olist and Instacart, on licence. This closes Enhancements-and-Bugs.md item 13.

**Status.** Milestone 5 is In Progress until the owner decides.

### Step 12 — Goal confirmed and market researched (2026-12-12)

**Decisions by the owner.**
1. The segmentation tool stays as the end point of the project.
2. Research who would use it and what is already on the market, before choosing the Phase 2 dataset.

**What the research found** (full detail and sources in Market-Research.md).
- A general "upload a file, get customer segments" tool already exists. One listed product does it with k-means, DBSCAN or an RFM template and exports plain-English rules, free up to about 5,000 rows and from EUR 9.99 a month above that.
- Cheap tools are aimed at online shops and marketing. Segmentation is also built into platforms such as Klaviyo (an add-on from USD 100 a month) and Shopify apps (USD 19 to 49 a month).
- Analytics suites for wholesale distributors exist, aimed at mid-market companies, connected to ERP systems, with unpublished prices and set-up measured in months.
- Small wholesale distributors appear to sit between the two. There are hundreds of thousands of wholesale businesses in the US, mostly very small; sources disagree on the count.

**What was recommended.**
1. Narrow the tool to small wholesale distributors, not any small business.
2. Keep Iowa Liquor Sales as the Phase 2 dataset; a wholesaler selling to stores matches that audience.
3. Decide which questions the tool answers before building Phase 2.
4. Talk to three to five small distributors before Phase 3.

**What is not known.** Whether anyone wants the tool. No potential user has been asked. The demand argument is reasoning from which products exist, not evidence from buyers.

**Status.** These are recommendations awaiting the owner's decision (Enhancements-and-Bugs.md items 26 to 28).

### Step 13 — Audience, dataset and draft tool questions decided (2026-12-12)

**Decisions by the owner.**
1. The tool is for small wholesale distributors.
2. Phase 2 starts with Iowa Liquor Sales. Milestone 5 is Done: dataset chosen, licence CC BY 4.0 per the data.gov catalogue.
3. Claude drafts the questions the tool answers, for the owner to edit.

**A question the owner raised: will the tool depend on Iowa?** No, and that is now a design rule. The tool works on the user's own sales file from any state. Iowa is practice and test data, chosen because the state acts as the wholesaler there and publishes what each store buys. Nothing Iowa-specific may enter the tool's logic, and location features must use what any US business has (zip code or coordinates). Finding a second state's data as a further test is logged as item 29.

**What was drafted.** Tool-Design.md, with four questions: which customers buy alike, which are slipping away, which do not fit their label, and where each group is. A confidence note runs through all four. It also lists the minimum sales file. It is a draft awaiting the owner's edits (item 27).

**What was changed.**
- `.gitignore` now excludes `data\raw\iowa-*.csv`. A year of this data is expected to be too large for GitHub, which rejects files over 100 MB. The file size is not yet known.
- `data\README.md` gained a section on the Iowa data: source, licence and how to download it.
- Learning-Guide.md gained plain-language notes on RFM and Klaviyo, two terms from the market research.

**Next.** The owner downloads the 2025 file (item 25). The build environment cannot reach the state's site.

### Step 14 — Tool questions approved; Iowa file downloaded (2026-12-12)

**Decisions by the owner.** The four questions in Tool-Design.md are approved with nothing added, and question 2 (which customers are slipping away) is built first. This closes item 27.

**The download.** The owner downloaded the 2025 file from the Iowa Data Hub. It arrived as `iowa_liquor_sales_2025_1262_rows.zip`, 653 MB, in `data\raw`.

**Two things that did not match what was expected, and the fixes.**

| Expected | What happened | Fix |
|---|---|---|
| A `.csv` file named `iowa-liquor-sales-2025.csv` | A `.zip` with the state's own file name, using underscores | `.gitignore` now excludes `data/raw/iowa*`, which covers any Iowa download whatever its name or type. The earlier rule (`iowa-*.csv`) would not have matched, and `git add data` would have tried to commit a 653 MB file |
| The file could be read from the build environment | It is larger than the 400 MB that can be copied there | `scripts\inspect_iowa.py` summarizes the file on the project PC and writes a small text file, `data\iowa-summary.txt`, that can be read and committed |

**About the script.** It finds the Iowa file in `data\raw` (zip or csv), reads it 200,000 rows at a time so memory stays low, and reports: what is inside the zip, the number of rows, and for every column how many values are filled, how many are empty, how many distinct values there are, the smallest and largest value, and an example. It reads everything as text and changes nothing.

**How it was checked.** The script was run in the build environment on a made-up zip of 450,000 rows with a second file inside it and deliberately empty values. Row count, distinct store count (2,000) and empty counts matched what was put in. It has not yet run on the real file.

**A slip to record.** The push that followed the last set of doc changes went to a different project: its output showed the branch `master`, and this repository uses `main`. The local history of this project confirmed no new commit here. Those doc changes are included in the next commit.

### Step 15 — First look inside the Iowa file (2026-12-12)

**What we were looking for.** Three things the choice of Iowa rests on: store locations, the number of stores, and the number of rows.

**What the first run showed.** The zip holds five CSV files, 117 to 155 MB each, about 654 MB in total. The script read one of them, the largest: 719,323 rows covering 2025-04-01 to 2025-07-14, with 23 columns.

| Question | Answer from the file read | Verdict |
|---|---|---|
| Store locations? | Address, city, zip code, county code and county name, filled in all but 331 rows. No latitude and longitude column | Good enough, and better for the tool: a zip code is something any distributor has |
| How many stores? | 2,089 distinct store numbers in this one file | About five times Phase 1's 440 customers. The full-year figure is still to come |
| How many rows? | 719,323 in one of five files | The year is probably about 3 million rows, estimated from file sizes. Not yet counted |

**Other things the file shows.**
- **What each row is:** one product on one invoice to one store, with bottles, dollars and volume.
- **What stores buy:** 48 category names (for example whiskey liqueur, white rum), 189 vendors, about 3,600 items. These are the "what they buy" columns for question 1.
- **When they buy:** an order date on every row, which is what question 2 needs.
- **No account-type column.** Store names carry chain names, so a store type can be derived (item 32).
- **Returns exist:** negative bottles and dollars, and invoice numbers starting with RINV (item 33).
- **Bottle cost and retail price are mostly empty,** in about 88% of rows (item 34).

**A fault in the script, found by reading its own output.** It was written on the assumption that the zip held one CSV, and it picked the largest. The summary's first lines listed five files and said which one it read, which is how the fault showed. It now reads every CSV in the zip in name order, stops if their columns differ, reports the rows in each file, and gives the smallest, largest and total for number columns. The first version compared numbers as text, so "999.36" appeared as the largest sale.

**How the fix was checked.** Run in the build environment on a made-up zip with two CSV files stored out of order and a third file that is not a CSV. Rows per file (300,000 and 250,000), the total, and the planted smallest and largest sales (-10.13 and 1,200.50) all came out right. Not yet run on the real file.

**Correction to earlier notes.** Step 11 said the file had a store location field, based on a 2015 write-up. The current file does not. The data README is corrected.

### Step 16 — Full-year Iowa figures confirmed (2026-12-12)

The corrected script was run on the project PC and read all five files. Its row counts per file add up to its total, and the second file's count (719,323) matches the first run.

| Measure | Full year 2025 |
|---|---|
| Rows (invoice lines) | 3,044,689 |
| Stores | 2,243 distinct store numbers |
| Days with orders | 311 |
| Sales | 520.7 million dollars, 37.1 million bottles |
| Types of spirit | 48 category names |
| Vendors | 234 |
| Items | 5,048 item numbers |
| Counties | 99 |
| Zip codes | 508 |
| Rows with no address | 2,092 (0.07%) |
| Largest single line | 260,832 dollars |
| Returns | Present: the smallest line is -2,213.28 dollars |
| Bottle cost and retail price | Filled in 1,831,160 rows (60%) |

**What it means.**
- All three checks pass. Iowa stays as the Phase 2 dataset. This closes items 25 and 30.
- 2,243 customers is about five times Phase 1, as estimated. The estimate of about 3 million rows was right.
- Store names (2,300) outnumber store numbers (2,243), so some stores changed name during the year. Store number is the customer key, not the name.
- One zip code falls outside Iowa's range (57222 against 50002 upward), so at least one address needs checking before mapping.
- Cost and price are filled in 60% of rows over the year, not the 12% seen in the one file read first. Item 34 is reworded.

**Another push to the wrong project.** The push after this run again showed the branch `master` and went to a different project. This project's local history shows its last commit is still the one before these changes. The commands are repeated with a check that prints the branch and the remote address first.

### Step 17 — From 3 million invoice lines to per-store tables (2026-12-12, Milestone 6)

**What we were looking for.** A way to work with the Iowa data that does not need the 653 MB download every time, and that the build environment can read. Every tool question is about stores, not invoice lines, so the lines are added up into small tables once.

**What was built.**

| File | What it is |
|---|---|
| `segmentation\iowa.py` | `read_lines` (reads the zip a piece at a time), `clean_lines` (dates and numbers), `build_tables` (adds up), `check_tables` (proves nothing was lost) |
| `scripts\build_iowa_tables.py` | Runs the build and writes the tables and a report to `data\processed` |
| `tests\test_iowa.py` | 10 tests, 41 in total |

**The tables.**

| Table | One row per | Serves |
|---|---|---|
| `iowa-store-day.csv.gz` | Store per day it ordered: dollars, bottles, liters, dollars returned, number of lines | Question 2 (slipping away): how recently and how often each store orders |
| `iowa-store-category.csv.gz` | Store per month per type of spirit | Question 1 (buy alike) |
| `iowa-stores.csv` | Store: latest name, latest known address, first and last order, days ordered, total dollars | Questions 3 and 4, and the customer key |

**Decisions.**
- **Returns are netted** (closes item 33). A return reduces the store's total for that day. The amount returned is also kept in its own column, so returns can be studied without being lost in the net figure.
- **The store number is the customer key, kept as text.** Some store numbers start with a zero, which would be lost if they were read as numbers. Names are not used as keys because 57 more names than numbers exist in the data.
- **A store's name is its latest name; its address is its latest known address.** A store whose latest lines have no address still gets the one seen earlier.
- **An unreadable date or amount stops the build.** Skipping bad lines silently would make the totals wrong without anyone knowing.
- **Orders are counted as days with an order, not invoices.** The invoice number in the file appears to identify a line, not a whole invoice, and that has not been confirmed. A day with an order is unambiguous.
- **The tables are committed; the download is not.** They are small, and with them in the repository the analysis can be re-run and checked without the download.

**The built-in check.** While reading, the build keeps grand totals taken straight from the invoice lines. At the end `check_tables` compares every table against them: lines, dollars, bottles and returned dollars. The report ends with PASSED or lists what does not add up, and the script exits with an error if anything is off.

**How it was checked.**
- 10 tests on seven made-up invoice lines, where each total can be worked out by hand: a sale and a return on the same day (60.00 less 10.50 is 49.50), a store that changed its name, a store number with a leading zero, a store whose first lines have no address, files stored out of order inside a zip, and an unreadable amount.
- One test alters a dollar in a finished table and confirms the check reports it.
- A full-scale run in the build environment on 3,000,000 made-up lines for 2,243 stores in five files: 18 seconds, about 660 MB of memory at peak, check PASSED. The made-up data is deliberately more scattered than real data, so its output files (about 20 MB in total) are an upper limit.
- Not yet checked: a run on the real download. The report should show 3,044,689 lines and 520,698,318.70 dollars, the figures from `data\iowa-summary.txt`.

### Step 18 — The download holds every line twice from 16 October (2026-12-12)

**How it was found.** The first build on the real download passed its own check: 3,044,689 lines and 520,698,318.70 dollars, matching the earlier summary to the cent. The tables were then opened to start the next notebook, and the first look at sales by month showed this:

| Month | Dollars as built |
|---|---|
| January to September | 31 to 36 million each |
| October | 59.6 million |
| November | 69.4 million |
| December | 83.3 million |

A holiday season does not double a wholesaler's sales. So the jump was tested instead of explained away.

**What the tests showed.**

| Test | January to 15 October | 16 October to December |
|---|---|---|
| Lines per day a store ordered | about 30 | about 63 |
| Share of order days with an even number of lines | 49% | 100% of 17,411 |
| Share of order days with an even number of bottles | about half | 100% |
| Price per bottle | about 14 dollars | about 14 dollars |

If lines were arriving twice, every count would be even. Before 16 October about half are, as chance would give. From 16 October every one of 17,411 order days is, and the lines per order day double on that date exactly. Price per bottle does not move, so it is the same goods counted twice, not more expensive goods.

**Conclusion.** The state's 2025 file holds every invoice line twice from 2025-10-16 to the end of the year. The cause is unknown. The Iowa Data Hub entries were reissued in June 2026, and a fault in that move is a guess, nothing more.

**What it does to the figures.** Halving the lines from 16 October gives an estimate of the true year:

| Measure | As built | Estimated true figure |
|---|---|---|
| Lines | 3,044,689 | about 2,491,560 |
| Dollars | 520.7 million | about 424.9 million |
| Bottles | 37.1 million | about 30.4 million |
| December dollars | 83.3 million | about 41.7 million |

These are estimates until the tables are rebuilt. The number of stores (2,243) and every store's order dates are unaffected.

**Corrections to earlier steps.** The totals in Steps 16 and 17 and in the first `data\iowa-summary.txt` are the as-built figures and are too high. They are left in place as the record of what was seen at the time.

**The fix.**
- `read_lines` now reads every column, so that a repeat can be recognized as identical in all of them, including the invoice line number.
- `RepeatFilter` removes any line that exactly matches a line already read, whether the copy is next to the original or in a different file. It remembers a 64-bit fingerprint of each line, about 8 bytes a line, so memory stays low.
- Two lines that differ only in their invoice line number are **not** treated as repeats. A store can order the same product twice.
- The build report now shows lines read, repeats removed and lines kept, in total and by month.
- A second check, `monthly_health`, marks any month whose lines per order day is well away from the typical month. It would have flagged October to December on the first build.

**Why the first check passed.** It compared the tables with the invoice lines. The tables were a faithful sum of lines that were themselves wrong. A check of whether work was done correctly cannot tell you whether the input was right. That needs a check against what is plausible, which is what the month-by-month table is for.

**How the fix was checked.**
- 4 new tests, 45 in total: repeats within one piece and across pieces are removed; the same goods on a different invoice line are kept; building from data where every line arrives twice gives tables identical to building from clean data; a month with doubled lines is flagged.
- A full-scale run in the build environment: 2,500,000 made-up lines with 527,286 repeats planted from 16 October, some right after their originals and some at the end of a different file. All 527,286 were removed and none of the originals; every month then showed the same lines per order day; both checks passed. 34 seconds, about 710 MB of memory.
- Not yet checked: the real download. If the repeats there are exact copies, the report will show about 553,000 removed, all from October to December, and about 2,491,560 lines kept. If it removes none, the copies differ in some column and the rule needs another look.

### Step 19 — Rebuild confirmed (2026-12-13)

The owner rebuilt the tables on the project PC with the corrected builder. The report in the repository shows:

| Measure | Result | Expected |
|---|---|---|
| Lines read | 3,044,689 | 3,044,689 |
| Repeats removed | 554,076 | about 553,000 |
| Lines kept | 2,490,613 | about 2,491,560 |
| Dollars | 424,814,286.01 | about 424.9 million |
| Repeats by month | 4 in September, 112,246 in October, 195,311 in November, 246,515 in December, none earlier | All in October to December |
| Unusual-month check | PASSED | |
| Tables add up to lines kept | PASSED | |

**What it means.** The repeats were exact copies, as assumed, so the rule removed them. November is exactly half repeats (195,311 of 390,622). The 947 more than estimated are a small number of other exact repeats, including four in September and four extra in December. Lines per order day now run from 28.9 to 33.0 across the year, where the faulty build showed 63 and 66 for November and December. This closes item 36.

### Step 20 — Notebook 3: which customers are slipping away? (2026-12-13, Milestone 6)

**What we were looking for.** The first of the four tool questions: which customers have stopped ordering or are ordering less, found early enough to act, with a measure of how far each warning can be trusted.

**What was built.**

| File | What it is |
|---|---|
| `segmentation\attrition.py` | `rhythm` (usual gap, lateness, status), `spend_change` (change against the market), `what_happened_next`, `score_quiet_rule`, `score_spend_rule` |
| `tests\test_attrition.py` | 10 tests, 55 in total |
| `notebooks\03-customers-slipping-away.ipynb` | Seven steps |

**The method.** Stand at a past date, raise the flags using only orders up to that date, then look at what the flagged stores did in the following three months. Two dates were used: 30 June (to choose the cut-offs) and 30 September (to check them).

**The two signs and their test results.**

| Sign | Rule | 30 June test | 30 September test |
|---|---|---|---|
| On rhythm | Lateness of 2 or less | 8 of 1,848 stopped (0.4%) | 24 of 1,920 (1.2%) |
| Overdue | Lateness above 2, up to 4 | 4 of 26 (15%) | 13 of 29 (45%) |
| Gone quiet | Lateness above 4 | 19 of 20 (95%) | 52 of 57 (91%) |
| Too new to judge | Fewer than 6 orders | 48 of 231 (21%) | 60 of 175 (34%) |
| Buying less | On rhythm, spend down 30% or more against the market | 74% of 143 still well down a quarter later (others: 20%) | 69% of 140 (others: 25%) |

Lateness is days since the last order divided by the store's usual gap between orders. "Stopped" means no order in the following 92 days.

**The rhythm rule against a fixed rule.**

| Test | Rule | Stores flagged | Of those, stopped | All that stopped |
|---|---|---|---|---|
| 30 June | No order in 21 days | 62 | 23 | 31 |
| 30 June | Lateness above 2 | 46 | 23 | 31 |
| 30 September | No order in 21 days | 142 | 69 | 89 |
| 30 September | Lateness above 2 | 86 | 65 | 89 |

**At 31 December 2025.** 1,955 stores on rhythm (98% of the year's spend), 26 overdue (1.7 million dollars of 2025 spend), 108 gone quiet (5.5 million), 154 too new to judge. 183 stores on rhythm are flagged as buying less.

**Decisions.**
- **Lateness is measured against the store's own usual gap,** because 1,384 stores order weekly and the rest do not. The test above shows it is worth the extra step.
- **The usual gap is the median gap,** so one long break does not change what counts as normal for a store.
- **Spend change is measured against the market's change,** so that a store which stays flat while everyone else grows is seen as losing ground.
- **The buying-less sign is tested only on stores still on rhythm,** so the two signs do not claim the same stores.
- **Stores under 2,000 dollars in the base quarter are left out of the buying-less sign.** Tiny accounts swing widely for no reason.
- **Store names are shown in the notebook.** They are business names in public state data, and a call list without names is no use.

**Things found that limit the result. All are stated in the notebook.**
- **Seasons.** Of the ten largest stores flagged as buying less at year end, five are in one lake resort county, where 8 of the 17 stores judged are flagged (47% against about 10% statewide). The sign compares a quarter with the one before and cannot tell a seasonal fall from a real one. A second year of data would fix this (item 39).
- **The year-end date.** Five of the ten largest overdue stores at 31 December last ordered on the same day, 12 December. That points to holiday weeks and a shared delivery day, not five separate problems (item 40).
- **One wholesaler.** In Iowa a store cannot switch supplier, so a store that stops has closed or changed hands. The test shows the method finds customers who stop. It cannot show it finds customers who switch to a competitor, which is the case a private distributor cares about.
- **Small numbers.** The overdue group had 26 and 29 stores in the two tests, and their stop rates were 15% and 45%. The risk is clearly raised; its size is not pinned down.
- **Choosing cut-offs.** The cut-offs of 2, 4 and 30% were chosen with this data in view, and both test dates were seen during the work. September is the fairer of the two tests, and neither is a fully independent one.
- **No warning.** About a quarter of the stores that stopped were on rhythm at the test date.

**How it was checked.**
- 10 tests on made-up stores where every figure can be worked out by hand: a weekly store 14 days after its last order has a lateness of exactly 2; the same 21-day wait is overdue for a weekly store and on rhythm for a monthly one; the boundaries at exactly 2.0 and 4.0; a store with one long break keeps a usual gap of 7; nothing dated after the as-of date is used; the market adjustment (9,000 against 10,000 gives 0.9).
- The notebook was run from a clean start with no errors.
- Every figure quoted in the notebook's text was compared with the output of its code. Two were wrong in the first draft and corrected: the on-rhythm share of spend (98%, not 97%) and the resort county's figures (8 of 17 judged stores, not 8 of 23).
- The three charts were opened and looked at.
- All 55 tests passed.
- Not yet checked: a run in PyCharm on the project PC (item 42).

### Step 21 — Notebook 4: which customers buy alike? (2026-12-13, Milestones 6 to 8)

**What we were looking for.** The second tool question: groups of stores that buy alike, found with the Phase 1 method and checked against things the method was not shown.

**What was built.**

| File | What it is |
|---|---|
| `segmentation\mix.py` | `family_shares` (a store's spend as shares by family), `buying_style` (price per liter, bottle size), `standardize`, `group_centres`, `nearest_group` |
| `segmentation\labels.py` | `store_type` (kind of business from a store's name) and `spirit_family` (48 category names into 12 families) |
| `tests\test_mix.py`, `tests\test_labels.py` | 42 tests, 97 in total |
| `notebooks\04-customers-who-buy-alike.ipynb` | Eight steps |

**The result.** Three groups among the 2,085 stores with enough buying to judge.

| Group | Stores | Share of spend | What sets it apart | Typical 2025 spend |
|---|---|---|---|---|
| Whiskey-liqueur buyers | 1,075 | 16% | 20% of spend on whiskey liqueur (others 5% to 7%) | 51,873 |
| Broad-range buyers | 793 | 75% | The widest range, American whiskey at 20% | 171,368 |
| Tequila-and-brandy buyers | 217 | 9% | Tequila at 23% (3 times average), brandy at 14% (nearly 5 times) | 138,158 |

**The evidence for three groups.**

| Evidence | 2 groups | 3 groups | 4 groups |
|---|---|---|---|
| Spread removed by adding the group | 17% | 12% | 6% |
| Silhouette | 0.20 | 0.23 | 0.19 |
| Stability, typical redraw | 0.96 | 0.96 | 0.94 |
| Stability, worst 5% of redraws | 0.88 | 0.91 | 0.82 |
| Gap statistic rule | no answer: the gap rises through 8 groups | | |

**The checks on the result.**

| Check | Result |
|---|---|
| Second method (Ward hierarchical) | Same group for 1,792 of 2,085 stores (86%). The largest step in the Ward tree is the one that leaves three groups |
| Kind of business, from store names | 87% of convenience stores are whiskey-liqueur buyers; all 94 big-box stores, 87% of grocery stores and 66% of pharmacies are broad-range buyers |
| Bottle size | Typical 0.39 and 0.38 liters for the two smaller groups, 0.94 for broad-range buyers |
| Price per liter | About 22 and 24 dollars for the two smaller groups, 18 for broad-range buyers |
| Same store, two halves of the year | 1,796 of 1,978 stores (91%) land in the same group in both halves |
| Unusual stores left out | 185 of the other 1,779 stores change group (10%) |
| Link to notebook 3 | 6% to 7.5% of each group is overdue or quiet: no group is slipping faster |

**Decisions.**
- **Cluster on the make-up of spend, not the amounts.** Stores run from a few thousand dollars a year to over ten million. Amounts would sort them by size. Shares describe what a store buys; size is reported afterwards.
- **48 category names into 12 families.** Several names are near-duplicates, including two spellings each for two categories, and 48 columns would spread a store's spend too thin to compare. An unknown name goes to "Other", so next year's new category cannot break the build.
- **Whiskey liqueur is its own family.** It is 6% of all sales, is sold mostly in very small bottles, and turned out to be the single most telling family.
- **No log transform this time.** Shares are bounded between 0 and 1. Rule 2 (log first) is about long-tailed amounts and does not apply to shares.
- **Stores under 5,000 dollars or with fewer than 6 order days are left out.** That is 158 stores carrying 0.4% of spend.
- **Three groups, with the gap statistic's abstention stated.** Rule 3 asks for several kinds of evidence. Three of the four point to three groups; the fourth could not choose. That is reported, not hidden.
- **The kind of business is worked out from store names and never fed to the clustering** (rule 6). It is a rough label, used only as an outside check. Rules are applied in a fixed order so that "PIT STOP LIQUORS" is a liquor store and "WAL-MART" is not a "mart".
- **Groups are named in code from what they buy:** highest tequila share, highest whiskey-liqueur share, and the remaining one.
- **No reason is offered for where the tequila-and-brandy group is.** The data shows that more than half of its stores are in four cities. It does not show why, and the notebook says so.

**Where this result is weaker than Phase 1, stated in the notebook.**
- Silhouette is 0.23 (Phase 1: 0.29); the two methods agree on 86% (Phase 1: 90%).
- Removing unusual stores moves 10% of the rest (Phase 1: under 1%). 15% of stores are unusual in at least one of 12 families.
- The kind-of-business label is a set of name rules; 247 of the grouped stores could not be placed.

**How it was checked.**
- 42 new tests: 22 store names with their expected kind, including the cases where two rules compete; both spellings of the duplicated categories; shares worked out by hand (8,000 of 10,000 is 0.8); a net return counts as zero; half-year shares; price and bottle size by hand; a point is placed with its nearest centre.
- The notebook was run from a clean start with no errors, in about 25 seconds.
- Every figure in the notebook's text was compared with the output of its code. Four were corrected in the first draft: one typical share, one range, the wording of what the Ward tree's largest step means, and the range of at-risk shares.
- Both charts were opened and looked at.
- All 97 tests passed.
- Not yet checked: a run in PyCharm on the project PC (item 43).

### Step 22 — Notebook 5: which customers do not fit their label? (2026-12-14)

**What we were looking for.** The third tool question: stores whose kind of business says one thing and whose buying says another. Two things had to exist first: a way to tell a firm placement from a border one, and a defensible meaning for "expected group".

**What was built.**

| File | What it is |
|---|---|
| `segmentation\mix.py` | Added `border_margin`: for each store, its group, the runner-up group and a margin |
| `segmentation\labelcheck.py` | `expected_groups` and `check_labels` |
| `segmentation\iowa_groups.py` | `build_groups`: the notebook 4 groups in one call, so later notebooks get exactly the same ones |
| `tests\test_labelcheck.py`, `tests\test_iowa_groups.py` | 7 tests, 104 in total |
| `notebooks\05-customers-who-do-not-fit-their-label.ipynb` | Six steps |

**The margin.** margin = 1 - (distance to own group centre / distance to the next nearest centre). Near 0 is on the border; near 1 is deep inside.

It was tested before being used. Two signs of a shaky placement were already available from notebook 4 and were measured independently of the margin:

| Margin | Stores | Ward places it differently | Changed group between half-years |
|---|---|---|---|
| 0 to 0.05 | 130 | 53% | 74% |
| 0.05 to 0.10 | 112 | 32% | 31% |
| 0.10 to 0.20 | 289 | 31% | 16% |
| 0.20 to 0.35 | 469 | 16% | 4% |
| 0.35 to 0.50 | 525 | 4% | 0.4% |
| above 0.50 | 560 | 0.2% | 0% |

A store with a margin under 0.10 is called a border store: 242 of 2,085 (12%). This closes item 23.

**The label check.** A kind of business gets an expected group only when at least 80% of its stores share one group.

| Kind of business | Stores | Share in its largest group | Judged |
|---|---|---|---|
| Convenience store | 1,018 | 87% whiskey-liqueur | Yes |
| Grocery store | 335 | 87% broad-range | Yes |
| Big-box store | 94 | 100% broad-range | Yes |
| Liquor store | 292 | 60% | No |
| Pharmacy | 73 | 66% | No |
| Tobacco shop, other or unknown | 273 | under 50% | No |

**The result.** Of 1,447 judged stores, 1,272 fit (88%) and 175 do not. 132 of the 175 are firm, worth 19.1 million dollars of 2025 spend (4.5%).

| Kind of business | Buys like | Firm | On a border | Confirmed by bottle size and price |
|---|---|---|---|---|
| Convenience store | Tequila-and-brandy buyers | 54 | 4 | Spend is 2.6 times the convenience norm (135,416 against 52,317) |
| Convenience store | Broad-range buyers | 46 | 27 | Larger bottles (0.55 liters against 0.38) |
| Grocery store | Tequila-and-brandy buyers | 13 | 0 | Small bottles (0.36 against 1.05), higher price |
| Grocery store | Whiskey-liqueur buyers | 19 | 12 | Weak: bottles of 0.90 liters, close to the grocery norm |

**Decisions.**
- **The margin was tested before it was trusted.** A made-up confidence number is worse than none. This one predicts two things it was not built from.
- **A kind of business with no typical group is not judged.** Calling a liquor store a misfit when liquor stores are split 60/27/13 would be inventing an expectation. A third of stores are left unjudged as a result, and that is stated.
- **A misfit on a border is reported separately from a firm one.** 43 of the 175 are border stores, where the mismatch may only be a store near a line.
- **Each kind of misfit was checked against measures the grouping never used.** Three of four were confirmed. The fourth is reported as weak.
- **The 0.10 line is described as cautious, not sharp.** Stores between 0.10 and 0.20 still change group 16% of the time, and the notebook says so.
- **`build_groups` exists so that notebooks cannot drift apart.** A test confirms it gives the 1,075, 793 and 217 stores of notebook 4.

**The main limit.** The labels are guessed from store names. Several of the largest "convenience store" misfits have names containing only "MART" or "STOP". Some are mislabelled, not unusual, and the method cannot tell which. In the tool the label will be the distributor's own account type.

**How it was checked.**
- 7 new tests: the margin worked out by hand (a point 1 unit from one centre and 9 from the other has a margin of 1 - 1/9; a point exactly between two centres has 0); a label gets an expectation at 9 of 10 and not at 3 of 5; the verdict counts on a 17-customer example; a border misfit is marked as not firm; `build_groups` reproduces notebook 4's group sizes on the real tables.
- The notebook was run from a clean start with no errors.
- Every figure in the notebook's text was compared with the output of its code. One statement was corrected ("most" of the ten largest have margins above 0.5 became "six of the ten"), and a caution was added about the stores just above the 0.10 line after reading the band table.
- The chart was opened and looked at.
- All 104 tests passed.
- Not yet checked: a run in PyCharm on the project PC (item 47).

### Step 23 — Notebook 6: where is each group of customers? (2026-12-14)

**What we were looking for.** The fourth and last tool question. Three earlier findings pointed at place (tequila-and-brandy buyers in cities, misfit convenience stores in the same cities, one resort county going quiet). The question was whether those are one pattern or several.

**The data added.** `data\raw\2025_Gaz_zcta_national.zip`, the Census Bureau's 2025 gazetteer file for ZIP Code Tabulation Areas, downloaded by the owner. 952,026 bytes, 33,791 zip code areas, public domain. It is small and free to share, so it is in the repository, which lets notebook 6 run from a fresh clone.

A surprise on opening it: the 2025 file separates its columns with bars (`|`), where earlier years used tabs. The loader accepts both.

**What was built.**

| File | What it is |
|---|---|
| `segmentation\geo.py` | `load_zip_centres`, `place_customers`, `miles_between`, `same_group_nearby`, `clustering_test` |
| `tests\test_geo.py` | 15 tests, 119 in total |
| `notebooks\06-where-each-group-is.ipynb` | Seven steps, three charts |

**Placing the stores.** First choice is the centre of the store's zip code. Six stores had a zip code that is not in the Census file (not an area, or mistyped). Five of those were placed at the average position of the other stores in the same city; one, with no city or zip code recorded, was left off. Every placed store falls inside a box drawn around Iowa.

| | Stores | Share of spend |
|---|---|---|
| Placed by zip code | 2,237 | 99.8% |
| Placed by city | 5 | 0.2% |
| Not placed | 1 | 0.03% |

A typical zip code with a store covers 73 square miles, so a position can be about 5 miles out.

**The gathering test.** For each store in a group, look at the other stores within a set distance and take the share that are in the same group. Compare it with the same figure after shuffling the group labels 999 times. A stricter form shuffles labels only among stores of the same kind of business, so that a pattern which merely follows where liquor stores are does not count.

| Within | Group | Same-group neighbours | By chance | By chance, same kind of business |
|---|---|---|---|---|
| 5 miles | Tequila-and-brandy buyers | 32% | 10% | 12% |
| 10 miles | Tequila-and-brandy buyers | 25% | 10% | 12% |
| 25 miles | Tequila-and-brandy buyers | 16% | 10% | 11% |
| 10 miles | Whiskey-liqueur buyers | 48% | 52% | 50% |
| 10 miles | Broad-range buyers | 34% | 38% | 38% |

No shuffle in 999 reached the tequila-and-brandy figure at any distance. The other two groups are at or just below chance.

**The results.**
- Tequila-and-brandy buyers appear in 13% of zip codes; whiskey-liqueur buyers in 91%; broad-range buyers in 58%.
- Six cities (Des Moines, Davenport, Waterloo, Cedar Rapids, Burlington, Iowa City) hold 142 of the 217 tequila-and-brandy buyers (65%) and 17% of all grouped stores.
- It is particular cities, not city size: Waterloo 58% and adjoining Cedar Falls 0 of 26; Des Moines 45% and West Des Moines 9%; Ames and Ankeny 2%.
- The misfit convenience stores are the same pattern. Using cities chosen from other kinds of store only: 41 of 176 convenience stores (23%) in the ten cities where other stores often buy this way, 10 of 161 (6%) in other cities of that size, 7 of 681 (1%) in smaller places.
- Customers slipping away are not gathered: 7.2% of an at-risk store's neighbours within 10 miles are also at risk, against 6.3% by chance (135 shuffles in 1,000 did as well). At 25 and 50 miles the gap is the same one point and less likely to be chance. Dickinson County, the resort county, is highest at 5 of 22 (23%).

So the three earlier hints were two patterns: what a store buys is tied to where it is; whether it is slipping away mostly is not.

**Decisions.**
- **Zip code centres, not geocoding.** They work for any US state, need no outside service and send no customer address anywhere. The cost is accuracy of about 5 miles, which is stated.
- **A fallback that is visible.** Every store carries how it was placed. Nothing is silently dropped or silently guessed.
- **Test the picture.** Cities have more stores of every kind, so a map alone can mislead. The shuffle test puts a number on it, and the stricter form rules out the kind of business as the cause.
- **Three distances.** The result must not depend on choosing 10 miles.
- **A non-circular check for the convenience stores.** The cities were chosen without looking at convenience stores, then the convenience stores were counted.
- **No explanation offered for why cities differ.** The data records what was bought and where, nothing about who shops there. The notebook says so and does not guess.
- **No base map.** The build environment cannot reach map services and the notebook must run anywhere. The stores trace the state. A proper base map is a tool task (item 50).
- **The Census file is committed.** Public domain and under 1 MB.

**How it was checked.**
- 15 new tests: both file layouts (bars and tabs, zipped and not); leading zeros kept; bad files rejected; placement by zip, then city, then not at all, with the fallback position worked by hand; distance against known values (one degree of latitude is 69.1 miles; Des Moines to Cedar Rapids about 100); the neighbour share worked by hand on four points; the gathering test finds a group planted in one town, stays quiet on scattered groups, and finds nothing once the kind of business is held fixed when the kind is the whole cause; the same seed gives the same result; the real file places the Iowa stores as counted above, all inside Iowa.
- The tests found a real fault before the notebook was written: placement failed when no store needed the city fallback. Fixed.
- The notebook was run from a clean start with no errors.
- Every figure in the notebook's text was compared with the output of its code. Four statements written from an earlier look at the data were corrected (the share of zip codes each group appears in, and two county figures).
- All three charts were opened and looked at. Labels that collided with circles and with a reference line were fixed.
- All 119 tests passed.
- Not yet checked: a run in PyCharm on the project PC (item 49).

**Where this leaves the project.** Milestones 6 and 8 are Done, which completes Phase 2. Milestone 9, agreeing the tool's design, is In Progress (item 55).

### Step 24 — The owner's design decisions, and what the portfolio requires (2026-12-17)

**What happened.** The owner answered the four design questions of Step 23's proposal:

| # | Question | Answer |
|---|---|---|
| 1 | Where the sales file goes | Held in memory on the server, never stored (the recommendation) |
| 2 | How much to build first | Free, no accounts or payment, shown as a portfolio piece (the recommendation) |
| 3 | Built with | FastAPI (against the recommendation of Streamlit) |
| 4 | Address | schirko.com/scott, the owner's portfolio |

**Why FastAPI is fine.** More work in the first version, but a product look, the same framework as the owner's Cornerpost Logic apps, and the right base for accounts later. The analysis code in `segmentation\` is unchanged by the choice.

**What was checked.** Before planning the build, the portfolio's own instructions were read (read-only access to `B:\Development\Python\Schirko\scott`, granted by the owner): `.portfolio-docs\ADD-A-PROJECT.md` and the hosting section of `.portfolio-docs\REBUILD.md`. They show that the portfolio is a folder of static files served by the Schirko Django app, that each project owns one generated folder under `scott\`, and that no project may write `scott\index.html`.

**What that changes.**
- The project page (findings, notebooks, docs) can go on the portfolio straight away (item 58).
- The live FastAPI tool cannot run from a static folder. It needs its own server, and where it runs is the owner's decision (item 60).
- The project's rule of no personal name on the site conflicts with a personal portfolio. A resolution is proposed for the owner (item 61).
- The portfolio's standing rule is recorded in Tool-Design.md: this project writes only `scott\<slug>\` and its screenshot.

Nothing was written to the portfolio folder.

### Step 25 — Documents standard adopted; hosting and footer decided (2026-12-18)

**What happened.**
- The owner's project instructions moved to version 8, which asks every project to follow the IntelliDec documents standard. Version 9 of the standard was read from `B:\Development\Python\IntelliDec-Desk\docs\Project-Docs-Standard.md` (read-only access granted by the owner) and adopted.
- The portfolio project answered this project's two questions: the live tool runs as its own Coolify app on the public subdomain segments.schirko.com, repeating the portfolio's privacy rules itself; the portfolio keeps one card in Data Science Projects, which gains a "Try the tool" button once the tool is live.
- The owner chose the footer wording: "an IntelliDec LLC project".

**What was added or changed for the standard.**

| Document | Change |
|---|---|
| Project-Brief.md | New, written after the fact, linking to Market-Research.md instead of copying it |
| Beginning-End-Development-Guide.md | New sections 4 (Tech stack and outside services) and 5 (Decisions); Steps and Change log renumbered 6 and 7; a "How each change is checked" note above the change log |
| Site-Milestones.md | Docs standard 9 and Instructions 8 recorded in the Current Status block |
| Enhancements-and-Bugs.md | Closed table given a Closed date column, with dates moved out of descriptions; items waiting on the owner start "Owner:"; three "Desk:" suggestions added (items 67 to 69) |
| Security.md | Reorganised under the standard's headings (threat model, controls, secrets, privacy and legal, checklist before each push); existing content kept |
| Disaster-Recovery.md | Inventory, Emergency plan and Restore tests sections; the planned subdomain recorded |
| Training-Guide.md | Upkeep section |
| Pre-Launch-Checklist.md | Expanded to the standard's list, with how to check each item |
| Learning-Guide.md | Points to the Decisions section and lists the project's other files |
| notebooks\01-explore-and-prepare.ipynb | A note at the top saying its saved results were produced in Claude's workspace (standard 3.14) |

**Not added, and why.** Site-Plan.md: this is an app, and the standard covers an app's few public pages in its Users Manual. Users-Manual.md stays a plan until the first usable feature. Business-Operations.md and Interface-Contract.md do not apply.

**Rule 13 (people by role).** The documents and README were searched for personal names. None refer to the owner by name. The repository and portfolio addresses contain the owner's name and are kept as they are until IntelliDec Desk answers item 68. "Scott" also appears in notebooks 3 and 6 as an Iowa county.

**How it was checked.** Every document was re-read after the change; the Closed table rows were counted before and after (26 before, 28 after, the difference being items 60 and 61); the full test suite was run (119 passed); notebook 1's note was checked to be a text cell that changes no result.

**Where each notebook's results come from** (checked by comparing files): notebooks 2 to 5 in the repository are the owner's runs on the project PC; notebook 6's run was saved on the PC after its commit and goes in with this change; notebook 1 is Claude's workspace run, noted at its top (item 24).

### Step 26 — The portfolio project page (2026-12-18, item 58)

**What we were looking for.** A project page for the owner's portfolio, so employers can see the work before the tool exists, built the way the portfolio's ADD-A-PROJECT.md asks.

**What was built.**

| File | What it is |
|---|---|
| `scripts\build_site.py` | Generates the page into the folder named by `SITE_DIR` (in `.env`) or `--out` |
| `site\index.html` | The front page's text, with placeholders the build fills |
| `site\page.css` | The page's style sheet, inlined into each generated page |
| `site\customer-segmentation.png` | The portfolio card's screenshot, 1200 × 675 |
| `tests\test_site.py` | 11 tests |
| `requirements.txt` | `markdown==3.11.4` added, to render the documents |

**What the build produces** (21 files, about 4.5 MB): the front page; the six notebooks as HTML, from their saved results; six documents as HTML (Project Brief, Development Guide, Learning Guide, Tool Design, Market Research, and `data\README.md` as Data Sources); an index page for each; six charts taken from the notebooks' saved outputs, named for what they show.

**Decisions.**
- **Generated, not hand-made.** The portfolio's rule is that a project's folder may be replaced on every build, so nothing in it is edited by hand. The build starts by emptying the folder.
- **A guard on the target.** The build refuses any folder not named `customer-segmentation`, so a wrong setting cannot empty another folder.
- **Charts come from the notebooks' saved outputs,** so the page shows exactly what the notebooks show.
- **No outside scripts or fonts.** The notebook export normally loads two scripts from public servers; the notebooks need neither, so they are removed. The pages use the system's own fonts.
- **Documents link to each other on the site, and to GitHub otherwise.** Security.md, Disaster-Recovery.md and the other working documents are not published; links to them go to the repository.
- **Front-page numbers are typed, not computed.** Each was copied from the Development Guide's records of the notebooks.

**How it was checked.**
- The 11 tests build the page into a temporary copy of the portfolio folder and check: every expected file exists; the portfolio's `index.html` and `styles.css` are untouched; the screenshot is the only file written outside the folder; every page has the noindex tag, the back bar link, the favicon and the back bar as the first thing in the page; no page defines the portfolio's own classes or copies its style sheet; every link into the site is absolute and leads to a real file; no page loads an outside script; no page holds the owner's surname or a personal email; the footer names the company; a wrongly named folder is refused; `SITE_DIR` is read from `.env`; document links are rewritten correctly.
- The page was served locally with the portfolio's real `backbar.css` and opened in a browser (Chrome) at 1440 pixels wide. The front page, a notebook page and a document page were looked at in full.
- Every number on the front page was compared with the Development Guide's records of the notebook results.
- All 130 tests passed.
- **Checked after publishing (same day).** The owner built the page on the project PC and pushed it in the Schirko repository (commit 4d7b847). The PC's build was compared with the build here: the front page, a document and a notebook page are identical apart from Windows line endings, and the build wrote 21 files. The portfolio's `index.html` was last changed before the build ran, so the build did not touch it. The live page was then opened in a browser: it loads with the back bar and the footer "An IntelliDec LLC project"; all 27 portfolio links found on the front page and the two index pages answer 200 and carry the `noindex` header. The card screenshot in this repository was re-saved during the owner's commit (same picture, different file bytes) and is kept as committed.

### Step 27 — The tool's first piece: privacy settings and a file check (2026-12-19, items 63 and Milestone 10)

**What we were looking for.** A FastAPI app with the portfolio's privacy rules built in from the first line, and the first thing a visitor can do: upload a sales file and see that it can be read, with the file never stored.

**What was built.**

| File | What it is |
|---|---|
| `app\main.py` | The app: start page, `POST /check`, `robots.txt`, `/health`, friendly error pages, and middleware that adds the privacy and security headers to every response |
| `app\uploads.py` | Reads an uploaded file into memory with a streaming multipart parser and the size limit; reads a CSV and describes it |
| `app\settings.py` | Title, footer, robots value, and the two limits from environment variables |
| `app\templates\` | `base.html`, `start.html`, `checked.html`, `problem.html` |
| `app\static\app.css` | The tool's styles, with a dark mode |
| `tests\test_app.py` | 30 tests |
| `requirements.txt` | FastAPI, uvicorn, Jinja2, python-multipart and httpx2 added, pinned |

**The important finding.** FastAPI's usual upload handling (Starlette's form parser) keeps each file in a "spooled" temporary file: in memory up to 1 MB, then written to disk. Read in Starlette 1.11.2's source (`spool_max_size = 1024 * 1024`) and confirmed by a test that blocks temporary files and uploads 1.9 MB through it: the block was hit. So the app reads uploads itself. This is the kind of detail that would have made the "nothing is stored" promise untrue without anyone noticing.

**Decisions.** Recorded in section 5: the app's own upload reader; CSV only for now; no JavaScript so far. Also: FastAPI's developer pages are switched off; the result page is marked not to be cached; HSTS is sent so browsers keep to HTTPS once the tool is live.

**How it was checked.**
- 30 tests: the privacy and security headers on every kind of response, exactly once; the robots tag, footer and absence of outside resources and scripts on every page; robots.txt allows crawling; developer pages off; a good CSV described correctly; semicolons and Windows text read; the no-disk test (with the check that the test would catch FastAPI's usual handling); no file name or content in any log; size limit (both while reading and from the declared size); row limit; five kinds of bad file get plain messages; a missing file; a request that is not an upload; names from the file escaped; settings from environment variables.
- The app was run under uvicorn: the style sheet carried the noindex and Content-Security-Policy headers, a real upload of `iowa-stores.csv` returned the result page, and the log held only the request lines.
- The start, result and error pages were opened in a browser (Chrome) and looked at.
- All 160 tests passed (130 before, plus 30).
- Not yet checked: on the project PC; on the live address (item 74).

### Step 28 — Tool step 2: matching the columns and the file check (2026-12-21, item 72)

**What we were looking for.** The next two pages of the tool's plan (Tool-Design.md, pages 2 and 3): the visitor confirms which column holds what, and the file is checked before any answer is worked out from it.

**What was built.**

| File | What it is |
|---|---|
| `segmentation\columns.py` | Reading dates and money in many formats; guessing the customer, date, amount, product, account type and zip code columns; checking the visitor's choice |
| `segmentation\filecheck.py` | The file check, and the month chart as inline SVG |
| `app\store.py` | Holding an uploaded file in memory under a random token, with idle expiry, a total cap and "forget" |
| `app\main.py` | Routes are now `POST /upload` (read, hold, guess), `POST /check` (check), `POST /forget` (delete); the pages after the upload accept only small url-encoded forms |
| `app\templates\` | `match.html`, `checked.html` (rewritten), `deleted.html`, `_forget.html`; `start.html` reworded |
| `scripts\make_sample_sales.py`, `data\sample\iowa-sample-sales.csv` | A small export-style sample file for trying the tool |
| Tests | `test_columns.py` (22), `test_filecheck.py` (10), `test_store.py` (5), `test_tool_flow.py` (12), and `test_app.py` updated for the new routes (33, up from 30): 52 more in all |

**What changed in the promise to visitors.** The first piece said a file was discarded as soon as its page was made. A second page needs the file again, so it is now held in memory for up to 30 minutes after it was last used, and can be deleted at once. This is within the owner's decision of 2026-12-17. The start page, the Users Manual and Security.md say the same thing.

**Faults found by the tests while building.**
- `create_app(store=...)` silently replaced a test's store with a new one, because an empty store counts as false in Python (`store or MemoryStore()`). Fixed with `if store is None`; the expiry test now exercises the real store.
- The odd-month rule (twice the usual month) missed a month whose lines exactly doubled. Changed to three-quarters more, or half as many.

**Checked on real data.** The sample file's columns are all guessed correctly. The project's Iowa table, shaped as an export and with every line from 16 October repeated (as the state's published file had it), was run through the check: it reported 17,411 repeated lines (17.7%) and flagged November as far above the usual month. 17,411 is the number of order days found doubled in the original fault.

**How it was checked.**
- All 212 tests pass.
- The start, matching, check and deleted pages were opened in a browser (Chrome) and looked at, with a clean file and with the repeated-lines file.
- Not yet checked: on the project PC; on the live address (item 74).

### Step 29 — Documents standard 11 and instructions 11, partly adopted (2026-12-21)

The owner's instructions moved to version 11 and the documents standard to version 11 (read from IntelliDec Desk's copy on disk). Adopted now: the project is recorded as a *business* (it serves the public), with revenue and costs added to the Project Brief; the task list says what each priority means; the Learning Guide has a *Rules for working on this project* section; the Users Manual has a section per kind of user; Disaster-Recovery.md points to the shared server recovery document (which does not exist yet). Item 68 is closed: standard 10 answered it (names inside paths, addresses and account IDs stay). Still to do, in item 75: the Case Study, and Mermaid diagrams. Site-Milestones.md records **Docs standard:** 11 (partial, see 75) and **Instructions:** 11.

### Step 30 — The IntelliDec security checklist, version 3 (2026-12-22)

**What was asked.** IntelliDec Desk asked every project to work through its security checklist (`B:\Development\Python\IntelliDec-Desk\docs\Security-Checklist.md`, version 3, 53 items) and record the result in Security.md, keeping everything already there.

**What was done.**
- The checklist section from the Desk's template was added at the end of Security.md, with every row filled in: 11 Done, 7 Partly, 12 Not yet, 20 Doesn't apply, 3 Shared.
- An *Incident plan* section was added (item S37), placed before the before-push check.
- Every Partly and Not yet points to a task: new items 77 to 84, and the existing 56, 71 and 74.
- Site-Milestones.md records **Security checklist:** 3.

**Checked, not taken from memory (2026-12-22).**
- `pip-audit` on requirements.txt: one advisory in Pillow (pulled in by matplotlib), with no fixed release yet and not reachable from this project; recorded in Security.md with the reason.
- Every pinned version compared with the latest release: all current except FastAPI, raised from 0.168.3 to 0.168.4 and tested.
- gitleaks 8.30.0 over all 24 commits of the git history and over the working copy: no leaks. Every commit carries the GitHub no-reply address; the only mention of a mail provider in the history is the test that checks pages contain none.
- The code searched for shell, eval, exec, query and redirect calls: none.

**Fixed during the review.**
- **Crash pages lost the security headers.** The headers were added by ordinary middleware, which in Starlette runs inside the last-resort error handler, so an unexpected error's "500" page would have gone out without the noindex header or the Content-Security-Policy. A small separate test confirmed it. The app is now a `ToolApp` that applies the headers outside everything, and unexpected errors show a plain page with no stack trace or file names. Two tests were added: a forced crash, and a cross-origin request (no access granted).
- FastAPI raised to 0.168.4.

**Not done, and why.** Everything about the live address (HTTPS, certificates, headers seen from outside, scans, monitoring, the container) waits for the deploy (items 74, 78 to 80). The owner's account settings (MFA, the repository's security settings) and the PC's Jupyter port can only be checked by the owner (items 77, 82, 83).

**How it was checked.** All 214 tests pass. Every row of the checklist section was re-read against the code and the documents it cites.

### Step 31 — Milestone line, milestones page and back bar link (2026-12-22, item 85)

**What was asked.** The portfolio project now tells employers that every project runs on a written plan of milestones. It asked this page for:
- one line under the title, built from `docs\Site-Milestones.md` at every build, making clear what is being worked on now;
- a link from that line to `/scott/customer-segmentation/milestones/`, listing each milestone with its status and done date and none of the internal detail;
- the same page in the back bar's links.

The notebooks index was already right. The live tool needs no separate mention: milestones 10 to 12 (tool built, pre-launch checklist, live) already tell employers it is coming.

**What was built.**

| File | Change |
|---|---|
| `scripts\build_site.py` | `read_milestones()` reads the plan's table and drops anything in [square brackets]. `current_milestone()` picks the first milestone In Progress (or else the first not Done). `milestone_line()` writes "Milestone 9 of 13 · Tool design agreed (in progress)": the "Phase N:" prefix and the words in brackets are left out of the line, kept in the table. The build fills `{{MILESTONE_LINE}}` on the front page, writes `milestones\index.html`, adds Milestones to the back bar (Overview · Notebooks · Milestones · Docs) and prints the line |
| `site\index.html` | The line under the title, linked to the milestones page |
| `site\page.css` | Styles for the line and the table. On phones the # column is hidden and long names wrap, so the dates fit |
| `site\customer-segmentation.png` | Card screenshot retaken (1440 × 810 window, resized to 1200 × 675), so it shows the new line and back bar link |
| `tests\test_site.py` | 4 tests: the plan is read without internal detail and the line is right for in-progress, planned-only and all-done plans; the line sits between the title and the lede and links the page; the page lists every milestone, and every Done milestone has a date; every page's back bar links the page |

**Decision.** The line names the milestone in progress rather than counting those done: the card says "In progress", so the line says what is being worked on. Two milestones are in progress (9 and 10); the line names the first.

**How it was checked.**
- The page tests (15) pass, building from the real notebooks and documents in a temporary copy of the portfolio folder.
- The build was served with the portfolio's real `backbar.css` and the front page and milestones page were opened at 1440 and 390 pixels wide. The milestone table fits a phone without sideways scrolling.


### Step 32 — Instructions version 14 adopted (2026-12-22)

**What changed in the instructions.** Version 14 widens the name exception to the whole employer portfolio (schirko.com/scott), says letters from IntelliDec Desk are not saved as project documents, and asks each new chat to check for Desk letters first.

**What was done.**
- Desk letters checked with the Desk's letters tool: none open for this project.
- `Site-Milestones.md` now records **Instructions:** 14.
- Item 75 no longer asks for a Case Study (the standard made it optional); the Mermaid diagrams stay.
- The feedback the owner sent the Desk is recorded as items 86 to 90 ("Desk:"), so it is closed when a later standard or checklist answers it. The two points about the instructions themselves (the name exception and saving Desk letters) were answered by version 14 and need no item.

**How it was checked.** The full test suite still passes (218); the task list tables were checked for the right number of columns.

### Step 33 — Tool step 3: the demonstration on the sample (2026-12-23, item 76)

**Why.** A visitor (an employer, or a distributor deciding whether to trust the tool) should be able to see it work without handing over a sales file. Tool-Design.md planned a built-in demonstration on the Iowa data. It was planned to arrive with the first answer page; it was built now instead, because the matching and check pages are already worth showing and the answer pages will simply extend the same path.

**What was built.**

| File | Change |
|---|---|
| `app\settings.py` | Where the sample is (`data\sample\iowa-sample-sales.csv`), its name, and its source and licence (Iowa Liquor Sales 2025, Iowa Department of Revenue, CC BY 4.0) with links. `Settings.sample_file` lets a test point elsewhere |
| `app\store.py` | A held file can be marked as the sample. The sample does not count against the cap on visitors' files (it is one shared copy). `forget()` now returns what it removed, so the next page can say "The sample is closed" rather than "Your file has been deleted" |
| `app\main.py` | The sample is read once at start-up (if it is missing, the button is hidden and `/demo` says so). `POST /demo` accepts only the small plain form, holds the sample under a new token and shows the match page. The match page is now built by one helper, `show_match()`, used by the upload, the demo and a failed match. The sample is read with a row limit of at least 100,000, so a lower visitor limit cannot break it |
| `app\templates\start.html` | A "Try it with sample data" card above the upload box |
| `app\templates\match.html`, `checked.html`, `deleted.html`, `_forget.html` | Sample wording: "You are trying the sample file", "The first rows of the sample", "Close the sample", and a link back to upload your own |
| `app\templates\_sample_credit.html` | New: the CC BY credit (source, licence, what we changed), on every sample page |
| `tests\test_demo.py` | New, 11 tests (below) |
| `tests\test_app.py` | The page test now includes the sample's match page and allows exactly two outside links, the sample's source and licence; it also checks that no `src` points outside the tool |
| `tests\test_store.py` | Follows `forget()` now returning the removed file |

**Decisions.**
- **One shared copy.** Every press of "Try the sample" gets its own token (so one visitor's "Close the sample" never affects another), but all tokens point to the same bytes read at start-up. A test confirms both tokens hold the very same object and that held bytes stay at zero.
- **Outside links for the credit.** Until now the pages linked only to the tool, the project page and the code. CC BY 4.0 asks for the source and the licence to be named, so the sample pages link to both. They are plain links, nothing is loaded from those sites, and no referrer is sent.
- **The rate limit (item 71) should cover the demo too.** Each press adds a small entry to the memory store for 30 minutes; item 71 and the S26 row in Security.md now say so.
- **The deploy must ship the sample (item 80).** Without it the button simply disappears, which is safe but would lose the demonstration.

**A bug found while building.** The first version reused the visitors' row limit for the sample. The page test, which runs with a 1,000-row limit, hit an unhandled error and got the plain 500 page. Fixed as above, with a test (`test_the_sample_is_not_held_to_the_visitors_row_limit`) and a plain message if the sample is ever damaged.

**How it was checked.**
- `tests\test_demo.py` (11 tests): the sample is in the repository with the expected header; the start page offers it and links its source; the demo's match page guesses Sold To, Inv Date, Ext Price and Zip and leaves product and account type empty, is marked no-store and noindex, and shows the credit; the check reports 10,931 lines, 300 customers, 45,678,561.96 and 232 negative lines (the same figures found when the sample was first checked, Step 30), with the month chart; two visitors get different tokens and share one copy; the sample works with a full store; closing it; `/demo` refuses a 2 MB multipart body and a GET; with no sample the button is hidden and `/demo` answers 503; a damaged sample gives a plain message; a 1,000-row visitor limit does not stop it.
- The full suite: 229 passed.
- The tool was run with uvicorn and the start, match and check pages were opened in a headless Chrome at 1200 pixels wide, and the start page at 390. The card, the credit and "Close the sample" display correctly; nothing overflows on a phone. One wording change came from looking: "See every step" became "See how it works", since the answer pages are not built yet.

### Step 34 — Instructions version 15 adopted (2026-12-24)

IntelliDec Desk's letter of 2026-12-23 listed what changed from version 14. Each change against this project:

| Change in version 15 | What it meant here |
|---|---|
| Artifacts and Claude Docs don't count as saved | Nothing changed: this project has made none; every file is in the project folder |
| Check Desk letters whenever the owner says one is waiting | A way of working; this letter was checked that way |
| Until a project has tests, the build's checks stand in | Doesn't apply: the project has 229 tests |
| Proxy logins are secrets; admin addresses are never written in docs | Nothing was written before. Disaster-Recovery.md now says so and names the password-manager entry `Coolify admin` |
| Disaster-Recovery.md covers this project's part and links to the shared document | The shared document now exists, so the pointer became a link. The schirko.com DNS host (GoDaddy) was recorded from it, for the planned `segments` record |
| Health checks inside a container use 127.0.0.1 | Added to item 80, the Dockerfile task (no container exists yet) |
| The standard's section 2 decides the documents | This project keeps the full business set already; the standard is still version 11 |
| Users-Manual admin tasks that need a terminal point to the Training Guide | Already so; one more pointer added for a missing or damaged sample |
| credits.csv may sit next to the assets; docs\images\ is for document charts only | Nothing to move: credits.csv has no rows yet, and the project page's screenshot stays in `site\` |

Also: one rule added to the Learning Guide's rules (the sample is only read and is rebuilt by its script). Site-Milestones.md records **Instructions:** 15. The security checklist is still version 3 and the standard still 11, so neither needs re-checking.

**How it was checked.** The full test suite passed (229); the task list tables were checked for the right number of columns; the link to the shared document was checked to resolve from `docs\` on the PC.

**MFA confirmed (same day).** The owner confirmed MFA is on for every account that controls the project: GitHub, the schirko.com registrar and DNS (GoDaddy), OVHcloud and Coolify. Security.md S4 moved from Not yet to Done (the checklist now stands at 12 Done, 7 Partly, 11 Not yet, 20 Doesn't apply, 3 Shared) and item 77 is closed. Desk item 90 stays open: the checklist itself still asks each project to record S4.

### Step 35 — Tool step 4: the first answer, who is slipping away (2026-12-24, item 91)

**Why this one first.** Tool-Design.md puts question 2 first because a sales manager can act on it the same day, and its rules were already built and tested in notebook 03 (Step 20, `segmentation\attrition.py`).

**The owner's decision.** Judge each customer as of the **last date in the file**, not today (recommended by the project manager, agreed 2026-12-24). An export from months ago would otherwise show every customer as gone quiet.

**What was built.**

| File | Change |
|---|---|
| `segmentation\slipping.py` | New. `customer_days()` turns the visitor's table into one row per customer per day, net of credits, leaving out lines the file check calls unreadable. `find_slipping()` runs the notebook's `rhythm()` and `spend_change()` as of the last date, adds 12-month spend, flags buying less only for customers on rhythm, ranks largest first, totals each status, and raises the warnings. The tested cut-offs are named constants at the top |
| `app\main.py` | `POST /slipping`. The token-and-columns form reading that `/check` did is now one helper, `held_and_mapping()`, shared by both pages, so both refuse the same things the same way |
| `app\templates\slipping.html` | New: the status table, "Read this first", the three lists (25 largest each), "How sure is this?" and "Back to the file check" |
| `app\templates\_carry.html` | New: the hidden token and column fields, so a page can pass the visitor's choices on without saving them |
| `app\templates\checked.html` | "What's next" became "The answers", with the **Who is slipping away?** button |
| `app\static\app.css` | Number columns right-aligned, the list tables, and a status table that fits a phone |
| `tests\test_slipping.py` | New, 12 tests (below) |

**Two deliberate changes from notebook 03, both tested.**

1. **A day with only returns is not an order.** The notebook counted every store-day; 1,829 Iowa store-days (at 888 stores) net to zero or below. The page leaves them out of the rhythm but keeps them in spend. On the full Iowa year at 31 December 2025 this moves exactly one store:

| Status | Notebook 03 | The page | Why different |
|---|---|---|---|
| On rhythm | 1,955 | 1,954 | One store's latest "order" was only a return |
| Overdue | 26 | 26 | — |
| Gone quiet | 108 | 107 | As above |
| Too new to judge | 154 | 156 | Two stores have fewer than 6 real order days |
| Buying less | 183 | 182 | One store moved out of "on rhythm" |

2. **The small-account floor scales with the file.** Iowa's fixed 2,000 dollars was 11% of its median store's base quarter (18,181 dollars). The page uses 10% of the median customer's base quarter, which is 1,818 dollars on Iowa and gives exactly the notebook's 183 when the return-day change is set aside. A first idea, 0.1% of the whole quarter's spend, was rejected before it was used: on Iowa that would have been about 104,000 dollars, 50 times stricter than what was tested.

**Results on the sample (31 December 2025).** 260 on rhythm (97.7% of 12-month spend), 2 overdue (194,523), 16 gone quiet (667,855), 22 too new (177,840), and 24 of those on rhythm buying less (2,207,152). The small-account floor is 1,862. Both the holiday and the seasons warnings appear, as they should for a one-year file ending on 31 December.

**How it was checked.**
- **A second calculation.** The sample's figures were worked out again from the raw CSV with plain pandas (its own date and amount parsing) and the notebook's `rhythm()` and `spend_change()`: 260 / 2 / 16 / 22, 24 buying less, floor 1,862, overdue spend 194,523, total 45,678,561.96. The page shows exactly these, and a test checks them.
- `tests\test_slipping.py`, 12 tests: lines on one day become one customer-day and unreadable lines drop out; a file from 2021 is judged as of its own last date; a weekly customer three weeks late is gone quiet while a monthly one at the same date is on rhythm, with overdue and too-new cases; a returns-only day is not an order but counts in spend; when the whole market doubles, a flat customer is buying less (change −50%) and no one else is; multiplying every amount by 1,000 changes nothing but the floor; each warning appears when it should and none on a plain two-year file; the full Iowa year gives the table above; the check page's button carries exactly the chosen columns; the sample page shows the second calculation's figures; lists are largest first and capped; an expired token, a wrong column, a GET and a multipart body are all refused.
- The full suite: 241 passed.
- **Timing.** A million-line file (the Iowa store-days repeated) took 4.0 seconds to turn into customer-days, almost all of it reading dates, and 0.1 seconds to judge. Fine for now; item 94 would keep the parsed table with the held file.
- **Looked at.** The page was run with uvicorn and opened in a headless Chrome at 1200 and 390 pixels wide. Fixes made from looking: the buying-less table was too wide (shorter headings, headings allowed to wrap); lists ran into the next heading (space added); the heading and its line both said "Worth a call" (heading shortened to "Overdue"); on a phone the status table hid its Share column (tighter cells); the "How sure" table's heading did not fit the buying-less row (now "What happened in the next 3 months").

**New task items.** 92 (download the lists as CSV), 93 (let the visitor change the cut-offs), 94 (keep the parsed table), and 95 to 97 for the other three answer pages.

### Step 36 — Tool step 5: the second answer, who buys alike (2026-12-24, item 95)

**Why.** Question 1 is the project's original question (the college project was about exactly this), and notebook 04 had built and tested the method on the Iowa year (Step 21).

**What was built.**

| File | Change |
|---|---|
| `segmentation\alike.py` | New. `spend_by_product()` turns the visitor's table into spend by customer and product value, plus order days (days netting above zero, as on the slipping-away page). `find_groups()` applies the written rules below, then runs k-means, names the groups, measures the border margin (notebook 05's 0.10), and cross-checks with Ward |
| `app\main.py` | `POST /alike`, using the same `held_and_mapping()` helper; answers 422 in plain words when no product column was chosen |
| `app\templates\alike.html` | New: groups table, who was left out, "Read this first", the mix table with leans in bold, the group lists, and "How sure is this?" with the evidence for 2 to 6 groups |
| `app\templates\checked.html` | A **Who buys alike?** button, greyed out with a note when no product column was chosen |
| `app\static\app.css` | Leans in bold, the chosen row in bold, a greyed-out button |
| `scripts\make_sample_sales.py` | Rebuilt to read the raw Iowa download and write one row per store, per order day, per product group (the 12 spirit families), for the same 300 stores; it stops unless every store-day matches the processed table to the cent. Tested here on a small made-up download (with repeated lines, like the real one). **Not yet run on the real file:** item 98 |
| `tests\test_alike.py` | New, 12 tests (below) |

**The written rules, each checked against notebook 04 on the full Iowa year.**

| Notebook 04 decided by looking | The page's rule | Iowa result |
|---|---|---|
| Stores with at least 5,000 dollars and 6 order days | 6 order days and 7.5% of the median customer's spend (5,000 was 7.4% of Iowa's median store, 67,673) | Floor 5,075 dollars; 2,083 stores grouped against 2,085 |
| 48 category names gathered into 12 families by hand | The visitor's own values; the 11 with the most spend kept and the rest together as "Everything else" | Not needed: Iowa's 12 families went in as they were |
| 3 groups, from four kinds of evidence | Of 2 to 6, the best silhouette among the groupings whose worst 5% of 30 resamples still match at 0.80 or better | 3 groups: silhouette 0.225, worst 5% 0.93 (4 groups: 0.75, not stable) |
| Groups named by hand from what they buy | A group leans to a product group at 1.3 times the average customer's share **and** 5 points above it; up to two leans in a name; no lean is "Broad-range buyers" | Leans to Whiskey liqueur (1,067), Broad-range buyers (799), Leans to Tequila and Brandy (217) |

Against the notebook's groups: 99.6% of the 2,083 stores in common are placed the same, and the pairing is the obvious one (whiskey-liqueur, broad-range, tequila-and-brandy). The page counts 242 stores on a border, as notebook 05 did. Ward, on the page, agrees on 89% (notebook 04: 86%, run on all stores rather than the page's settings).

**Decisions.**
- **A lean must be relative and material.** The first rule used only "1.3 times the average". On Iowa it named the broad-range group "Leans to Gin", because gin rose from 1.0% to 1.9% of spend. Adding "and 5 points above" gave the notebook's three names. With the 5-point test the broad-range group's nearest candidate is American whiskey at 4.6 points, close to the line; the name could flip on another file, which is acceptable because the shares are shown next to it.
- **Each group's biggest shares are shown under its heading,** not the products it leans to most against the average. The first version listed "Dates 10% (average 15%)" for a group that buys less dates than average, which reads as a lean.
- **30 resamples, not notebook 04's 100,** so the page answers in about 3 seconds on Iowa's 2,083 stores (2.7 seconds, timed here; the stability figures differ from the notebook's in the second decimal).
- **Ward on at most 3,000 customers,** because its memory grows with the square of the customers. The page says when it used a sample.
- **Not carried over yet:** the half-year check (item 100) and gathering product values into groups on the page (item 99).

**How it was checked.**
- `tests\test_alike.py`, 12 tests: three made-up kinds of customer (mostly apples, mostly bread, an even mix), with sizes varying tenfold, are found exactly, named, and Ward agrees fully; making half the customers 1,000 times larger does not change any customer's group; customers below the order-day and spend floors are left out; 19 product values become 11 plus "Everything else" with a warning; too few customers or one product value gives no groups and says why; the k rule picks the best stable silhouette, or the most stable when none is; a doubling from 1% to 2% is not a lean; spend and order days are read correctly from a file with credits and blanks; the full Iowa year gives the table above; the page shows the three groups, the chosen k and the agreement; without a product column the button is greyed out and the page answers 422; an expired token, a GET and a multipart body are refused.
- The full suite: 253 passed.
- **Looked at** in a headless Chrome at 1200 and 390 pixels. Two fixes came from it: the group lines now show the biggest shares (see above), and "0 on a border" became "None on a border". On a phone the wide tables scroll sideways inside their frames, as on the other pages.
- **Waiting on item 98:** the sample has no product column, so "Try the sample" cannot show this page yet. When the sample is rebuilt, its row count, the file check's figures and the slipping-away figures are re-checked, the sample's tests updated, and this page checked on it.

### Step 37 — Docs standards 12 to 14, instructions 16 and 17, and the coding baseline (2026-12-27)

**Why.** IntelliDec Desk sent three letters (instructions 16 and 17, and a request to copy the Claude project's files). Together they move the project from docs standard 11 to 14. Standards 12 to 14 also carry three of this project's own suggestions (items 67, 69, 86).

**The Claude project's files.** Checked with the Projects tool on 2026-12-27: the Claude project holds no documents and no uploads (knowledge size 0). Nothing was copied, and no `claude-project-files\` folder was made.

**What each version meant here.**

| Version | Change | What was done |
|---|---|---|
| Standard 12 | Every change gets a new version | Item 86 (the Case Study changed without a new version) closed |
| Standard 12 | 3.3: a Data sources table | Added to section 4 (three datasets, with source, licence and download date) |
| Standard 12 | 3.9: launch for a free app or portfolio piece is its first public release | Item 67 closed; Pre-Launch-Checklist.md already treats the first public release of the tool as the launch |
| Standard 12 | 3.14: a notebook's first code cell prints the computer, Python version and date | Added to all six notebooks; item 69 closed |
| Standard 12 and 13 | `Technical-Design.md` for every project with code | Written from template version 4: architecture with one diagram, data model, every route and command, 25 business rules each with the test that proves it, design decisions pointing to section 5, quality, gaps and the (empty) code review log |
| Standard 14 | The coding baseline (3.20) | Adopted, below |
| Instructions 16 | Agents and skills: propose where a task repeats | Reviewed; one proposal, for every project (item 103, "Desk:"). Nothing in this project repeats on its own often enough to earn an agent; the answers are computed, and no language task recurs |
| Instructions 16 | Secrets in Coolify or a git-ignored `.env`; default admin paths count; live data stays on the server | Nothing to change: the tool has no secrets, no admin path and keeps no data. `.env` holds only `SITE_DIR`, a local path, and is git-ignored |
| Instructions 17 | Code reviews by Local-LLM-Lab, saved in `docs\code-reviews\` | Technical-Design.md section 8 is ready; none has arrived yet |
| Instructions 17 | Four status bullets, adding "where we left off" | In use from this reply |

**The coding baseline, step by step.**

1. **Files added:**
   - `.pre-commit-config.yaml`;
   - `baseline\run_tests.py`, `baseline\check_notebooks_ran.py` and `baseline\rerun_notebooks.py`, copied exactly from IntelliDec Desk's `Coding-Baseline.md`;
   - `pyproject.toml`, new: the Ruff section with `target-version = "py314"` for the owner's PC, and an empty `no_rerun` list;
   - `requirements-dev.txt`, with the versions current on 2026-12-27.
2. **`requirements.txt` split:** pytest, httpx2 and jupyter moved to `requirements-dev.txt`, so the deployed app (item 80) never installs them.
3. **Ruff over everything:** 61 findings.
   - `ruff check --fix` fixed 29 safe ones (13 unused imports, 12 import orders, and four older forms), and `ruff format` reformatted 41 files.
   - **The other 32 were fixed by hand,** not left as a task as the baseline suggests. The ruff-check hook refuses a commit that contains a file with any finding left, and the formatting commit touches exactly those files (item 104, a "Desk:" suggestion).
     - `zip()` calls got `strict=True` where the lengths must match (12, eight of them in notebooks); two more became `itertools.pairwise` and `dict.fromkeys`.
     - The two catch-alls in `app/uploads.py` are kept, marked `# noqa: BLE001` with the reason, and raise `from None`, because any failure reading a visitor's file must become one plain message.
     - `with_security_headers` no longer returns a value from one branch.
     - Lists are built directly; one unused variable and one percent-format went.
   - Ruff's "unsafe" fix for the notebooks would have written `strict=False`. It was changed to `strict=True`, and the notebook re-run proved no lengths differ.
   - Ruff now reports nothing (task 101, closed).
4. **Tests:** 253 passed before and after the formatting, in Claude's workspace.
5. **Notebooks:**
   - **Order:** the commit check showed notebooks 02 and 04 had been saved with cells run out of order (14, 15, 16 ...).
   - **Stamp:** each notebook got its run-stamp cell, and notebook 01's note that its results came from Claude's workspace was removed.
   - **Re-run test:** `baseline\rerun_notebooks.py` re-ran all six from scratch in Claude's workspace in 1 minute 53 seconds, with none failing, so none is listed under `no_rerun`.
   - **Saved results:** these will come from the owner's PC. The owner re-runs all six in PyCharm with a restarted kernel before committing them (item 102), and the commit check refuses them until then.
6. **Hook config:** `pre-commit validate-config` passed (pre-commit 4.7.0). The baseline scripts pass Ruff.
7. **Found along the way:** a Windows shortcut, `Python - Shortcut.lnk`, committed on 2026-12-22. It held the PC's network name and folder paths. It is untracked in the owner's commit, and `*.lnk` is added to `.gitignore` (Security.md).

**How it was checked.**
- The full suite before the formatting, after it, and after the hand fixes: 253 passed each time.
- `ruff check .` reports nothing; `ruff format --check .` reports every file formatted; gitleaks found no secrets in the working copy.
- The six notebooks re-run from scratch with no failures; the commit check run on them, flagging exactly the six until they are re-run.
- The hook config validated.
- Every test and function named in Technical-Design.md's business rules checked to exist, by script. Every figure in its data model checked against the files: 33,791 zip codes, 2,243 stores, 10,931 sample rows for 300 stores, 0.76 MB.
- The task list tables checked for the right number of columns.

**The rebuilt sample (item 98) and the buy-alike page on it (item 95).**
- **The rebuilt sample:** the owner ran `scripts\make_sample_sales.py` on the PC on 2026-12-24 and did not commit the result. It was found while checking the folder before writing (6.2 MB, against 0.76 MB on GitHub). It was checked against the first sample:
  - 80,372 rows for the same 300 stores and 12 product groups;
  - all 10,931 store-days and the 45,678,561.96 total match to the cent;
  - 263 negative lines, against 232 (credits now sit on single product groups, not netted within a day).
- **Tests:** four tests described the old file (its header, 10,931 rows, 232 credits, no product column), and these were updated. The slipping-away tests passed unchanged, as they should, since every store-day is the same.
- **A tiny group on the sample:** "Who buys alike" on the sample first chose 5 groups, one of them a single store. No grouping of 300 stores survived resampling, and the fallback, "the most stable", happened to be 5. A new rule leaves out any grouping with a group under 2% of the customers (never under 5) before choosing (Learning Guide, "A group of one isn't a group"). The page now shows each grouping's smallest group in the evidence table.
  - **The sample** gives 3 groups: Leans to Whiskey liqueur 133, Leans to American whiskey 103, Leans to Tequila and Brandy 42. 278 stores are grouped, with a floor of 5,376. Worked out again with plain pandas and scikit-learn, the result was the same: 278, 5,376, and groups of 133, 103 and 42.
  - **Iowa** is unchanged: the test pinning notebook 04's groups still passes.
- **Two new tests:** `test_a_grouping_with_a_tiny_group_is_not_chosen` and `test_the_sample_page_shows_the_independently_checked_groups`. Full suite: 255 passed.
- **Looked at:** the page on the sample was opened in a headless Chrome at 1200 pixels: the groups table, the mix table with leans in bold, the lists and the evidence table display correctly.
- **Smaller changes:**
  - The sample's wording on the match page and in its credit now says "one row per store, order day and product group".
  - `SAMPLE_MAX_ROWS` was raised to 200,000.
  - The Training Guide says what to do when port 8000 is taken.

**How the owner commits it, in two commits:**
1. Ruff's fixes and formatting of the existing Python files alone (the `.py` files), so they can be read apart from the rest.
2. Everything else, after re-running the six notebooks.

### Step 38 — Downloads: each answer's full list as a CSV (2026-12-30, item 92)

**Why.** The answer pages show the 25 largest customers in each list. A sales manager needs the whole list to work from: to sort it, mark who was called, and split it among reps.

**What was built.**

| File | Change |
|---|---|
| `app/downloads.py` | New. `safe_cell()` makes formula-looking text plain; `to_csv_bytes()` writes UTF-8 with a byte-order mark and CRLF line ends (what Excel expects); `slipping_table()` and `alike_table()` lay out each answer's columns; `filename()` names the file (`slipping-away-sample-2025-12-31.csv`) |
| `app/main.py` | Each answer's calculation moved into one helper (`slipping_result`, `alike_result`) used by both the page and the new `POST /slipping.csv` and `POST /alike.csv`, so the page and the file cannot disagree. `csv_download()` sends the bytes with `Content-Disposition: attachment` and `Cache-Control: no-store` |
| `segmentation/alike.py` | `firmness()`: the wording for how firmly a customer sits, moved out of the page template so the page and the download share one rule. The result keeps each customer's shares (`result.shares`) for the download's product columns |
| `app/templates/_download.html` | New: the download button, carrying the token and columns like the other buttons |
| `app/templates/slipping.html`, `alike.html` | The button under the top table ("Download all 300 customers", "Download all 278 grouped customers" on the sample); the firmness column uses `firmness()` |
| `tests/test_downloads.py` | New, 14 tests (below) |

**Decisions.**
- **CSV, not a native Excel file:** it opens everywhere, needs no new package, and matches what the tool takes in. Excel is item 73.
- **Every customer, not only the flagged ones:** a status column lets the visitor filter. On the sample, 300 rows for slipping away and 278 for buy alike (the 22 left out of grouping are not in it; the page says how many and why).
- **CSV injection:** a text cell starting with `=`, `+`, `-`, `@`, a tab or a carriage return gets a leading apostrophe (OWASP's advice). Only text is changed: numbers, negative ones included, stay numbers, and a dash inside a name (`HY-VEE #3`) is untouched.
- **Buy alike with no groups:** when a file has too few customers or one product group, the download answers 422 with the page's reason, rather than an empty file.

**How it was checked.**
- `tests/test_downloads.py`, 14 tests:
  - each of the six starting characters is escaped, and ordinary text and numbers are not;
  - the file has the byte-order mark and CRLF line ends, and quotes, commas and accents survive a round trip;
  - **slipping away on the sample:** 300 rows, statuses 260 / 22 / 16 / 2, 24 buying less, 194,523 overdue spend (the page's independently checked figures), largest first, with the right headers (CSV, attachment and file name, no-store, noindex, nosniff);
  - **buy alike on the sample:** 278 rows in groups of 133 / 103 / 42, largest group first; 12 product-share columns that add to 100% per row (within rounding); the border count matches the page's;
  - both pages' buttons carry exactly the chosen columns;
  - an uploaded file with customers named `=HYPERLINK(...)`, `+cmd`, `-2+3` and `@SUM(A1)` downloads them as plain text;
  - an expired token, a GET, a multipart body, and buy alike without a product column are refused (410, 405, 400, 422).
- Full suite: 269 passed. Ruff reports nothing.
- **Looked at:** both pages opened in a headless Chrome at 1200 and 390 pixels; the button and its note sit under the top table and fit a phone.

### Step 39 — The third answer: who doesn't fit their label (2026-12-30, item 96)

**Why.** Question 3 of the tool's brief: customers whose account type says one thing and whose buying says another. They are being treated (priced, called on, stocked) as one kind of business while buying like another. Notebook 05 built and tested the method on Iowa; this step puts it in the tool.

**What was built.**

| File | Change |
|---|---|
| `segmentation/misfits.py` | New. `latest_labels()` takes each customer's label from their latest dated line that has one and counts customers whose label changed; `find_misfits()` joins the labels to the buy-alike groups and gives each grouped customer a verdict (Fits its label, Does not fit its label, Does not fit but on a border, Not judged, No label), with the label table and caveats (no label has a typical group, customers with no label, labels that changed, more than 30 labels) |
| `segmentation/labelcheck.py` | `expected_groups()` gains `min_customers` (default 1, so notebook 05 is unchanged; the tool passes 10) |
| `app/main.py` | The grouping step moved into `group_customers()`, used by both "Who buys alike" and the label check, so the held file is read once per request. New `labels_result()`, `POST /labels` and `POST /labels.csv`. A missing label column or product column gives a 422 page saying which to choose |
| `app/downloads.py` | `labels_table()`: every grouped customer, those that don't fit first, then by spend |
| `app/templates/labels.html` | New page: the counts, the download, the label table (with why a label isn't checked), the firm and border misfit lists (25 largest each), and "How sure is this?" with notebook 05's Iowa figures. On the sample, a note that its store types are guesses |
| `app/templates/checked.html` | The **Who doesn't fit their label?** button, greyed out unless a product and a label column are chosen; the "still being built" note now names only the map |
| `data/sample/iowa-sample-sales.csv` | A **Store Type** column, guessed from each store's name with `segmentation/labels.py:store_type` (public data has no account type). 6.2 to 7.4 MB |
| `scripts/make_sample_sales.py` | Writes the Store Type column too, so a rebuild gives the same file |
| `tests/test_misfits.py` | New, 12 tests (below). `test_demo.py` and `test_columns.py` updated for the new column |

**Decisions.**
- **A label is checked only with at least 10 grouped customers** (new; notebook 05 had no minimum, because Iowa's smallest checked type had dozens of stores). Two customers in one group are not a pattern.
- **80% in one group and the 0.10 border line** stay as notebook 05 tested them.
- **The latest label wins**, because distributors re-class accounts; the page counts customers whose label changed.
- **The sample's labels are guesses, and the page says so.** Without them the sample couldn't show this answer. Adding the column needed the raw 653 MB download in the usual way, which isn't in Claude's workspace; since the type depends only on the name, it was added to the existing file and the script updated to match. A check confirmed every other column is byte for byte unchanged.
- **Not yet:** each customer's place beside it (Tool-Design page 7). It needs the places from item 97, so it is item 106.

**How it was checked.**
- `tests/test_misfits.py`, 12 tests:
  - the latest dated label wins over older and undated lines, blank labels are ignored, and changed labels are counted;
  - the rules on a made-up file: 80% of 10 sets the typical group; firmly elsewhere and on a border are told apart; 6 of 11 is spread; 9 in one group is too few; no label is its own verdict; each caveat appears when it should;
  - **the sample, independently:** notebook 05's own `check_labels`, run on the buy-alike download and store types worked out again from the names, gives 152 fit, 26 don't (18 firm) and 100 not judged; the page shows 18, 8, 152 and 100, and its label table says which labels are checked and why not;
  - every sample row's Store Type is the guess from its name, one type per store;
  - the download: 278 rows, firm misfits then border ones, largest first, headers as for the other downloads;
  - an uploaded file of 40 customers in which two "Bar" accounts buy like the "=Shop" accounts: exactly those two are found, and the label `=Shop` downloads as `'=Shop`;
  - the page and download refuse a missing label or product column (422), an expired token (410) and a GET (405); the file-check page greys out the button without a label column.
- Full suite: 281 passed. Ruff reports nothing.
- **Looked at:** the page in a headless Chrome at 1200 and 390 pixels. **The first look found a bug**: the label table said "Checked? Yes" for every label, including liquor stores at 49%. The counts were right; the template tested a pandas empty value (NaN), which Jinja treats as true. Fixed to test the reason, with a test on that column, and a new rule in the Learning Guide.

### Step 40 — The fourth answer: where each group is (2026-12-30, items 97 and 106)

**Why.** Question 4 of the tool's brief. A distributor's work is organised by place (territories, routes, warehouses), so "217 customers buy mostly tequila and brandy" becomes useful when it is followed by "and most of them are in six cities". Notebook 06 built and tested the method on Iowa; this step puts it in the tool.

**What was built.**

| File | Change |
|---|---|
| `segmentation/places.py` | New. `clean_zip()` (ZIP+4 and ".0" dropped, lost leading zeros padded); `neighbour_pairs()` (every pair of customers within 10 miles, in chunks); `gathering_test()` (notebook 06's shuffle test on those pairs, the same shuffles from the same seed); `find_places()` (places every customer judged on "Who is slipping away", counts those not placed, leaves far-off ones off the map, runs the test, within labels too when the file has them, and builds the zip-area table); `group_map_svg()` (one map per group, drawn as SVG) |
| `segmentation/columns.py` | `latest_by_customer()`: each customer's latest value of a column. The label check now uses it too |
| `segmentation/misfits.py` | Takes each customer's zip code when the file has one (item 106) |
| `app/settings.py` | `ZIP_CENTRES_FILE`: the Census zip code centres, read once at start-up |
| `app/main.py` | `places_result()`, `POST /places`, `POST /places.csv`; 422 pages for a missing zip or product column and for a column with no US zip codes, a 503 page if the Census file is missing (the other answers keep working); the label page passes zip codes |
| `app/downloads.py` | `places_table()`; the label download gains a Zip code column when the file has one |
| `app/templates/places.html` | New page: the placed count, the download, the maps, the gathering table, the zip-area table (15 largest), and "How sure is this?" with notebook 06's Iowa figures |
| `app/templates/labels.html` | Zip code beside each misfit, with a note why |
| `app/templates/checked.html` | **Where is each group?** button, greyed out without a product and a zip code column; the "still being built" note removed |
| `app/templates/_sample_credit.html` | Says the store type was added, guessed from the names |
| `app/static/app.css` | The map grid, map colours (the page's accent and muted colours, so dark mode follows), the gathered tag |
| `tests/test_places.py` | New, 15 tests (below) |

**Decisions.**
- **One map per group, not one map in many colours.** By the colour guidance used for charts here, a scatter map keeps groups apart by colour for every reader only up to three; the tool finds up to six. Each panel shows one group in the accent colour over everyone else in pale grey, so colour never has to carry which group is which.
- **No base map, drawn on the server.** Map tiles would mean an outside service and a script. The customers trace the region, as in notebook 06. Hover titles are SVG `<title>` elements, which work without a script. The maps can't be zoomed; the page says so.
- **The test on neighbour pairs.** Notebook 06's function holds a table of every customer against every other, gigabytes for a large file. Listing only the pairs within 10 miles gives identical figures (tested on random points and on the sample). At most 3,000 customers are tested, and 199 shuffles are used above a million neighbour pairs; the page says when either applies.
- **"Gathered" at p <= 0.005,** the Tool-Design wording "no more than a few shuffles in a thousand".
- **Zip areas stand in for territories.** The first three digits of a zip code are the Postal Service's regions of a few counties. A visitor's own territory column is item 108.
- **A customer far from the rest is left off the map,** outside the middle 96% of customers widened by a quarter on each side, and counted; it still counts in the tables.
- **The Census file now ships with the app.** Item 74 (deployment) and Pre-Launch-Checklist row 17 say so.
- **Not built:** notebook 06's test of whether customers slipping away are gathered (item 107).

**How it was checked.**
- `tests/test_places.py`, 15 tests:
  - zip codes cleaned (ZIP+4, ".0", 4- and 3-digit codes, junk);
  - neighbour pairs equal notebook 06's table on 150 random points, across several chunks;
  - the pairs test gives exactly notebook 06's figures, plainly and within labels;
  - **the sample:** 276 of 278 grouped stores placed (the 2 others have post-office zip codes, 52303 and 52733, checked in the raw file); tequila-and-brandy buyers gathered at 32% against 14% by chance and 18% within store types; the other two groups not gathered. Notebook 06's own function, run on the download, gives the same figures;
  - each map draws one circle per zip code of its group, and the page has no script;
  - the download has all 300 customers (298 placed), and the top zip area's customers, spend, at-risk count and spend at risk add up from its rows;
  - the label page shows each misfit's zip code, and doesn't when no zip column is chosen;
  - the refusals: missing zip or product column (422), an expired token (410), a GET (405), a column of UK postcodes (422), a missing Census file (503, with the other answers still working);
  - an Anchorage customer among Iowa ones is left off the map and counted; Boston codes saved as 2134 come back as 02134;
  - the Census file is the documented one (33,791 zip codes, 952,026 bytes).
- Full suite: 296 passed. Ruff reports nothing.
- **Looked at:** the page in a headless Chrome at 1200 and 390 pixels. The first look showed the maps using two thirds of their frame (the margin for spotting far-off customers was also the drawing margin); fixed. A test then found "10.0" customers in the zip-area table (reading a table row by row turns whole numbers into decimals when the row has some); fixed, with a rule in the Learning Guide.
- **Python 3.13 and 3.14.** Ruff, set for Python 3.14, rewrote `except (OSError, ValueError):` in 3.14's new form without brackets, which Python 3.13 can't read. The two are now separate `except` lines, which both read.

### Step 41 — Instructions 18 and docs standard 15 adopted (2027-01-01)

**Why.** IntelliDec Desk's letter of 2026-12-31: the owner put instructions version 18 in the project's instructions, which bring docs standard 15, coding baseline 15 and Technical-Design template 5.

**What changed, and what it meant here.**

| Change | Here |
|---|---|
| Notebooks' first cell prints a label from `.env`, never the computer's name (standard 3.14) | All six notebooks' first cell now reads `RUN_LABEL` from the project's `.env`, looking in the notebook's folder and its parents, and prints "unlabelled" when there is none. Its old output, which named the computer, was cleared; the owner re-runs all six (item 109). Tested: "unlabelled" with no `.env`, the label found from a subfolder, quotes stripped; only the first cell of each notebook changed; the notebook check passes |
| Ruff's `target-version` is the **oldest** Python the code must run on (baseline 15) | `py314` became `py313`: the code runs on the owner's 3.14 and Claude's workspace's 3.13, and Ruff no longer writes 3.14-only syntax (the problem found in Step 40). The server image may use either (item 74) |
| `pip-audit` on `requirements-dev.txt` too (baseline 15) | Added to the monthly routine in the Training Guide |
| Commit a notebook only after it has run; nbconvert for long runs (baseline 7, standard 3.14) | Training Guide: the nbconvert line for all six, and the rule. Learning Guide rule added |
| Ruff also formats Python blocks inside `.md` files (baseline 15) | Kept (the default). This project's documents hold PowerShell and text blocks, which Ruff leaves alone |
| The `Copy-Item` line for `.pre-commit-config.yaml` (baseline 15) | Answers Desk item 105, closed |
| Technical-Design template 5 | Header updated; section 7 already says which machine the test count comes from |
| Helpers and local models may be used without asking; one job on the graphics card at a time | No change to files: the project uses no local model |
| Code reviews after a change to personal data, and before a public release | Item 110: ask for one before deployment, because items 92, 96 and 97 changed what the tool reads from visitors' files |
| Keep local copies of the Claude project's .md files in `docs\claude-project-files\` | The Claude project has no files (checked 2027-01-01), so no folder was made; Desk item 112 asks whether that is right |
| The portfolio may show the owner's name and photo, never the personal email; the separate personal domain once planned for it is dropped | No change: the project's documents don't mention that domain, and the project page on the portfolio is the portfolio project's |
| Disaster-Recovery for hosted projects or those depending on outside services; server rules only where there's a server | No change: Disaster-Recovery.md already exists (GitHub now, the server at item 74) |
| Holding pages, Study maps, Project-Guide.md, models in the Tech stack, a project hosted on another's site | Don't apply here |

**Feedback for the Desk:** items 111 (what the first cell prints with no `RUN_LABEL`), 112 (the claude-project-files folder when there are no files) and 113 (whether business customer lists count as personal data for a code review).

**How it was checked.** The full test suite, Ruff and the notebook check after the changes; the label cell run in a temporary folder with and without a `.env`; every notebook compared with GitHub, with only its first cell changed.

## How each change is checked

Each change log row matches a Step above, and that Step records what was run, opened or compared. Rows for document-only changes were checked by re-reading the changed document.

## 7. Change log

| Date | Change |
|---|---|
| 2026-12-11 | Project connected to new GitHub repo; .gitignore added; college files moved to r-original (untracked) |
| 2026-12-11 | College assignment reviewed; three-phase plan agreed |
| 2026-12-11 | README.md and docs folder created |
| 2026-12-11 | requirements.txt, pytest.ini, segmentation package (prep.py, data.py) and 14 tests added |
| 2026-12-11 | Repository visibility (public) recorded |
| 2026-12-12 | Commit email switched to the GitHub noreply address; history re-stamped and force-pushed; Milestone 2 closed |
| 2026-12-12 | Phase 1 direction changed: no reproduction of the 2020 assignment; Milestones 3 and 4 reworded |
| 2026-12-12 | Notebook 1, data file, data README, chart style module and data check added; 17 tests |
| 2026-12-12 | Notebook 2 and clustering helpers added; Phase 1 result: two groups; 31 tests |
| 2026-12-12 | Background section on k-means and hierarchical clustering added to notebook 1 |
| 2026-12-12 | Milestones 3 and 4 closed; Phase 1 complete |
| 2026-12-12 | Phase 2 dataset research recorded; Iowa Liquor Sales recommended |
| 2026-12-12 | Goal and how it was set recorded; Market-Research.md added |
| 2026-12-12 | Audience and Phase 2 dataset decided; Milestone 5 closed; Tool-Design.md drafted; .gitignore excludes the Iowa download |
| 2026-12-12 | Tool questions approved; Iowa 2025 file downloaded; inspect script added; .gitignore rule widened to data/raw/iowa* |
| 2026-12-12 | Iowa file columns confirmed from one of five files; inspect script fixed to read all five |
| 2026-12-12 | Full-year Iowa figures confirmed: 3,044,689 rows, 2,243 stores |
| 2026-12-12 | Iowa table builder, script and 10 tests added; returns rule decided; Milestone 6 started |
| 2026-12-12 | Found every Iowa line repeated from 2025-10-16; builder now removes repeats and reports month by month; 45 tests |
| 2026-12-13 | Rebuild confirmed: 554,076 repeats removed, 2,490,613 lines, 424.8 million dollars |
| 2026-12-13 | Notebook 3 and segmentation\attrition.py added; two warning signs tested against what followed; 55 tests |
| 2026-12-13 | Notebook 4, segmentation\mix.py and segmentation\labels.py added; three groups among 2,085 stores; 97 tests |
| 2026-12-14 | Notebook 5, border margin, label check and build_groups added; 132 firm misfits among 1,447 judged stores; 104 tests |
| 2026-12-14 | Push 1b5752f checked on a fresh clone: 104 tests pass. Notebook 3 in the repo is now the owner's own run on the project PC, with no errors and every printed result identical to the build run (item 42 closed). Notebook 4 was pushed part-way through a run, with 2 of 11 code cells run; recorded as item 43 |
| 2026-12-14 | Notebooks 4 and 5 run in full on the project PC by the owner. Checked by comparing the saved copies with the build run cell by cell: no errors, same charts, every printed figure and table identical. Items 43 and 47 closed; Milestone 7 Done |
| 2026-12-14 | Notebook 6 and segmentation\geo.py added; Census 2025 zip code file added to data\raw; 2,242 of 2,243 stores placed; tequila-and-brandy buyers shown to be gathered in particular cities; 119 tests; Milestones 6 and 8 Done, Phase 2 complete |
| 2026-12-14 | Push dc22f7c checked on a fresh clone: 119 tests pass. Notebook 6 run in full on the project PC by the owner: no errors, three charts, every result identical to the build run (item 49 closed). Design proposal for the tool's first version written into Tool-Design.md for the owner's decision (items 55 to 57) |
| 2026-12-17 | Push c3ee764 checked. Owner's design decisions recorded (memory only, free portfolio version, FastAPI, schirko.com/scott). Portfolio rules read and recorded; items 58 to 62 added |
| 2026-12-18 | Documents standard 9 and instructions 8 adopted (Step 25); live tool to run at segments.schirko.com; one portfolio card; footer "an IntelliDec LLC project"; items 60 and 61 closed, 63 to 69 added |
| 2026-12-18 | Portfolio project page build added (Step 26): scripts\build_site.py, site\, 11 tests, markdown package; item 58 closed, 70 added |
| 2026-12-18 | Project page published and checked live (Step 26); item 70 closed; Milestone 13 Done |
| 2026-12-19 | The web tool's first piece (Step 27): FastAPI app with privacy headers, an in-memory upload reader and a file check; 30 tests; items 71 to 74 added; Milestone 10 In Progress |
| 2026-12-21 | Tool step 2 (Step 28): column matching, file check, in-memory holding with delete; sample sales file; 52 more tests; item 72 closed, 75 and 76 added |
| 2026-12-21 | Documents standard 11 and instructions 11 partly adopted (Step 29); item 68 closed |
| 2026-12-22 | Security checklist version 3 recorded (Step 30): incident plan added; crash pages now keep the security headers; FastAPI 0.168.4; items 77 to 84 added |
| 2026-12-22 | Milestone line under the title, milestones page and back bar link (Step 31); card screenshot retaken; 4 tests; item 85 closed |
| 2026-12-22 | Instructions version 14 adopted (Step 32); no Desk letters open; item 75 narrowed; Desk feedback recorded as items 86 to 90 |
| 2026-12-23 | Tool step 3: "Try the sample" demonstration (Step 33); 11 tests; item 76 closed |
| 2026-12-24 | Instructions version 15 adopted (Step 34): Disaster-Recovery.md links the shared recovery document; item 80 notes the 127.0.0.1 health check |
| 2026-12-24 | MFA confirmed by the owner on all project accounts; Security.md S4 Done; item 77 closed |
| 2026-12-24 | Tool step 4: the slipping-away answer page (Step 35); 12 tests; item 91 closed; items 92 to 97 added |
| 2026-12-24 | Tool step 5: the buy-alike answer page (Step 36); 12 tests; sample builder now reads the raw file (item 98); items 98 to 100 added |
| 2026-12-27 | Coding baseline: Ruff's fixes and formatter over the existing Python files, and the 32 findings Ruff couldn't fix, fixed by hand (Step 37, first commit) | 253 tests passed before and after; Ruff reports nothing |
| 2026-12-27 | Docs standards 12 to 14 and instructions 16 and 17 adopted (Step 37): Technical-Design.md, coding baseline files, run-stamp cells in the notebooks, Data sources table, items 67, 69, 86 and 101 closed, items 102 to 105 added; Claude project files checked (none) | Tests, hook config, notebook re-run, Technical-Design.md references checked by script |
| 2026-12-27 | The rebuilt sample with product groups committed (item 98) and the buy-alike page checked on it (item 95); the smallest-group rule (Step 37) | 255 tests; the sample matched to the cent; the groups recomputed independently; the page looked at |
| 2026-12-28 | The first push under the coding baseline was stopped by the push check: `test_the_sample_file_ships_with_the_app` compared the sample's raw bytes with a header ending in LF, but git on the owner's PC (which converts line endings) had restored the file with CRLF while running the commit checks. The test now compares the header line, so either line ending passes; the app reads both the same | The failing test reproduced with a CRLF copy of the sample in Claude's workspace, then passed with the fix; full suite 255 passed |
| 2026-12-30 | Downloads: each answer's full list as a CSV, with formula cells made plain (Step 38); item 92 closed; items 24 and 102 closed (done 2026-12-28) | 269 tests (14 new); both pages looked at |
| 2026-12-30 | The third answer, who doesn't fit their label (Step 39), with its download; the sample gains a Store Type guessed from names; item 96 closed, item 106 added | 281 tests (12 new); the page looked at, and a template bug found and fixed |
| 2026-12-30 | The fourth answer, where each group is (Step 40): a map per group, the gathering test, zip areas, and its download; zip codes on the label page; items 97 and 106 closed, 107 and 108 added | 296 tests (15 new); the page looked at, two display bugs fixed |
| 2027-01-01 | Instructions 18 and docs standard 15 adopted (Step 41): notebook run labels from `.env`, Ruff's target Python 3.13, pip-audit on the tools too, template 5; item 105 closed; items 109 to 113 added | Full suite, Ruff and the notebook check; the label cell tested with and without `.env` |

---
IntelliDec LLC
