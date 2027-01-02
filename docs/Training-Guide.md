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
pip install -r requirements.txt -r requirements-dev.txt
python -m pre_commit install
```

This takes a few minutes the first time. `requirements.txt` holds what the tool and notebooks need; `requirements-dev.txt` holds the development tools (tests, Ruff, pre-commit, pip-audit, Jupyter). The last line switches on the coding baseline's automatic checks for this folder (below).

## The automatic checks (coding baseline)

Since 2026-12-27 the project follows IntelliDec's coding baseline (Technical-Design.md, section 7). Git runs these checks by itself, from the terminal and from PyCharm's commit window alike:

| When | Check | If it stops the commit or push |
|---|---|---|
| Every commit | Ruff fixes and formats the changed Python files and notebooks | It has changed the files: look at the changes, `git add` them again, and commit again |
| Every commit | gitleaks looks for secrets in what is being committed | Remove the secret from the file; it belongs in an environment variable (Security.md) |
| Every commit, for notebooks | Each changed notebook was run top to bottom in a fresh kernel, without errors | Re-run it in PyCharm with a restarted kernel (see "Run a notebook in PyCharm") and save |
| Every push | The full test suite | Fix the failing test before pushing |

**gitleaks is a separate program**, installed once on the PC: `winget install Gitleaks.Gitleaks`, then check that `gitleaks version` works in a new terminal (8.30.1 or later). Without it, every commit stops with "gitleaks not found".

`git commit --no-verify` skips the checks; keep it for emergencies, because the code review notes any commit that skipped them.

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

## Run the web tool on this PC

```powershell
cd B:\Development\Python\K-means-and-Hierarchical-Clustering
.venv\Scripts\activate
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000 in a browser. If port 8000 is already taken by another program on the PC, add `--port 8010` to the command and open http://127.0.0.1:8010 instead. `--reload` restarts the app whenever a file in `app\` changes. Press Ctrl+C in the terminal to stop it.

How to tell it works: the start page shows "Know your customers from your sales file" and a **Try the sample** button. Press it, or upload `data\sample\iowa-sample-sales.csv`. The next page, *Match the columns*, shows 80,372 rows and 6 columns with its guesses filled in: **Sold To** as the customer, **Inv Date** as the date, **Ext Price** as the amount, **Product Group** as the product and **Zip** as the zip code. Press **Check the file**: it reports 300 customers, 1 January to 31 December 2025, a total of 45,678,561.96, no repeated lines, and a note that 263 lines have a negative amount. **Who is slipping away?** shows 260 on rhythm, 2 overdue, 16 gone quiet, 22 too new and 24 buying less; **Who buys alike?** shows three groups of 133, 103 and 42 stores. Either way you get the same pages; the sample's pages say "sample file", carry its CC BY credit and end with **Close the sample**. The sample is rebuilt with `python scripts\make_sample_sales.py`. Since 2026-12-24 it reads the raw Iowa download in `data\raw` (see `data\README.md` for where to get it), because the sample carries a product group per line; it takes a few minutes and stops if any store-day fails to match `data\processed\iowa-store-day.csv.gz`.

**The sample ships with the app.** The **Try the sample** button reads `data\sample\iowa-sample-sales.csv` once at start-up. If that file is missing the button is hidden; so the deploy must include it (item 80).

**Run it as one process.** Uploaded files are held in the app's own memory while a visitor works, so a second process would not find them. Locally `uvicorn` runs one process; on the server, never add `--workers`.

**Settings** (environment variables; none is a secret, and the defaults suit both this PC and the server):

| Variable | Default | What it sets |
|---|---|---|
| `MAX_UPLOAD_MB` | 50 | The largest file accepted, in MB |
| `MAX_ROWS` | 1000000 | The most rows accepted |
| `HOLD_MINUTES` | 30 | How long an unused file stays in memory |
| `MAX_HELD_MB` | 300 | All visitors' files held at once |

## Build and publish the portfolio page

The project's page on the portfolio (schirko.com/scott/customer-segmentation) is generated by `scripts\build_site.py` from the notebooks, the documents and the files in `site\`. Never edit the generated pages: the next build replaces the whole folder.

**Once, on a new PC:** create a file named `.env` in the project folder (it is git-ignored) holding this line:

```text
SITE_DIR=B:\Development\Python\Schirko\scott\customer-segmentation
```

**Each time the notebooks, documents or `site\` change:**

```powershell
cd B:\Development\Python\K-means-and-Hierarchical-Clustering
.venv\Scripts\activate
python -m pytest tests\test_site.py
python scripts\build_site.py
```

How to tell it worked: it prints `Built 22 files (4.5 MB)` (the count grows if pages are added), the milestone line it put under the title (for example `Milestone line: Milestone 9 of 13 · Tool design agreed (in progress)`), and `Screenshot copied to the portfolio: yes`.

The milestone line and the milestones page are read from `docs\Site-Milestones.md`, so after a milestone changes (here or in IntelliDec Desk), rebuild and publish the page to show it.

What the build writes, and nothing else:
- the folder `Schirko\scott\customer-segmentation\`, emptied and rebuilt;
- the card screenshot `Schirko\scott\images\screenshots\customer-segmentation.png`, copied from `site\customer-segmentation.png`.

It refuses to run if the target folder is not named `customer-segmentation`. It never writes the portfolio's `index.html` or `styles.css`: those belong to the portfolio project.

**Publishing** is done in the Schirko project, which deploys the portfolio:

```powershell
cd B:\Development\Python\Schirko
git status --short
git add scott/customer-segmentation scott/images/screenshots/customer-segmentation.png
git commit -m "Publish Customer Segmentation for Distributors project page"
git push
```

`git status` should list only those two paths. Coolify then redeploys the Schirko site; the page appears at https://schirko.com/scott/customer-segmentation/.

**The screenshot** is a 1200 × 675 picture of the top of the front page. To refresh it, open the page at a 1440 × 810 window, capture it, resize it, and save it as `site\customer-segmentation.png`.

## What the code folders are

| Folder | Contents |
|---|---|
| `segmentation\` | The project's Python code |
| `tests\` | The tests |
| `data\raw\` | Data files as downloaded, never edited by hand |
| `data\processed\` | Tables built from the raw files by the project's scripts |
| `scripts\` | Commands run from the Terminal |
| `app\` | The web tool: `main.py` (pages and privacy headers), `uploads.py` (reading an upload in memory), `settings.py`, `templates\`, `static\` |
| `site\` | The portfolio page's front-page text (`index.html`), its style sheet (`page.css`) and the card screenshot |
| `notebooks\` | Jupyter notebooks (added in Milestone 3) |
| `docs\` | Project documents |
| `r-original\` | Earlier assignment files, kept locally and not in git |

## Run a notebook in PyCharm

1. In the Project panel on the left, open the `notebooks` folder and double-click a notebook. Run them in order: `01-explore-and-prepare.ipynb`, `02-cluster-the-customers.ipynb`, `03-customers-slipping-away.ipynb`, `04-customers-who-buy-alike.ipynb`, `05-customers-who-do-not-fit-their-label.ipynb`, then `06-where-each-group-is.ipynb`. Notebooks 3 to 6 need the Iowa tables in `data\processed`, and notebook 6 also needs the Census zip code file in `data\raw`. All of these are in the repository.
2. If PyCharm asks which interpreter or Jupyter server to use, choose the project's `.venv` (the managed server is fine).
3. Click **Restart Kernel** in the notebook toolbar, then **Run All** (the double green arrow). Restarting first matters: the commit check only accepts a notebook whose cells ran 1, 2, 3 ... in a fresh kernel. The first run takes a little longer while the Jupyter server starts. All six together take about two minutes.
4. Scroll down as it runs. Each code cell shows its result underneath, followed by the explanation.

How to tell it worked:
- No cell shows a red error.
- The first code cell prints `Ran on project PC with Python 3.14... on <today>`: the saved results now show where they came from. The label is the `RUN_LABEL` line in the project's `.env`, never the computer's name (docs standard 3.14: on Windows it can hold the owner's name, and notebooks are published). If it prints `Ran on unlabelled`, the `.env` has no `RUN_LABEL` line: add one (below) and run again.
- Notebook 1: Step 1 prints `Check against UCI's published figures: PASSED`, and six charts appear (two explaining the methods on made-up shops, then two sets of six histograms, a bar chart and a correlation grid).
- Notebook 2: Step 1 prints `Number of groups the gap statistic rule picks: 2`, Step 2 lists 252 and 188 customers, and four charts appear (a panel of four, a scatter of dots, a tree and a stacked bar chart). Step 1 takes the longest, up to a minute, because it clusters the data several hundred times.
- Notebook 3: Step 0 prints `Stores: 2,243` and `Dollars: 424,814,286`, three charts appear (monthly sales, how often stores order, and what each group did next), and several tables follow. It runs in a few seconds.
- Notebook 4: Step 1 prints `Stores grouped: 2,085`, Step 2 prints `Number of groups the gap statistic rule picks: None` (that is expected and explained in the notebook), and Step 3 lists groups of 1,075, 793 and 217 stores. Two charts appear. Step 2 takes the longest, a minute or two.
- Notebook 5: Step 0 lists groups of 1,075, 793 and 217, Step 1 prints `Stores with a margin under 0.10: 242 of 2,085`, and Step 3 prints `Do not fit: 175 (12%), of which firm: 132`. One chart appears. It runs in a few seconds.
- Notebook 6: Step 1 prints `placed by zip code    2,237` and `Placed stores that fall inside Iowa's bounds: 2,242 of 2,242`, and Step 4 prints `hold 142 of 217 of them (65%)`. Three charts appear. Steps 3 and 6 shuffle labels 999 times, so allow up to a minute.

**The run label, once per PC.** In the project folder, this adds `RUN_LABEL=project PC` to `.env` if it isn't there yet (`.env` is git-ignored and may hold other settings, which it leaves alone):

```powershell
if (-not (Test-Path .env) -or -not (Select-String -Path .env -Pattern '^RUN_LABEL=' -Quiet)) { Add-Content .env 'RUN_LABEL=project PC' }
```

**From the terminal instead of PyCharm** (for a long run, or when Run All can't): this runs all six in order in fresh kernels and saves their results in place, about two minutes:

```powershell
.\.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace notebooks\01-explore-and-prepare.ipynb notebooks\02-cluster-the-customers.ipynb notebooks\03-customers-slipping-away.ipynb notebooks\04-customers-who-buy-alike.ipynb notebooks\05-customers-who-do-not-fit-their-label.ipynb notebooks\06-where-each-group-is.ipynb
```

**Commit a notebook only after it has run** (coding baseline 7): its saved results are then the real ones.

If a cell fails with `ModuleNotFoundError`, the notebook is not using the `.venv` interpreter. Check Settings > Project > Python Interpreter, then restart the notebook's kernel.

Running a notebook rewrites the results stored inside the file, so git shows it as changed afterwards. That is normal. Commit it when the results are the ones to keep.

## Upkeep

Recurring jobs. Each one done is logged in the Development Guide's change log.

| How often | Job | How |
|---|---|---|
| Monthly | The coding baseline's routine: the vulnerability scan and the notebook re-run | `python -m pip_audit -r requirements.txt`, `python -m pip_audit -r requirements-dev.txt` (the tools need checking too, baseline 15), then `python baseline\rerun_notebooks.py` (about two minutes; the committed notebooks are not changed). Each problem becomes a task |
| Monthly | Check for package updates and security fixes | `pip list --outdated`; update one package at a time in `requirements.txt`, run the full test suite, and re-run the notebooks if a numerical package changed |
| Monthly | Act on what the vulnerability scan found | Fix, or record the reason in Security.md (S21) |
| Monthly | Confirm the repository still restores | Clone it into an empty folder and run the tests (Disaster-Recovery.md, Restore tests) |
| Quarterly | Check the three data downloads still exist at their addresses | Open each address in `data\README.md` |
| Yearly, and after any suspected leak | Scan the git history for secrets | gitleaks (`gitleaks git .` in the project folder); record the date and result in Security.md (S35) |
| Yearly | Look for a newer Census zip code file | The Census gazetteer page; if a newer year exists, decide whether to switch (item 54) |
| Yearly | Review the goals in Project-Brief.md | Compare with what happened; update the brief |
| Once the tool is live: quarterly | Check the HTTPS certificate, the domain's renewal date and the noindex header | Coolify, the registrar, and a request to the live address |

## Not yet written

These sections are added as the milestones are built:

- Getting the Phase 2 data (Milestone 5)
- Running the segmentation tool (Milestone 10)

---
IntelliDec LLC
