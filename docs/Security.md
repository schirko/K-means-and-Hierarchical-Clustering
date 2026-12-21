# Security — K-means and Hierarchical Clustering

Every security measure and check for this project. Organised under the IntelliDec documents standard's headings on 2026-12-18; nothing earlier was removed.

## Rules

- No secrets (passwords, keys, tokens, the admin path) in chat, docs or git. Secrets live only in Coolify's environment variables.
- No personal email address, name or photo in public files or on the site. The site reads as a small business; the footer names IntelliDec LLC.

## Threat model

| What could go wrong | Who or what might cause it | Where it applies |
|---|---|---|
| The owner's name or personal email becomes public through the repository | Commit metadata, files carried over from the earlier assignment | Now: the public GitHub repository |
| A secret is committed | A local settings file staged by mistake | Now, and once the tool has settings |
| A distributor's sales file (customer names and what each spends) leaks | Files written to disk or logs, an attacker on the server, a mistake in the code | The live tool (planned) |
| A harmful upload: an oversized file, a spreadsheet with macros, text built to break the parser | Anyone on the internet, since the tool is public | The live tool (planned) |
| A downloaded list runs a formula when opened in a spreadsheet program | Customer names in the uploaded file that start with =, +, - or @ | The live tool's downloads (planned) |
| The tool is overloaded by repeated uploads | Bots or a careless user | The live tool (planned) |
| The tool's pages appear in search results | Search engine crawlers | The live tool and the project page |

## Controls

### In place

| Date | Measure | How it was checked |
|---|---|---|
| 2026-12-11 | `.gitignore` excludes `.env` and `.env.*` so local settings files cannot be committed | File read back after writing |
| 2026-12-11 | `.gitignore` excludes `r-original\`, which holds college files carrying the author's name | `git status` showed a clean tree with the folder present |
| 2026-12-11 | New repository started with a fresh history, so the college files are not in any commit | Only `.gitignore` was added in the first commit |
| 2026-12-12 | Git on the project PC uses the GitHub noreply address (global setting), so commits do not expose a personal email address | A fresh clone of the public repo showed the noreply address as author and committer on all 4 commits; a search of the repo files for the old address found nothing |
| 2026-12-12 | History re-stamped and force-pushed to remove a personal email address from earlier commits | Same clone check |

**Project page on the portfolio (2026-12-18).** Every generated page carries a noindex robots tag; the build writes only its own folder and its own screenshot, never the portfolio's `index.html` or `styles.css`; no page loads scripts from an outside service; no page contains the owner's surname or a personal email. Each of these is checked by `tests\test_site.py` on every test run.

**The web tool, in its code (2026-12-19).** Checked by `tests\test_app.py` on every test run; each is checked again on the live address after deploy.

| Measure | How it was checked |
|---|---|
| The uploaded file is held in memory only. The app reads the upload itself, streaming it into a parser that writes to memory, because FastAPI's usual upload handling writes any file over 1 MB to a temporary file on disk | A test blocks every way Python creates a temporary file and uploads a 1.9 MB file: it succeeds. The same block was shown to catch FastAPI's usual upload handling on a file of that size, so the test would notice if the app ever used it |
| Nothing from the file reaches the logs: neither its name nor its contents | A test records every log message at the most detailed level during two uploads and searches them for a marker planted in the file and its name. A run under uvicorn showed only the request line in the log |
| Upload size limit, 50 MB by default (`MAX_UPLOAD_MB`), refused as soon as it is passed and, when the size is declared up front, before reading | Tests with a file over a 2 MB test limit and with a declared size over it |
| Row limit, 1,000,000 by default (`MAX_ROWS`) | A test with 1,500 rows against a 1,000-row test limit |
| Files are read as data only: text is parsed as a table and never run; Excel workbooks and binary files are refused for now | Tests with a workbook signature and with binary content |
| Error messages never repeat values from the file | Each message is fixed text; tests check the wording |
| Names from the file (file name, column names) are escaped in pages, so they cannot run as code | A test uploads a file named with an HTML image tag and a column named with a script tag |
| `X-Robots-Tag: noindex, nofollow, noarchive, nosnippet, noimageindex` on every response, including errors and static files, set once by middleware | A test checks pages, robots.txt, the health check, the style sheet, a 404, a refused upload and the switched-off developer pages; another checks the header appears only once |
| The matching robots meta tag in every page | Tests read the start page, a result page and an error page |
| `robots.txt` allows crawling, so search engines can read the noindex | A test reads it |
| A strict Content-Security-Policy: no scripts, styles or fonts from other sites; no framing; forms post only to the tool | Tests check the header; pages hold no `<script>` and link only to the tool, the project page and the code |
| Other headers: `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, a Permissions-Policy, and HSTS | Tests check the first two on every response |
| The result page is marked `Cache-Control: no-store`, since it names the visitor's columns | A test |
| FastAPI's developer pages (`/docs`, `/redoc`, `/openapi.json`) are switched off | A test |

### Planned for the live tool at segments.schirko.com

Decided 2026-12-18 with the portfolio project. The rows already built into the app's code are listed above and are checked here again on the live address after deploy; the rest are still to build.

| Control | How it will be tested |
|---|---|
| The uploaded file is held in memory only: never written to disk, a database or logs | A test uploads a file and checks that no file appears in the app's folders or temp folder and that the log holds no file content |
| A hard upload size limit (50 MB proposed) and a row limit | Tests upload a file just under and just over each limit |
| Files are read as data only: no macros run, nothing from the file is treated as code | A test uploads a spreadsheet with a macro and text that looks like code |
| Downloads are safe against formula injection: cells starting with =, +, - or @ are written as text | A test downloads a list holding such a name and checks the cell |
| `X-Robots-Tag: noindex, nofollow, noarchive, nosnippet, noimageindex` on every response, including errors and redirects | A test requests a page, an error and a static file and checks the header |
| A matching robots meta tag in every page | A test reads each page |
| A `robots.txt` that allows crawling, so search engines can read the noindex | A test reads robots.txt |
| HTTPS only; plain HTTP redirects to it | Checked on the live address after deploy |
| Coolify's "Search engine indexing" set to Indexable for the domain, so Coolify does not replace the app's stronger header (item 65) | Checked in Coolify and with a request to the live address |
| A limit on how often one visitor can upload | A test sends uploads faster than the limit |
| A plain-English note on the upload page that nothing is stored | Read on the live page |

## Secrets

None yet. The project has no keys, passwords or tokens. When the tool needs one, it is listed here by name with where it lives (a Coolify environment variable), never its value.

## Privacy and legal

- **Personal data collected:** none so far. The live tool will hold an uploaded sales file in memory for the length of the visitor's session and keep nothing afterwards.
- **Privacy policy and terms of use:** not written. Needed before any stranger uploads real data (item 56); they must say exactly what the tool does with a file.
- **Cookies and analytics:** not decided. To be settled before launch, and the privacy policy must match (Pre-Launch-Checklist.md item 9).
- **Accessibility target:** WCAG 2.1 AA for the tool and the project page.
- **Public pages:** no personal name or photo; the footer reads "an IntelliDec LLC project"; nothing is indexed by search engines.

## Open checks

- Old repository carries the author's name: see item 15.
- Other public repositories may still carry the personal email address in older commits: see item 19.
- GitHub may keep the replaced commits reachable by their old IDs for a time. Deleting and recreating the repository would remove them fully; not done, by choice.
- Turn on "Block command line pushes that expose my email" in GitHub (Settings > Emails) if it is not already on.

## Checklist before each push

1. `git status` shows no `.env` file, secret, `.venv\`, `.idea\`, `r-original\` or `data\raw\iowa*` file staged.
2. The full test suite passes (`python -m pytest`).
3. The push line ends `main -> main` and the prompt shows the K-means project folder.

---
IntelliDec LLC
