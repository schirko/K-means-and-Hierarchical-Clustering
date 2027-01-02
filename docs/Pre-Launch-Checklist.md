# Pre-Launch Checklist — K-means and Hierarchical Clustering

Checks to finish before the live tool goes public at segments.schirko.com (Milestone 11), and again before each big release. Expanded to the IntelliDec documents standard's list on 2026-12-18.

**What counts as launch here.** The first public release of the tool. Since docs standard 12 the standard says so itself: for a free app or a portfolio piece, launch is the first public release (this project's suggestion, item 67, closed 2026-12-27).

| # | Check | How to check it | Date passed |
|---|---|---|---|
| 1 | Content: the tool's pages and the project page have no placeholder text, and every number shown is traced to its notebook or dataset | Read every page; compare each number with its notebook | — |
| 2 | Links and forms: no broken links; the upload form accepts a good file and rejects a bad one with a clear message | Follow every link; upload the test files | — |
| 3 | Mobile: the pages work on a phone and a tablet; tables scroll | Open on both | — |
| 4 | Speed: pages load quickly; images are compressed; the demonstration runs in a reasonable time | PageSpeed check; time the demonstration | — |
| 5 | Search: the site is deliberately not indexed. Instead of titles, sitemap and Search Console, check that every page has a title and description for people who are sent the link | Read each page's head | — |
| 6 | Accessibility: contrast, alt text on charts, keyboard use of the upload form | Checked against WCAG 2.1 AA | — |
| 7 | Legal: privacy policy and terms are live and match what the tool does (item 56); the footer reads "an IntelliDec LLC project"; the owner's name and email appear nowhere | Read the pages; search the repository and pages | — |
| 8 | Security: HTTPS works and HTTP redirects to it; no secrets in the repository; every planned control in Security.md has passed its test | Security.md | — |
| 9 | Analytics: decided (none, cookie-free, or server logs), and the privacy policy says exactly that | Security.md, Privacy and legal | — |
| 10 | DNS: the `segments` record is correct and has propagated; Coolify's indexing setting is Indexable (item 65) | Look up the record; request the address and check the noindex header | — |
| 11 | Backups: the repository restores from a fresh clone (the tool stores no data) | Disaster-Recovery.md, Restore tests | — |
| 12 | Full test suite passes | `python -m pytest` | — |
| 13 | Every dataset and image is credited and its licence allows the use made of it | `data\README.md` and `credits.csv` | — |
| 14 | All documents are current and agree with each other | Read them together | — |
| 15 | Disaster-Recovery.md covers every outside service in use | Compare with Coolify and DNS | — |
| 16 | Security.md open checks are closed or accepted | Security.md | — |
| 17 | The app ships with its two data files: the sample (`data\sample\iowa-sample-sales.csv`) and the Census zip code centres (`data\raw\2025_Gaz_zcta_national.zip`) | On the live address: **Try the sample** works, and **Where is each group?** shows maps, not "zip code data is not available" | — |

---
IntelliDec LLC
