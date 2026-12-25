# Enhancements and Bugs — K-means and Hierarchical Clustering

The one task list for this project. Numbers are never reused or changed.

**Priority:** High = next in line or blocks other work; Medium = needed before launch; Low = useful, any time.
 Items that wait on the owner start "Owner:"; suggestions for IntelliDec Desk start "Desk:". Closed items carry their date in the Closed column; "—" means the date was not recorded.

## Open

| # | Type | Description | Priority |
|---|---|---|---|
| 6 | Enhancement | Build customer features: recency, frequency, spend, location (Milestone 6). Done so far: per-store tables; ordering rhythm, lateness and spend change (segmentation\attrition.py). Still to do: what each store buys by type of spirit, and location | Medium |
| 7 | Enhancement | Method comparison and stability testing (Milestone 7). Done in notebook 4: k-means against Ward, resampling stability, half-year stability, sensitivity to unusual stores. Closes with item 43 | Medium |
| 8 | Enhancement | Segment profiles and maps written up (Milestone 8). Profiles are in notebook 4; the map is still to do (item 31) | Medium |
| 9 | Enhancement | Phase 3 tool design: features, security, hosting (Milestone 9) | Low |
| 10 | Enhancement | Build and test the segmentation tool (Milestone 10) | Low |
| 11 | Enhancement | Complete the pre-launch checklist (Milestone 11) | Low |
| 12 | Enhancement | Go live (Milestone 12) | Low |
| 15 | Task | Owner: decide what to do about the old Using-R repo: its files carry the owner's name, and the project rule is to keep the name off public sites | Medium |
| 19 | Task | Owner: check each other public repository (including the Using-R repo) for older commits that carry the personal email address, and re-stamp where needed | Medium |
| 20 | Task | The download path in segmentation\data.py has never been exercised, because the data file ships with the project. Test it once (rename the file, run the loader) or remove the download code | Low |
| 24 | Task | Owner: run notebook 1 in PyCharm and save it, so its stored results come from the project PC. Notebooks 2 to 6 already hold the owner's runs (checked 2026-12-18 by comparing files: notebook 6's run was saved on the PC after its commit and goes in the next commit). Notebook 1 carries a note saying where its results were produced until then. PyCharm keeps the Python version stamp the file was created with, so the stamp cannot show where a notebook ran | Low |
| 28 | Task | Owner: talk to three to five small wholesale distributors about how they sort customers today and whether they can export sales data, before the tool is built out beyond the free first version | Medium |
| 29 | Task | Find out which other states publish store-level wholesale sales data, as a second test of the tool away from Iowa | Low |
| 34 | Task | Bottle cost and retail price are empty in 40% of the year's rows (1,213,529 of 3,044,689). Decide whether margin can be used for the stores and months where it is filled, or left out | Low |
| 35 | Task | The Iowa tables do not yet carry vendor or item, only type of spirit. Add them if question 1 (buy alike) needs finer detail | Low |
| 37 | Task | Owner: tell the Iowa Data Hub about the repeated lines in the 2025 file (contact address is on the data.gov catalogue page). Check first whether a fresh download still has them | Low |
| 38 | Task | Check the other yearly Iowa files for repeated lines before using any of them | Low |
| 39 | Enhancement | Add a second year of Iowa data so the buying-less sign can compare each quarter with the same quarter a year earlier. Without it, seasonal areas are flagged after every summer | Medium |
| 40 | Task | Re-draw the overdue list as of mid-January 2026 once that data exists. The 31 December list sits right after two holiday weeks and five of its ten largest stores share one last order date | Low |
| 41 | Task | Check whether a store that changes hands gets a new store number. If so, link old and new, or it shows as one customer lost and one gained | Medium |
| 45 | Enhancement | The kind-of-business label cannot place 273 of 2,243 stores and will be wrong for some. Look for an official store-type field, for example in the state's licence data | Low |
| 46 | Enhancement | The gap statistic gave no answer on the Iowa data (it rises through 8 groups). Find out whether a different reference distribution changes that, or drop it from the tool | Low |
| 48 | Task | The margin line of 0.10 and the 80% rule for an expected group are choices. In the tool they should be settings, with these as defaults | Low |
| 50 | Enhancement | The maps have no state outline or background; the stores trace the state. The tool needs a proper base map (choose one whose licence allows business use and that sends no customer data to an outside service) | Medium |
| 51 | Enhancement | Positions are zip code centres, right to about 5 miles. Fine for towns and territories; delivery routing would need address-level positions | Low |
| 52 | Task | Counties stand in for sales territories. In the tool the user must be able to define their own (for example by a column in their file) | Medium |
| 53 | Task | The gathering test uses a 10-mile distance and 999 shuffles. In the tool these should be settings with those defaults | Low |
| 54 | Task | The Census gazetteer file is re-issued each year. Check for a newer one before the tool launches, and record the file's date in the tool | Low |
| 55 | Task | Agree the tool's design before any tool code is written (Milestone 9). Decided: file held in memory only, free first version as a portfolio piece, FastAPI, project page at schirko.com/scott/customer-segmentation, live tool at segments.schirko.com, footer "an IntelliDec LLC project". Still open: the name (item 62) | High |
| 56 | Task | Before any stranger uploads real data: a privacy policy and terms of use, in plain language, matching what the tool actually does (security checklist S40) | High |
| 57 | Enhancement | Consider a version that runs entirely in the user's browser, so the sales file never leaves their PC. Only if distributors say the upload is what stops them | Low |
| 59 | Task | Owner: pass the card details to the portfolio project once the page is published (item 70). The text is in Tool-Design.md, *Portfolio card* | Medium |
| 63 | Enhancement | The live tool's privacy settings for segments.schirko.com, as the portfolio requires. Built and tested in the app's code 2026-12-19: noindex header on every response, robots meta tag, robots.txt that allows crawling, uploads held in memory and never written to disk or logs, size and row limits, the plain-English note, plus a strict Content-Security-Policy. Still to do: a per-visitor upload rate limit (item 71), and checking each one on the live address after deploy, including HTTPS | High |
| 64 | Task | When segments.schirko.com is live, send the portfolio project a one-line handoff with the tool's URL so the card gets its "Try the tool" button | Medium |
| 65 | Task | Owner: when the tool is deployed, in Coolify set the segments.schirko.com domain's "Search engine indexing" to Indexable, so Coolify does not replace the tool's own stronger noindex header. Record it in Disaster-Recovery.md | Medium |
| 66 | Task | Owner: confirm or change the goals and measures in Project-Brief.md (written after the fact on 2026-12-18 from what the project knows) | Medium |
| 67 | Task | Desk: standard 3.9, define "launch" for a free app shown as a portfolio piece, because the standard defines an app's launch as its first paying customer and this project's first version has no payment, so the Pre-Launch Checklist has no launch to aim at. Suggest: the first public release counts as launch for free apps | Low |
| 69 | Task | Desk: standard 3.14, suggest that each notebook's first cell print the machine and date it ran, because PyCharm keeps the Python version stamp the file was first created with, so the stored stamp cannot show where a notebook's results came from | Low |
| 71 | Enhancement | A limit on how often one visitor can upload or press "Try the sample", so the public tool cannot be overloaded. Kept in memory, per address, with a friendly message when reached (security checklist S26) | Medium |
| 73 | Enhancement | Read Excel workbooks (.xlsx) as well as CSV, as data only: no macros, no formulas evaluated | Medium |
| 74 | Task | Deploy the tool: a Dockerfile, a Coolify app for segments.schirko.com, its DNS record and HTTPS, recorded in Disaster-Recovery.md (with item 65) | Medium |
| 75 | Task | Finish adopting documents standard 11: add Mermaid diagrams to the documents where a picture explains faster (the tool's page flow, how a file moves through it, the milestone path), with any data charts made by code into docs\images\. The Case Study (3.17) is now optional and is not planned for this project | Medium |
| 78 | Task | Security checks on segments.schirko.com right after deploy, before launch: HTTPS redirect, SSL Labs, certificate auto-renewal, securityheaders.com, every built-in control re-checked live, an OWASP ZAP baseline scan and an OWASP Top 10 review of the code; record results and dates in Security.md (checklist S1, S2, S3, S11, S13, S17, S22, S23, S36) | Medium |
| 79 | Task | An outside uptime and certificate-expiry monitor for segments.schirko.com that alerts the owner (checklist S48, S3) | Medium |
| 80 | Task | Deploy set-up done safely: a Dockerfile that runs the app as a non-root user with no secrets in the image, one uvicorn process, rebuilt from git by Coolify on each deploy, nothing edited on the server by hand; the image must include `data\sample\iowa-sample-sales.csv` or the "Try the sample" button is hidden; the container's health check calls `http://127.0.0.1:<port>/health`, not localhost (instructions 15) (checklist S28, S32; part of item 74) | Medium |
| 81 | Task | Server logs for the tool kept at least 30 days, still holding only request lines, with an alert on a spike of errors (checklist S33) | Low |
| 82 | Task | Owner: in the GitHub repository's Settings, Security, turn on (or confirm) secret scanning and Dependabot alerts, and record the date in Security.md (checklist S46) | Medium |
| 83 | Task | Owner: check that the Jupyter server PyCharm starts listens only on this PC (`netstat -ano \| findstr LISTENING` while a notebook is open shows 127.0.0.1 for its port), and record it (checklist S53) | Low |
| 84 | Task | At deploy, decide whether segments.schirko.com sits behind a CDN or web application firewall (for example Cloudflare, as other IntelliDec sites do); if so, the server accepts web traffic only from it (checklist S25) | Low |
| 86 | Task | Desk: standard 3.17, the Case Study changed from required to optional without the standard's version number changing, so projects that already recorded "Docs standard: 11" cannot tell from the number that it changed. Suggest a version bump (and a What changed row) for any change to what a project must keep | Low |
| 87 | Task | Desk: security checklist v3, add guidance on marking an item Shared when the control belongs to another project's domain (here schirko.com, run by the portfolio project), because the checklist only describes Shared for the VPS and GitHub account | Low |
| 88 | Task | Desk: security checklist v3, add a status or note for controls that are built and tested but not yet deployed, because "Done" overstates them and "Partly" understates them until the app is live | Low |
| 89 | Task | Desk: security checklist v3, S53 (open ports), say how a local-only development port (Jupyter on the owner's PC) should be recorded, because the item reads as server-only | Low |
| 90 | Task | Desk: security checklist v3, S4 (MFA on accounts), record it once for the owner's shared accounts instead of in every project, because each project otherwise carries the same open owner task (here item 77) | Low |
| 92 | Enhancement | Download each slipping-away list (and later every list) as a CSV, so a sales manager can work through it (Tool-Design.md page 9). Same small form, `no-store`, built in memory, never saved | Medium |
| 93 | Enhancement | Let the visitor adjust the slipping-away cut-offs (overdue and quiet gaps, buying-less drop) with the tested values as defaults, as Tool-Design.md asks; the "How sure is this?" figures must then say they apply to the defaults only | Low |
| 94 | Enhancement | Keep the parsed customer-day table with the held file, so each answer page does not re-read the whole file. A million-line file takes about 4 seconds to read on each page (timed 2026-12-24, almost all of it reading dates); deleted with the file | Low |
| 95 | Task | Answer page 2: who buys alike (question 1), from notebook 04. Built 2026-12-24 and tested (Development Guide Step 36); closes once the sample has a product group column (item 98) and the page is checked on it | High |
| 96 | Task | Answer page 3: who doesn't fit their label (question 3), from notebook 05; needs an account-type column | Medium |
| 97 | Task | Answer page 4: where each group is (question 4), from notebook 06; needs a zip code column | Medium |
| 98 | Task | Owner: rebuild the sample with a product group column: run `python scripts\make_sample_sales.py` on the PC (it reads the raw Iowa download in `data\raw`, a few minutes), then tell the project manager, who updates the sample's tests and figures (item 95 closes after) | High |
| 99 | Enhancement | Let the visitor gather their product values into groups on the page (notebook 04 did this by hand for Iowa's 48 names); today the 11 largest values are kept and the rest put together | Low |
| 100 | Enhancement | "How sure is this?" on the buy-alike page: add the half-year check (does each customer stay in its group from one half of the file to the other), which notebook 04 used; needs a year of history | Low |
| 62 | Task | Owner: choose the project's name (card title and tool name). Working title until then: Customer Segmentation for Distributors | Medium |

## Closed

| # | Type | Description | Priority | Closed |
|---|---|---|---|---|
| 1 | Enhancement | Project setup: new GitHub repo connected, .gitignore, docs folder (Milestone 1). | High | 2026-12-11 |
| 16 | Task | Record whether the new GitHub repo is public or private in Disaster-Recovery.md. Public. | Low | 2026-12-11 |
| 2 | Enhancement | Python environment: requirements.txt, tests folder, first passing test (Milestone 2). | High | 2026-12-12 |
| 17 | Task | Install the pinned packages and run the tests on the project PC (Python 3.14). Done: 14 tests collected, none failed. | High | 2026-12-12 |
| 14 | Bug | Commits on the public repo carried a personal email address. Fixed: git now uses the GitHub noreply address, all commits were re-stamped and force-pushed, and a fresh clone was checked. | High | 2026-12-12 |
| 18 | Task | Get the UCI wholesale data file into data\raw and commit it, so the project works offline. Done: file added and checked against UCI's published figures. | Medium | 2026-12-12 |
| 21 | Task | Check whether the 18 customers who stand out after the log step bend the clusters. They do not: they split 8 and 10 across the two groups, and leaving them out moves 2 of the other 422 customers. | Medium | 2026-12-12 |
| 3 | Enhancement | Phase 1 notebook 1: explore and prepare the wholesale data, with a background section on the two methods (Milestone 3). | High | 2026-12-12 |
| 4 | Enhancement | Phase 1 notebook 2: choose the number of groups, run k-means and hierarchical clustering, compare them, describe the groups (Milestone 4). | High | 2026-12-12 |
| 13 | Task | Confirm the Olist dataset licence. A course site and an OpenML listing both give it as CC BY-NC-SA 4.0 (non-commercial); the Kaggle page itself could not be read. Treated as non-commercial and ruled out for Phase 2. | Medium | 2026-12-12 |
| 5 | Enhancement | Choose the Phase 2 transaction dataset and verify its licence (Milestone 5). Iowa Liquor Sales chosen, licence CC BY 4.0. | Medium | 2026-12-12 |
| 26 | Task | Decide the tool's audience. Decided: small wholesale distributors. | High | 2026-12-12 |
| 27 | Task | Decide the questions the tool answers. Four approved, with question 2 (slipping away) built first; see Tool-Design.md. | High | 2026-12-12 |
| 25 | Task | Confirm the Iowa 2025 file: 3,044,689 rows, 2,243 stores, 23 columns; address, city, zip and county present, no coordinates. | High | 2026-12-12 |
| 30 | Bug | scripts\inspect_iowa.py read only the largest CSV in the zip. Fixed to read all five and re-run on the project PC. | High | 2026-12-12 |
| 33 | Task | Decide how to treat returns. Decided: returns are netted off the store's total for the day, and the amount returned is kept in its own column. | Medium | 2026-12-12 |
| 36 | Bug | The Iowa 2025 download holds every invoice line twice from 2025-10-16. Fixed: the builder removes exact repeats; the rebuild removed 554,076, leaving 2,490,613 lines and 424,814,286.01 dollars, with both checks passing. | High | 2026-12-13 |
| 22 | Enhancement | Re-test the Phase 1 three-group view on larger data. Not testable as written: Phase 2 uses a different market. Phase 2 found three stable groups there on its own evidence. | Medium | 2026-12-13 |
| 32 | Enhancement | Derive a store-type label from store names for use as a held-out check. Built as segmentation\labels.py with tests; places 88% of stores. | Medium | 2026-12-13 |
| 23 | Enhancement | Record each customer's distance from the border between groups. Built as border_margin in segmentation\mix.py and tested against two independent signs of a shaky placement. | Low | 2026-12-14 |
| 44 | Enhancement | Question 3, the label check. Built as segmentation\labelcheck.py and notebook 5: 132 firm misfits among 1,447 judged stores. | Medium | 2026-12-14 |
| 42 | Enhancement | Run notebook 3 in PyCharm on the project PC. Done by the owner; the saved copy has no errors and every printed result matches the build run. | Medium | 2026-12-14 |
| 43 | Bug | Notebook 4 was pushed part-way through a run. Run in full on the project PC by the owner: all 11 code cells, no errors, both charts, every result identical to the build run. | High | 2026-12-14 |
| 47 | Enhancement | Run notebook 5 in PyCharm on the project PC. Done by the owner: all 7 code cells, no errors, every result identical to the build run. | Medium | 2026-12-14 |
| 31 | Enhancement | Put stores on a map using zip code centre points. Built as segmentation\geo.py and notebook 6 with the Census 2025 ZCTA gazetteer file: 2,242 of 2,243 stores placed. | High | 2026-12-14 |
| 49 | Enhancement | Run notebook 6 in PyCharm on the project PC. Done by the owner: all 8 code cells, no errors, three charts, every result identical to the build run. | Medium | 2026-12-14 |
| 60 | Task | Owner: decide where the live FastAPI tool runs. Decided with the portfolio project: its own Coolify app on the public subdomain segments.schirko.com, linked from the project page, repeating the portfolio's privacy rules itself (item 63). Not a path under /scott/, which would fall outside the Schirko app's site lock, noindex and hidden-path rules | High | 2026-12-18 |
| 61 | Task | Owner: confirm how the no-name rule applies on the portfolio. Project pages on the portfolio already carry no personal name; the footer reads "an IntelliDec LLC project" (owner) | Medium | 2026-12-18 |
| 58 | Enhancement | Build the project page for the portfolio. Built: `scripts\build_site.py` generates the front page, the six notebooks and six documents as HTML, and six charts, following ADD-A-PROJECT.md; 11 tests check the portfolio's rules | High | 2026-12-18 |
| 70 | Task | Owner: publish the project page. Done: built on the project PC, pushed in the Schirko repository (commit 4d7b847) and live at https://schirko.com/scott/customer-segmentation/ | High | 2026-12-18 |
| 72 | Enhancement | Tool step 2: match the columns, then the file check. Built: the tool guesses the customer, date, amount, product, account type and zip code columns from names and contents and the visitor confirms; the file check reports repeated lines, unreadable values, credits, future dates, odd and missing months, partial months, short history and few customers, with a month chart; files held in memory for 30 idle minutes with "Delete my file now" | High | 2026-12-21 |
| 68 | Task | Desk: standard rule 13, say whether web addresses and account names that contain the owner's name may stay in documents. Answered by standard 10 (names inside paths, web addresses and account IDs stay) | Low | 2026-12-21 |
| 85 | Enhancement | Milestone line and milestones page, asked for by the portfolio project (2026-12-20). Built: the line under the title ("Milestone 9 of 13 · Tool design agreed (in progress)"), read from Site-Milestones.md at every build; `/scott/customer-segmentation/milestones/` listing each milestone with its status and done date; Milestones in the back bar; card screenshot retaken; 4 tests (Development Guide Step 31) | Medium | 2026-12-22 |
| 76 | Enhancement | Tool step 3: the demonstration on the Iowa sample, so a visitor can see every page without uploading anything (Tool-Design.md, page 1). Built: "Try the sample" on the start page (`POST /demo`), the sample read once at start-up and shared, sample wording and the CC BY credit on its pages, "Close the sample"; 11 tests (Development Guide Step 33) | High | 2026-12-23 |
| 91 | Enhancement | Tool step 4: the first answer page, who is slipping away (question 2). Built: `POST /slipping` from the check page, judged as of the last date in the file, the tested rules from notebook 03, warnings, three lists and "How sure is this?"; 12 tests, figures checked separately (Development Guide Step 35) | High | 2026-12-24 |
| 77 | Task | Owner: confirm MFA (authenticator app or security key, not SMS) on every account that controls the project: GitHub now; the schirko.com registrar and DNS, OVHcloud and Coolify before deploy. Keep recovery codes offline and record "MFA: on" with the date in Security.md (security checklist S4) | High | 2026-12-24 |
