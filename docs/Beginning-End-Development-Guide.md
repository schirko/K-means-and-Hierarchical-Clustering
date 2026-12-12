# Beginning-to-End Development Guide — K-means and Hierarchical Clustering

The main record of this project: every step, what was built, why, and how it was checked. The change log is at the end.

## 1. Purpose

Build a customer segmentation project around k-means and hierarchical clustering that serves three goals: learning, a professional portfolio piece, and a business product under IntelliDec LLC. The idea began as a 2020 graduate-school assignment on the same dataset. This project is a fresh build that does the analysis properly; it does not reproduce the assignment.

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

## 4. Steps completed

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

## 5. Change log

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

---
IntelliDec LLC
