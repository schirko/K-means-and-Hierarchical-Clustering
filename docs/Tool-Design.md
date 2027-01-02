# Tool Design — Customer Segmentation Tool for Small Wholesale Distributors

**Status:** the audience, design rules, four questions and build order were approved by the owner on 2026-12-12. The four questions were built and tested on real data in notebooks 3 to 6 (2026-12-13 and 2026-12-14). The tool itself is not built. The owner's decisions of 2026-12-17 are recorded below, followed by the proposal they answered.

## Who it is for (decided 2026-12-12)

A small wholesale distributor: sells to other businesses, keeps invoices in an accounting or ERP system, has no data analyst on staff, and is too small for the analytics suites built for mid-market distributors. The reasoning is in Market-Research.md.

## Design rules (decided 2026-12-12)

1. **Works on the user's own sales file.** The tool is not tied to any state, product or dataset. Iowa Liquor Sales is practice and test data only.
2. **Nothing may depend on Iowa.** No Iowa county lists, licence types or product codes in the tool's logic. Location features use what any US business has (zip code, or latitude and longitude) and public data that covers every state.
3. **Every answer says how far it can be trusted.** Stability, agreement between methods and border customers are shown, not hidden. This comes from Phase 1.
4. **Plain language first.** Each result is explained the way the notebooks explain theirs: how to read it, what it means, what to do next.

## The questions the tool answers (approved 2026-12-12)

| # | Question in the user's words | What the tool shows | What it needs in the sales file |
|---|---|---|---|
| 1 | Which of my customers buy alike? | Groups of customers by what they buy, each described in money and named by its buying pattern | Customer, product or category, amount |
| 2 | Which customers are slipping away? | Customers buying less often or less in total than their own past pattern, largest accounts first | Customer, date, amount |
| 3 | Which customers do not fit their label? | Customers whose account type says one thing and whose buying says another (Phase 1 found 54 of these among 440) | Customer, product or category, amount, plus an account type |
| 4 | Where is each group? | A map of customers coloured by group, and which groups cluster in which areas | Customer, plus zip code or address |

**Running through all four: how sure is this?** Each group carries a confidence note, and customers near a border between groups are listed as "could go either way".

## Minimum sales file

One row per invoice line, or per invoice, with at least:

| Column | Required | Used for |
|---|---|---|
| Customer name or number | Yes | Everything |
| Date | Yes | Question 2 |
| Amount | Yes | Everything |
| Product or product category | For questions 1 and 3 | What they buy |
| Customer type (the user's own label) | For question 3 | Label check |
| Zip code or address | For question 4 | Map |

The tool should run with only the required columns and switch each question on as its column is present.

## Build order (approved 2026-12-12)

1. **Question 2, slipping away.** First, because a sales manager can act on it the same day.
2. **Question 1, buy alike.** The Phase 1 method, on the larger data.
3. **Question 3, label check.**
4. **Question 4, where.**

The owner reviewed the four questions and found nothing missing.

## Question 2 as built and tested (2026-12-13)

| Status shown to the user | Rule | What the tests support saying |
|---|---|---|
| On rhythm | Up to 2 usual gaps since the last order | "Ordering as normal" |
| Overdue | More than 2, up to 4 | "Worth a call: several times more likely than normal to stop" |
| Gone quiet | More than 4 | "Probably lost" |
| Too new to judge | Fewer than 6 orders | "Not enough history" |
| Buying less | On rhythm, spend down 30% or more against the market | "Usually still down next quarter. Check for a seasonal cause first" |

Carried into the tool's design from the notebook:
- Rank every list by the account's size.
- Say when a list is drawn just after a holiday.
- With under two years of history, mark the buying-less sign as unable to allow for seasons.
- The cut-offs should be settings, not fixed values. A distributor's customers may have a different rhythm from Iowa's stores.

## Question 1 as built and tested (2026-12-13)

How the groups are made, in the order the tool would do it:

1. Turn each customer's spend into shares by product family, so size does not decide the groups.
2. Leave out customers with too little buying to judge.
3. Put every share on the same scale.
4. Weigh the evidence on the number of groups: spread removed, silhouette and stability. The gap statistic is shown when it gives an answer and marked as abstaining when it does not.
5. Run k-means, and Ward hierarchical clustering as a cross-check.
6. Name each group from what sets it apart.
7. Report how sure the result is: agreement between the two methods, and the share of customers who stay in their group from one half-year to the next.

Carried into the tool's design from the notebook:
- **The user must supply, or confirm, the product families.** Iowa's 48 names were gathered into 12 by hand. A distributor's own product categories will need the same step, and it is the part that needs their knowledge.
- **A new customer is placed with the nearest group centre.** That is already built (`nearest_group`).
- **A customer's distance from the border should be shown** (item 23), since about one in ten sits near one.
- **Any outside information the user has is used as a check, never as an input:** account type, region, price band.

## Question 3 as built and tested (2026-12-14)

| Shown to the user | Rule | What the tests support saying |
|---|---|---|
| "Firmly in this group" | Margin of 0.10 or more | Rarely placed differently by a second method or a later period |
| "On the border between two groups" | Margin under 0.10 | About half are placed differently by a second method |
| "Fits its label" | In the group most customers with that label are in | |
| "Does not fit its label" | In another group, and firmly | "Worth a look: either an unusual customer or a label to correct" |
| "Not judged" | The label has no typical group (under 80% in any one) | "Customers with this label buy in too many different ways to say" |

Carried into the tool's design from the notebook:
- **The label is the user's own account type.** It will be more reliable than a label guessed from a name, which is all the Iowa test allows.
- **The margin line and the 80% rule are settings,** with 0.10 and 80% as defaults (item 48).
- **Every misfit list is ranked by account size** and shows the margin beside each customer.
- **Wording matters.** The tool never says a label is wrong or a customer is odd. It says the two disagree.

In the tool (built 2026-12-30, Development Guide Step 39):
- **One rule added: a label needs at least 10 grouped customers to be checked.** Notebook 05 had no minimum because Iowa's smallest checked type had dozens of stores. In a visitor's file, two customers with a rare label who happen to share a group would set an "expected" group for it; that isn't a pattern.
- **The label is the customer's latest.** A distributor re-classes accounts; the latest label is the one the business acts on.
- **On the sample** the labels are store types guessed from names, because public data has no account type; the page says so. It gives 152 fit, 18 firm misfits, 8 on a border, 100 not judged, matching notebook 05's own function run separately.

## Question 4 as built and tested (2026-12-14)

| Shown to the user | How it is worked out | What the tests support saying |
|---|---|---|
| Each customer on a map | Centre of the customer's zip code, from the Census gazetteer file; the same city's average as a fallback | Right to about 5 miles. Good for towns and territories, not for streets |
| "Placed by zip code / by city / not placed" | Recorded for every customer | Nothing is dropped or guessed without saying so |
| "This group is gathered in particular places" | Share of neighbours within 10 miles in the same group, against 999 shuffles of the labels | Only said when no more than a few shuffles in a thousand match the real figure |
| "…and it is not just the kind of business" | The same test, shuffling only within each account type | |
| A row per territory | Customers, spend, mix of groups, customers and spend at risk | |

Carried into the tool's design from the notebook:
- **No address leaves the user's computer.** Placement uses a file that ships with the tool. This is a selling point for a cautious small business and should be said plainly.
- **Show the label and the place together.** Notebook 6 found that customers who do not fit their label often fit their place.

In the tool (built 2026-12-30, Development Guide Step 40):
- **One map per group, not one map in many colours.** A scatter map can only keep three groups apart by colour for every reader; the tool finds up to six. Each panel shows one group in the accent colour over everyone else in pale grey.
- **No base map.** Map tiles would mean an outside service and a script; the customers trace the region, as in notebook 06.
- **The test is notebook 06's, computed on neighbour pairs.** Same seed, same figures (tested), without an n x n table. At most 3,000 customers, and 199 shuffles above a million neighbour pairs.
- **Territories are zip areas** (the first three digits) until a visitor can choose a territory column (task 108).
- **On the sample** the page reproduces the Iowa finding: tequila-and-brandy buyers gathered (32% against 14% by chance, p = 0.001), not explained by the store type; the other groups not gathered.
- **Territories are the user's own** (item 52); counties were a stand-in.
- **A base map is needed** (item 50), chosen so that it too sends no customer data out.
- **The tool says where, never why.**
- **US only for now.** The gazetteer covers US zip codes. Other countries would need their own file.

## What the Iowa test data can and cannot exercise (2026-12-12)

| Question | Iowa columns that serve it | Gap |
|---|---|---|
| 1. Buy alike | category_name, vendor_name, item, sales_dollars | None |
| 2. Slipping away | ordered_on, sales_dollars | None |
| 3. Label check | None directly | No account-type column; a store type must be derived from store names |
| 4. Where | store_zip_code, county, address | No coordinates; use zip code centre points |

## Owner's decisions (2026-12-17)

| # | Decision | Owner's answer | Status |
|---|---|---|---|
| 1 | Where the user's sales file goes | Option A: uploaded, held in memory on the server, never written to disk or a database | Decided |
| 2 | How much to build first | A free first version with no accounts or payment, shown as a portfolio piece | Decided |
| 3 | What it is built with | **FastAPI** (the project manager had recommended Streamlit) | Decided |
| 4 | Address | Project page at schirko.com/scott/customer-segmentation; live tool at segments.schirko.com (2026-12-18) | Decided |
| — | Footer | "an IntelliDec LLC project" (2026-12-18) | Decided |
| — | Name | Not chosen | Open |

**Why FastAPI is a sound choice.** It costs more work in the first version, because every page, upload form and chart is built by hand. In return the tool looks like a product rather than a Streamlit app, the owner's Cornerpost Logic apps already use FastAPI, and it is the natural base if accounts are added later. The tested `segmentation` package is used unchanged.

### What publishing on the portfolio means (found 2026-12-17)

The portfolio's own guide (`B:\Development\Python\Schirko\scott\.portfolio-docs\ADD-A-PROJECT.md`, read 2026-12-17) sets these rules for every project:

- The portfolio at schirko.com/scott is **static files**, served by the Schirko Django app from the `scott\` folder of the Schirko repository. Each project publishes a generated folder, `scott\<slug>\`.
- **This project owns only `scott\<slug>\` and its screenshot `scott\images\screenshots\<slug>.png`. It never writes `scott\index.html` or `scott\styles.css`.** Card changes go to the owner as text, who passes them to the portfolio project.
- Every page links `/scott/backbar.css` and the favicons, starts with the `sx-backbar` markup, uses absolute `/scott/` paths and carries a `noindex` tag.
- The owner commits and pushes the Schirko repository; Coolify redeploys it.

Two consequences (both answered 2026-12-18, see below):

1. **The live FastAPI tool cannot sit inside the static folder.** The portfolio can carry the project page (findings, notebooks, docs) at `schirko.com/scott/<slug>/`, but the tool needs its own running server. Where it runs is an open question for the owner (item 60).
2. **The project's privacy rule and the portfolio pull in different directions.** The project instructions say the site should carry no personal name or photo and read as a small business with IntelliDec LLC in the footer. The portfolio is the owner's own employer-facing page and shows his name and photo. Proposed resolution, awaiting the owner: the project page on the portfolio follows the portfolio's rules; the tool's own pages carry no personal name and name IntelliDec LLC in the footer (item 61).

### Answers from the portfolio project (2026-12-18)

1. **The live tool runs at segments.schirko.com,** as its own Coolify app, linked from the project page. A path under `/scott/` was ruled out: it would fall outside the Schirko app's site lock, noindex middleware and hidden-path rule, and the portfolio's runbook would have to document a routing exception it does not control. The subdomain is **public** so employers can try the tool, and it must repeat the portfolio's privacy rules itself (Security.md, *Planned for the live tool*; item 63). The subdomain, DNS record and Coolify settings are documented in this project's Disaster-Recovery.md; the portfolio's runbook only refers to them.
2. **One card, in Data Science Projects,** not Live Sites (which is for businesses the owner runs). Until the tool is live the card has the usual two buttons, "Open the project" and "View code on GitHub". When it is live, this project sends the portfolio project a one-line handoff with the tool's address, and the card gains "Try the tool" (opening in a new tab) (item 64).
3. **The no-name rule needs no special handling.** Project pages on the portfolio already carry no personal name; only the portfolio's front page does. The footer of this project's pages reads "an IntelliDec LLC project".

### Portfolio card (2026-12-18)

To pass to the portfolio project once the page is published (item 59). The working title stands until the owner chooses a name (item 62).

| Field | Text |
|---|---|
| Project name | Customer Segmentation for Distributors |
| Section | Data Science Projects |
| Status | In progress |
| Location text | schirko.com/scott/customer-segmentation |
| Project URL | `customer-segmentation/` |
| Code URL | https://github.com/schirko/K-means-and-Hierarchical-Clustering |
| Description | Which of a wholesaler's customers buy alike, which are slipping away, and where each group is, worked out from 2.49 million Iowa liquor invoice lines across 2,243 stores. Each result is tested before it's trusted: 91% to 95% of the stores flagged as gone quiet placed no order in the next three months, and one buying group has three times as many same-group neighbours within 5 miles as chance would give. Along the way it found that the state's published 2025 file lists every invoice line twice from mid-October. |
| Tools | Python, scikit-learn, Clustering, GIS |
| Screenshot | `customer-segmentation.png`, written by the build to `scott\images\screenshots\` |
| Buttons | "Open the project" and "View code on GitHub"; "Try the tool" is added when segments.schirko.com is live (item 64) |
| Notes for the portfolio project | No scripts or fonts from outside services. The notebooks are 0.4 to 0.8 MB each; the folder is about 4.5 MB in all |

## Design proposal for the first version (proposed 2026-12-14; decisions above)

Nothing in this section is decided. It is the project manager's recommendation, with the alternatives and their costs, for the owner to accept, change or reject. Tool code starts only after that.

### Decision 1. Where the user's sales file goes

A sales file holds a distributor's customer list and what each customer spends. For a small business that is among the most sensitive things it owns. This decision shapes everything else.

| Option | How it works | For | Against |
|---|---|---|---|
| **A. Hosted, process and discard (recommended)** | The file is uploaded to the tool on the VPS, held in memory while the user's session is open, and never written to a disk or database | Simplest to build and to explain; nothing to back up, leak or delete later; fits the VPS and Coolify already in use | The file does travel to the server. "We do not keep it" is a promise the user has to take on trust |
| B. Runs entirely in the user's browser | The analysis code is sent to the browser; the file never leaves the PC | The strongest privacy claim there is, and one a user can check | Much harder to build and test; slower on large files; not yet proven to work for this project's methods |
| C. A program the user installs | Runs on the user's PC | Nothing leaves the PC | Installing software is a barrier for a small business; updates and support become our problem |

**Recommendation: A for the first version,** with B recorded as a later enhancement if distributors say the upload is what stops them. With A the tool needs no database and no stored files at all.

### Decision 2. How much to build before talking to distributors

The market research found the gap for this tool is real but small, and task 28 (talk to three to five distributors) is still open. Accounts, passwords and payment are the costliest and riskiest parts of any web tool, and they are worth nothing if distributors do not want the product.

**Recommendation: the first version has no accounts and no payment.** It is free, it has a built-in demonstration using the Iowa data so a visitor can see every page without uploading anything, and it lets a visitor try a file of their own. That is a complete portfolio piece and the thing to show distributors. Accounts and pricing are decided after their reactions.

### Decision 3. What it is built with

| Option | For | Against |
|---|---|---|
| **Streamlit (recommended)** | Python only, so the tested `segmentation` code is used as it is; pages, uploads, tables and charts come ready-made; already used for another of the owner's apps; deploys to Coolify as a container | Looks like a Streamlit app; less control over layout; not the natural base if accounts and payment are added later |
| FastAPI with hand-built pages | Full control of look and behaviour; the natural base for accounts and payment | Several times the work for the first version; every page, upload and chart is built by hand |

**Recommendation: Streamlit for the first version.** The analysis lives in `segmentation\`, separate from the pages, so moving to another front end later means rewriting pages, not methods.

### Decision 4. Name and address

The tool needs a name and a web address. The site must read as a small business and name IntelliDec LLC in the footer. **This is the owner's choice.** A subdomain of a domain already owned costs nothing and can be changed later.

### The pages (proposed)

| # | Page | What the user sees |
|---|---|---|
| 1 | Start | What the tool does, the demonstration button, the upload box, and a plain statement of what happens to the file |
| 2 | Match the columns | The tool guesses which column is the customer, date, amount, product, account type and zip code; the user confirms. Questions switch on as their columns are present |
| 3 | File check | Rows, date range, customers, totals by month, and warnings: repeated rows, missing values, months that look wrong. This page exists because the Iowa file held every line twice for ten weeks and still added up |
| 4 | Summary | A row per territory: customers, spend, mix of groups, spend at risk |
| 5 | Slipping away | Overdue and gone-quiet customers, largest first, with each one's usual rhythm |
| 6 | Buy alike | The groups, named by what they buy, described in money, with how firmly each customer sits |
| 7 | Label check | Customers that do not fit their account type, firm cases separated from border ones, shown with their place |
| 8 | Map | Customers by group, and whether each group is gathered in places |
| 9 | Download | Built 2026-12-30 (`POST /slipping.csv`, `POST /alike.csv`, `POST /labels.csv`, `POST /places.csv`): each answer's full list as a CSV, built in memory, with formula-looking cells made plain text |

Every page keeps the pattern of the notebooks: how to read it, what it means, how far it can be trusted.

### Limits proposed for the first version

- **File size:** up to 50 MB or one million rows, CSV or Excel. To be confirmed by timing real runs; the Iowa year is 2.49 million lines, so the demonstration uses the small tables already built from it.
- **United States only** for the map, because the zip code file is.
- **One year or more of history** is needed for the slipping-away page to be useful.
- **No base map tiles from an outside service.** State and county outlines come from Census Bureau boundary files, which are public domain and are drawn by the tool itself, so the areas a user looks at are not revealed to anyone (item 50).

### Safety measures proposed

- The file is held in memory only; nothing is written to disk or a database; it is gone when the session ends.
- File contents and customer names are never written to logs.
- HTTPS only. No secrets in the repository; any that become necessary live only in Coolify's environment variables.
- A size limit and a row limit on uploads, and limits on how often one visitor can upload.
- Files are read as data only: no macros run, and nothing from the file is treated as code.
- Downloads are made safe against spreadsheet formula injection (a cell starting with `=`, `+`, `-` or `@` is written as text).
- The start page says in plain words what happens to the file. That statement must stay true, and Security.md records how each line of it is enforced.

### Built so far (2026-12-19)

| # | Page | State |
|---|---|---|
| 1 | Start | Built: what the tool does, the **Try the sample** button (built 2026-12-23, ahead of the answer pages so a visitor can already see the matching and check), the upload box, and what happens to the file |
| 2 | Match the columns | Built 2026-12-21: guesses from names and contents, the visitor confirms; first five rows shown; required and optional columns marked |
| 3 | File check | Built 2026-12-21: counts, dates, total, findings (repeats, unreadable values, credits, future dates, odd, missing and partial months, short history, few customers) and a month chart |
| 5 | Slipping away | Built 2026-12-24 (`POST /slipping`, from the check page): judged as of the last date in the file; counts and 12-month spend per status; overdue, buying less and gone quiet lists, 25 largest each; warnings for holidays, seasons, short history, few customers and returns-only customers; "How sure is this?" from the Iowa tests. Two changes from notebook 03, both tested: a returns-only day is not an order, and the small-account floor is a tenth of the median customer's quarter instead of a fixed 2,000 dollars |
| 6 | Buy alike | Built 2026-12-24 (`POST /alike`, from the check page, needs a product column): groups by the make-up of spend; customers with 6 order days and 7.5% of the median spend; the visitor's product values, 11 largest kept; 2 to 6 groups chosen by silhouette among stable groupings, never one with a group under 2% of the customers (added 2026-12-27); names from leans; group lists with how firmly each customer sits; the evidence table; Ward agreement. On Iowa the rules give notebook 04's three groups (99.6% the same) |
| 8 | Map | Built 2026-12-30 (`POST /places`, from the check page, needs a product and a zip code column): customers at zip code centres from the Census file shipped with the tool; one small map per group, drawn on the server; the gathering test at 10 miles with 999 shuffles, within labels too when present; a table by zip area with the mix of groups and customers at risk. Page 4's territory summary is this table for now |
| 7 | Label check | Built 2026-12-30 (`POST /labels`, from the check page, needs a product and a label column): the visitor's label against the buy-alike group; each customer's latest label; a label checked at 10 customers and 80% in one group; firm misfits separated from border ones, 25 largest each; the label table with why a label isn't checked; the Iowa figures from notebook 05. Each customer's zip code beside them when the file has one (task 106, done 2026-12-30) |
| — | Delete my file now | Built 2026-12-21: on every page after the upload |

Technical shape: `app\main.py` holds the pages and the privacy headers; `app\uploads.py` reads an upload into memory; the analysis will come from the tested `segmentation` package unchanged.

### What this proposal does not cover yet

Pricing, accounts, a privacy policy and terms of use (needed before any stranger uploads real data), and whether to offer option B. Each follows from the decisions above and from what distributors say.

---
IntelliDec LLC
