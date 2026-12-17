# Enhancements and Bugs — K-means and Hierarchical Clustering

The one task list for this project. Numbers are never reused or changed.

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
| 15 | Task | Decide what to do about the old Using-R repo: its files carry the author's name, and the project rule is to keep the name off public sites | Medium |
| 19 | Task | Older commits in other public repositories (including the Using-R repo) may still carry the personal email address. Check each public repo and re-stamp where needed | Medium |
| 20 | Task | The download path in segmentation\data.py has never been exercised, because the data file ships with the project. Test it once (rename the file, run the loader) or remove the download code | Low |
| 24 | Task | The notebooks stored in the repo hold results from the build environment (Python 3.13). After a run on the project PC, commit the notebooks so the stored results come from Python 3.14 | Low |
| 28 | Task | Talk to three to five small wholesale distributors about how they sort customers today and whether they can export sales data, before Phase 3 | Medium |
| 29 | Task | Find out which other states publish store-level wholesale sales data, as a second test of the tool away from Iowa | Low |
| 34 | Task | Bottle cost and retail price are empty in 40% of the year's rows (1,213,529 of 3,044,689). Decide whether margin can be used for the stores and months where it is filled, or left out | Low |
| 35 | Task | The Iowa tables do not yet carry vendor or item, only type of spirit. Add them if question 1 (buy alike) needs finer detail | Low |
| 37 | Task | Tell the Iowa Data Hub about the repeated lines in the 2025 file (contact address is on the data.gov catalogue page). Check first whether a fresh download still has them | Low |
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
| 55 | Task | Agree the tool's design before any tool code is written (Milestone 9). A proposal is in Tool-Design.md, proposed 2026-12-14. Owner to decide: where the sales file goes, how much to build before talking to distributors, what it is built with, and the name and address | High |
| 56 | Task | Before any stranger uploads real data: a privacy policy and terms of use, in plain language, matching what the tool actually does | High |
| 57 | Enhancement | Consider a version that runs entirely in the user's browser, so the sales file never leaves their PC. Only if distributors say the upload is what stops them | Low |

## Closed

| # | Type | Description | Priority |
|---|---|---|---|
| 1 | Enhancement | Project setup: new GitHub repo connected, .gitignore, docs folder (Milestone 1). Closed 2026-12-11 | High |
| 16 | Task | Record whether the new GitHub repo is public or private in Disaster-Recovery.md. Public. Closed 2026-12-11 | Low |
| 2 | Enhancement | Python environment: requirements.txt, tests folder, first passing test (Milestone 2). Closed 2026-12-12 | High |
| 17 | Task | Install the pinned packages and run the tests on the project PC (Python 3.14). Done: 14 tests collected, none failed. Closed 2026-12-12 | High |
| 14 | Bug | Commits on the public repo carried a personal email address. Fixed: git now uses the GitHub noreply address, all commits were re-stamped and force-pushed, and a fresh clone was checked. Closed 2026-12-12 | High |
| 18 | Task | Get the UCI wholesale data file into data\raw and commit it, so the project works offline. Done: file added and checked against UCI's published figures. Closed 2026-12-12 | Medium |
| 21 | Task | Check whether the 18 customers who stand out after the log step bend the clusters. They do not: they split 8 and 10 across the two groups, and leaving them out moves 2 of the other 422 customers. Closed 2026-12-12 | Medium |
| 3 | Enhancement | Phase 1 notebook 1: explore and prepare the wholesale data, with a background section on the two methods (Milestone 3). Closed 2026-12-12 | High |
| 4 | Enhancement | Phase 1 notebook 2: choose the number of groups, run k-means and hierarchical clustering, compare them, describe the groups (Milestone 4). Closed 2026-12-12 | High |
| 13 | Task | Confirm the Olist dataset licence. A course site and an OpenML listing both give it as CC BY-NC-SA 4.0 (non-commercial); the Kaggle page itself could not be read. Treated as non-commercial and ruled out for Phase 2. Closed 2026-12-12 | Medium |
| 5 | Enhancement | Choose the Phase 2 transaction dataset and verify its licence (Milestone 5). Iowa Liquor Sales chosen, licence CC BY 4.0. Closed 2026-12-12 | Medium |
| 26 | Task | Decide the tool's audience. Decided: small wholesale distributors. Closed 2026-12-12 | High |
| 27 | Task | Decide the questions the tool answers. Four approved, with question 2 (slipping away) built first; see Tool-Design.md. Closed 2026-12-12 | High |
| 25 | Task | Confirm the Iowa 2025 file: 3,044,689 rows, 2,243 stores, 23 columns; address, city, zip and county present, no coordinates. Closed 2026-12-12 | High |
| 30 | Bug | scripts\inspect_iowa.py read only the largest CSV in the zip. Fixed to read all five and re-run on the project PC. Closed 2026-12-12 | High |
| 33 | Task | Decide how to treat returns. Decided: returns are netted off the store's total for the day, and the amount returned is kept in its own column. Closed 2026-12-12 | Medium |
| 36 | Bug | The Iowa 2025 download holds every invoice line twice from 2025-10-16. Fixed: the builder removes exact repeats; the rebuild removed 554,076, leaving 2,490,613 lines and 424,814,286.01 dollars, with both checks passing. Closed 2026-12-13 | High |
| 22 | Enhancement | Re-test the Phase 1 three-group view on larger data. Not testable as written: Phase 2 uses a different market. Phase 2 found three stable groups there on its own evidence. Closed 2026-12-13 | Medium |
| 32 | Enhancement | Derive a store-type label from store names for use as a held-out check. Built as segmentation\labels.py with tests; places 88% of stores. Closed 2026-12-13 | Medium |
| 23 | Enhancement | Record each customer's distance from the border between groups. Built as border_margin in segmentation\mix.py and tested against two independent signs of a shaky placement. Closed 2026-12-14 | Low |
| 44 | Enhancement | Question 3, the label check. Built as segmentation\labelcheck.py and notebook 5: 132 firm misfits among 1,447 judged stores. Closed 2026-12-14 | Medium |
| 42 | Enhancement | Run notebook 3 in PyCharm on the project PC. Done by the owner; the saved copy has no errors and every printed result matches the build run. Closed 2026-12-14 | Medium |
| 43 | Bug | Notebook 4 was pushed part-way through a run. Run in full on the project PC by the owner: all 11 code cells, no errors, both charts, every result identical to the build run. Closed 2026-12-14 | High |
| 47 | Enhancement | Run notebook 5 in PyCharm on the project PC. Done by the owner: all 7 code cells, no errors, every result identical to the build run. Closed 2026-12-14 | Medium |
| 31 | Enhancement | Put stores on a map using zip code centre points. Built as segmentation\geo.py and notebook 6 with the Census 2025 ZCTA gazetteer file: 2,242 of 2,243 stores placed. Closed 2026-12-14 | High |
| 49 | Enhancement | Run notebook 6 in PyCharm on the project PC. Done by the owner: all 8 code cells, no errors, three charts, every result identical to the build run. Closed 2026-12-14 | Medium |
