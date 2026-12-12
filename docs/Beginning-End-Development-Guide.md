# Beginning-to-End Development Guide — K-means and Hierarchical Clustering

The main record of this project: every step, what was built, why, and how it was checked. The change log is at the end.

## 1. Purpose

Expand a 2020 graduate-school assignment on k-means and hierarchical clustering into a larger project that serves three goals: learning, a professional portfolio piece, and a business product under IntelliDec LLC.

## 2. Starting point: review of the college assignment

**What it was.** An R script (about 85 lines) and a Word write-up for a machine learning course, dated June 2020. It clustered the UCI Wholesale Customers dataset: 440 customers of a wholesale distributor, with annual spending in six product categories (Fresh, Milk, Grocery, Frozen, Detergents_Paper, Delicassen) plus Channel and Region columns.

**What it did.**
- Loaded the data and drew a correlation plot.
- Dropped Channel and Region and scaled the data.
- Ran k-means and chose the number of clusters with three methods: elbow (suggested 4), silhouette (suggested 2) and gap statistic (suggested 9, later 3).
- Ran hierarchical clustering and cut the tree into 3 clusters (261, 134 and 45 customers).
- Concluded that 3 clusters was the right answer.

**What was found on review (2026-12-11).**

| # | Finding | Evidence | Why it matters |
|---|---|---|---|
| 1 | The models ran on unscaled data | The script creates a scaled table `df` but calls `kmeans(custs, 3)` and `hclust(dist(custs))` on the raw table. The write-up reports sums of squares in the billions; on scaled data with 440 rows and 6 columns the total cannot exceed 439 x 6 = 2,634 | The large-spend categories dominate the distance calculation, so the clusters mostly reflect Fresh and Grocery spend |
| 2 | Nine clusters was chosen for having the lowest sum of squares | Write-up, Part 1 question 4 | Within-cluster sum of squares always falls as clusters are added, so it cannot pick a winner by itself |
| 3 | "Complete linkage" was actually Ward linkage | The script uses `method="ward.D2"` under a "Complete linkage" comment | The write-up describes a method that was not the one run |
| 4 | Two lines refer to objects that do not exist | `head(data,5)` and `fviz_nbclust(nb)` | The script does not run cleanly from top to bottom |
| 5 | Skewed data was not transformed | The write-up itself notes that outlying values were "throwing the clustering off" | Spending data has a long right tail; a log transform is the usual fix |
| 6 | A `normalize` function is defined and never used | Script, data preparation section | Dead code; the write-up says the data was normalized |

The write-up's instincts were good: it noticed the three methods disagreeing, noticed poor separation, and tried scaling as a fix. The fix did not reach the models. That gap is the core of the Phase 1 story.

## 3. The plan

Agreed 2026-12-11.

- **Phase 1: redo it right in Python.** A notebook that reproduces the college result, fixes the findings above, and shows before and after side by side.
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

### Step 2 — Review the college files and agree the plan (2026-12-11)

Read the R script and the Word write-up. Findings and plan are in sections 2 and 3.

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
- The preparation step is where the college version went wrong (the data was scaled but the models ran on the unscaled copy). Putting it in one tested function means every notebook and, later, the tool use the same checked code.
- `prepare_features` refuses bad input (missing columns, missing values, negative spend, a column with one value) instead of silently producing wrong numbers.
- Exact version pins mean the environment can be rebuilt the same way later.
- The tests use three-customer tables so each expected value can be worked out by hand. One test shows the reason for the log step: with one very large customer, two ordinary customers look identical without the log and distinct with it.

**Package versions** (latest available on 2026-12-11): numpy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, scipy 1.18.1, matplotlib 3.11.2, seaborn 0.13.2, jupyter 1.1.1, pytest 9.2.0.

**A difference from R worth knowing.** scikit-learn standardizes with the population standard deviation (divide by n). R's `scale()` divides by n - 1. With 440 customers the two differ by about 0.1 percent, which does not change cluster membership in practice, but the numbers will not match the R output to the last digit.

**How it was checked.**
- All 14 tests passed in the build environment (Python 3.13.18) with the pinned versions installed.
- Not yet checked: the same install and test run on the project PC, which has Python 3.14.7. See Enhancements-and-Bugs.md item 17. Milestone 2 stays In Progress until that passes.
- Not yet checked: the download path in `data.py`. The build environment cannot reach the UCI site. It is exercised the first time the Phase 1 notebook runs (item 18).

## 5. Change log

| Date | Change |
|---|---|
| 2026-12-11 | Project connected to new GitHub repo; .gitignore added; college files moved to r-original (untracked) |
| 2026-12-11 | College assignment reviewed; three-phase plan agreed |
| 2026-12-11 | README.md and docs folder created |
| 2026-12-11 | requirements.txt, pytest.ini, segmentation package (prep.py, data.py) and 14 tests added |

---
IntelliDec LLC
