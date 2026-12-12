# Enhancements and Bugs — K-means and Hierarchical Clustering

The one task list for this project. Numbers are never reused or changed.

## Open

| # | Type | Description | Priority |
|---|---|---|---|
| 6 | Enhancement | Build customer features: recency, frequency, spend, location (Milestone 6) | Medium |
| 7 | Enhancement | Method comparison and stability testing (Milestone 7) | Medium |
| 8 | Enhancement | Segment profiles and maps written up (Milestone 8) | Medium |
| 9 | Enhancement | Phase 3 tool design: features, security, hosting (Milestone 9) | Low |
| 10 | Enhancement | Build and test the segmentation tool (Milestone 10) | Low |
| 11 | Enhancement | Complete the pre-launch checklist (Milestone 11) | Low |
| 12 | Enhancement | Go live (Milestone 12) | Low |
| 15 | Task | Decide what to do about the old Using-R repo: its files carry the author's name, and the project rule is to keep the name off public sites | Medium |
| 19 | Task | Older commits in other public repositories (including the Using-R repo) may still carry the personal email address. Check each public repo and re-stamp where needed | Medium |
| 20 | Task | The download path in segmentation\data.py has never been exercised, because the data file ships with the project. Test it once (rename the file, run the loader) or remove the download code | Low |
| 22 | Enhancement | Re-test the three-group view (big all-round buyers versus shelf goods only) on the larger Phase 2 data; on 440 customers it is plausible but not stable enough to act on | Medium |
| 23 | Enhancement | Record each customer's distance from the border between groups, so border customers can be flagged instead of forced into a group | Low |
| 24 | Task | The notebooks stored in the repo hold results from the build environment (Python 3.13). After a run on the project PC, commit the notebooks so the stored results come from Python 3.14 | Low |
| 25 | Task | Iowa Liquor Sales 2025 is downloaded (a 653 MB zip in data\raw). Run scripts\inspect_iowa.py, then confirm from data\iowa-summary.txt the column list (store location in particular), the number of rows and the number of stores | High |
| 28 | Task | Talk to three to five small wholesale distributors about how they sort customers today and whether they can export sales data, before Phase 3 | Medium |
| 29 | Task | Find out which other states publish store-level wholesale sales data, as a second test of the tool away from Iowa | Low |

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
