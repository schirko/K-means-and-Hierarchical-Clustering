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
| *Added 2026-12-21, with column matching and the file check (item 72):* | |
| While the visitor works through the pages, the file is held in the app's memory under a random 43-character token, and deleted 30 minutes after it was last used (`HOLD_MINUTES`), when the visitor presses "Delete my file now", or when the app restarts | Tests: put, get and forget; expiry after the idle time and a use restarting it, with a test clock; a whole visit (upload, check, delete) with temporary files blocked |
| A cap on all files held at once (`MAX_HELD_MB`, 300 MB); beyond it new uploads are asked to try again | A test with a tiny cap |
| The token travels only in a hidden form field, never in a web address, so it never appears in access logs | A test checks every link and form address on the page; the log test searches for the token |
| The pages after the upload accept only small plain forms (64 KB at most, url-encoded), so a file cannot be sent to them, because FastAPI's usual parser would write a large one to disk | A test sends a 2 MB file to both pages with temporary files blocked: refused, and no temporary file was attempted |
| The matching and check pages are marked `Cache-Control: no-store`, since they show the visitor's data | Tests |
| Cell values shown in the first-rows preview are escaped | A test with a cell holding an HTML tag |
| The month chart is drawn as SVG on the server from numbers only, so pages still need no script | A test |
| *Added 2026-12-22, in the security checklist review:* an unexpected error shows a plain page (no stack trace, file name or file content) and still carries every security header. The headers are now applied by `ToolApp`, outside everything else, because ordinary middleware sits inside Starlette's last-resort error handler and a crash page would have left without them | A test forces a crash and checks the page and the headers. A separate check showed the earlier set-up sent a crash page without the noindex header |
| *Added 2026-12-23, with the demonstration (item 76):* the sample is our own public file, read once at start-up and never written; visitors only get a token that points to it. It does not count against the visitors' memory cap, so it cannot be used to fill it, and repeated presses share one copy. `/demo` accepts only the small plain form, like the other pages after the start | `tests\test_demo.py`: shared copy and zero held bytes, works with a full store, a 2 MB file sent to `/demo` is refused, GET is refused |
| The sample's pages link to its source and licence (CC BY 4.0 asks for both). These are plain links, never loaded resources, and `Referrer-Policy: no-referrer` means following one tells the other site nothing | The page test allows exactly those two outside links and still refuses any outside `src` |
| *Added 2026-12-24, with the slipping-away page:* `POST /slipping` reads the same small plain form as the check page (a token and the chosen columns), re-reads the held file in memory and keeps nothing new. The page is `no-store` and noindex like the others. Customer names from the file are shown only to the visitor, escaped by the templates | `tests\test_slipping.py`: no-store and noindex headers, an expired token gives 410, a wrong column choice returns to matching, a GET and a multipart body are refused |
| *Added 2026-12-24, with the buy-alike page:* `POST /alike` reads the same small plain form, re-reads the held file in memory and keeps nothing new; `no-store` and noindex. The clustering runs on the visitor's request only, with fixed limits (2 to 6 groups, 30 resamples, Ward on at most 3,000 customers) so a large file cannot make one request run without end | `tests\test_alike.py`: headers, 410 for an expired token, 405 for GET, a multipart body refused, 422 without a product column |
| *Added 2026-12-27, with the coding baseline:* gitleaks scans what is being committed, on every commit, through pre-commit (`.pre-commit-config.yaml`), so a secret is stopped before it reaches git rather than found by the yearly history scan. Ruff's security rules (S) run on every commit too | The hook config validates (pre-commit 4.7.0); the Desk's baseline test showed gitleaks stopping a commit with sample keys. Switched on once the owner installs gitleaks and runs `pre_commit install` (item 102) |
| *Added 2026-12-27:* a Windows shortcut, `Python - Shortcut.lnk`, had been committed on 2026-12-22. It held only the PC's network name and folder paths, no secret. It is removed from the repository and `*.lnk` is ignored from now on. It stays in the git history, which is acceptable for what it holds | `.gitignore`; `git ls-files` shows no `.lnk` after the owner's commit |
| *Added 2026-12-30, with the downloads (item 92; `POST /labels.csv` and `POST /places.csv` added the same day with items 96 and 97):* `POST /slipping.csv`, `POST /alike.csv`, `POST /labels.csv` and `POST /places.csv` read the same small plain form as the answer pages and build the CSV in memory. Nothing is written to disk. The response is `no-store` with `Content-Disposition: attachment`, and the noindex and security headers apply. **CSV formula injection is neutralised:** any text cell starting with `=`, `+`, `-`, `@`, a tab or a carriage return gets a leading apostrophe (OWASP's advice), because a visitor's file could carry a customer named like a formula that would run when the download is opened. Numbers are left as numbers | `tests\test_downloads.py`: each of the six starting characters escaped; a file with customers named `=HYPERLINK(...)`, `+cmd`, `-2+3` and `@SUM(A1)` downloads them as plain text; the headers; 410, 405, 400 and 422 refusals |
| *Added 2026-12-30, with the label check (item 96):* the tool now reads one more optional column, the visitor's own **label for each customer** (account type, channel). It is handled exactly like the other columns: read from the held file in memory, never written or logged, and gone when the file is deleted. Labels a visitor's file carries go into `labels.csv` through the same formula-safe writer. The data collected changed, so this checklist was re-checked: no item's answer changes (no new storage, outside service or sign-in) | `tests\test_misfits.py`: the page is `no-store`; a label `=Shop` downloads as `'=Shop`; missing columns, an expired token and a GET are refused (422, 410, 405) |
| *Added 2026-12-30, with the map (items 97 and 106):* the tool reads the visitor's **zip code** column. Customers are placed from the Census Bureau's zip code centres, a public file that ships with the app and is read once at start-up: **no address or zip code is sent to any outside service** (no geocoding, no map tiles). The maps are SVG drawn on the server, with no script, so the Content-Security-Policy is unchanged. Zip codes go into `where-each-group-is.csv` and `label-check.csv` through the same formula-safe writer, and the page is `no-store`. The data collected changed, so the checklist was re-checked: no item's answer changes (no new storage, outside service or sign-in) | `tests\test_places.py`: the page has no `<script>`; it is `no-store`; a missing Census file gives a 503 page while the other answers keep working; missing columns, an expired token and a GET are refused (422, 410, 405) |
| No other origin is granted access (no CORS set-up) | A test with a request and a preflight from another origin |
| The app runs as one process, because held files live in that process's memory | Written into `app\main.py` and the Training Guide; checked again at deploy (item 74) |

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

**What the tool promises visitors** (start page and Users Manual), and what enforces each part: held in memory only (`app\uploads.py`, `app\store.py`, the no-disk tests); deleted after 30 idle minutes or on request (`app\store.py` and its tests); never in logs (the log tests). If any of these changes, the start page, the Users Manual and this section change in the same commit.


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

## Incident plan

Added 2026-12-22 (security checklist S37). Until the tool is deployed, nothing of this project runs online except the project page, which is served by the Schirko site.

| If… | Do this |
|---|---|
| The tool is defaced, misbehaves or is suspected of being broken into | Stop its app in Coolify (the tool stores nothing, so stopping it loses no data); redeploy from a known good commit; rotate any secret in *Secrets* (none so far); record what happened in Disaster-Recovery.md |
| A secret or personal detail is found in the repository | Remove it, rewrite the history if needed, rotate the secret at once, and re-run the secret scan (S35) |
| A visitor's file may have been exposed | The tool holds files only in memory, for at most 30 minutes, so any exposure is limited to files held at that moment. Stop the app (which clears memory), find the cause before restarting, and tell affected visitors as soon as possible through the project page. There are no accounts or contact details, so this notice is the only route; take legal advice from the attorney on any duty to notify |

Contacts: OVHcloud for the VPS; the registrar of schirko.com for the domain; GitHub for the repository; the attorney for any duty to notify. Step-by-step recovery is in Disaster-Recovery.md, *Emergency plan*.

## Checklist before each push

1. `git status` shows no `.env` file, secret, `.venv\`, `.idea\`, `r-original\` or `data\raw\iowa*` file staged.
2. The full test suite passes (`python -m pytest`).
3. The push line ends `main -> main` and the prompt shows the K-means project folder.

<!-- SECURITY CHECKLIST SECTION: copy from this line -->

## Security checklist (checklist version 3)

From the IntelliDec security checklist, `B:\Development\Python\IntelliDec-Desk\docs\Security-Checklist.md`,
which says how to check each item. **Status:** Done, Partly, Not yet, Doesn't apply (with a short reason) or Shared
(the company server, the PC, or in a suite the suite core's Security.md). **Evidence:** where it's set and how it
was checked, with the date, or "see
Controls: <row>"; never a secret, a password, the admin path or the detail of an open weakness. **Task:** the
Enhancements-and-Bugs item for every Partly or Not yet. Not every item applies to every project.
Record `- **Security checklist:** 3` in the Current Status block of Site-Milestones.md when this is filled in
(until then: `- **Security checklist:** — (not yet, see <task ID>)`).

### A. Transport and encryption

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S1 | HTTPS everywhere | Site, Server | Not yet | The tool is not deployed yet. The HTTP-to-HTTPS redirect is set in Coolify at deploy and checked there. (The project page on schirko.com/scott is served by the Schirko site, which records it.) | 78 |
| S2 | TLS hardened | Site, Server | Not yet | Not deployed yet; SSL Labs check at deploy. | 78 |
| S3 | Certificates and HSTS | Site, Server | Partly | HSTS header (max-age one year, without includeSubDomains) built into the tool and tested 2026-12-22: see Controls, *Other headers*. Certificate renewal and its monitor are set at deploy. | 78, 79 |

### B. Accounts, sign-in and access

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S4 | MFA on every account that controls the project | All | Done | MFA: on, confirmed by the owner 2026-12-24, for GitHub, the schirko.com registrar and DNS (GoDaddy), OVHcloud and Coolify. These accounts are shared by every site, and the shared recovery document records the same (Shared-Infrastructure-Recovery.md, its accounts table). |  |
| S5 | Passwords for the project's own users | Accounts | Doesn't apply | No user accounts or passwords: the tool has no sign-in. |  |
| S6 | Sessions and cookies | Accounts | Doesn't apply | No sessions or cookies: the tool sets no cookie (a held file is reached by a token in a hidden form field; see Controls). |  |
| S7 | Authorization on every request | Accounts | Doesn't apply | No accounts or per-user records. A held file can only be reached with its own 43-character random token (see Controls). |  |
| S8 | Sign-in and recovery flows | Accounts | Doesn't apply | No sign-in or recovery flows. |  |
| S9 | Admin pages | Site, Accounts | Doesn't apply | No admin pages. FastAPI's developer pages are switched off (see Controls). |  |

### C. Input handling and application defenses

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S10 | No injection | All with code that takes input | Done | No database, no SQL, no shell commands and no file paths built from input: the code was searched 2026-12-22 for subprocess, shell, eval, exec and query calls, and none exist. Uploads are parsed as text tables only. |  |
| S11 | No cross-site scripting | Site | Partly | Template auto-escaping on every page; tests put script and HTML tags in a file name, column names and cells, and they show as text. Content-Security-Policy with no inline or outside scripts (see Controls). Built in the tool's code and tested 2026-12-22; not live yet, so re-checked on the live address after deploy. | 78 |
| S12 | CSRF protection | Accounts | Doesn't apply | No accounts or cookies. The only state-changing forms act on the visitor's own held file and need its secret token, which another site cannot know; nothing changes on a GET. |  |
| S13 | Safe file uploads | Uploads | Partly | See Controls: held in memory only, size and row limits, read as data only, Excel and binary files refused by content. Nothing is stored or served back, so no malware scan is needed. Built in the tool's code and tested 2026-12-22; not live yet, so re-checked on the live address after deploy. | 78 |
| S14 | Outbound requests are fenced (SSRF) | All that fetch URLs | Doesn't apply | The tool and scripts fetch no URLs. |  |
| S15 | No open redirects | Site | Done | No redirects take an address from the visitor: the code has no redirect responses (searched 2026-12-22). |  |
| S16 | CORS is narrow | Site, Server | Done | No CORS set-up, so no other origin is granted access; a test sends a request and a preflight from another origin and checks no Access-Control-Allow-Origin comes back (2026-12-22). |  |
| S17 | Errors fail safe | All with code | Partly | Fixed during this review (2026-12-22): an unexpected error now shows a plain page with no stack trace, file name or file content, and still carries the security headers (a test forces a crash and checks all three). Every other error is a fixed plain message (see Controls). Fixed in code 2026-12-22, live after the next deploy. | 78 |
| S18 | Webhooks are verified | Payments | Doesn't apply | No payments or webhooks. |  |
| S19 | Card data never touches our server | Payments | Doesn't apply | No payments. |  |

### D. Configuration, software and supply chain

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S20 | Kept up to date and minimal | All | Done | Every package is pinned in requirements.txt. Checked 2026-12-22 against the latest releases: all current except FastAPI, raised from 0.168.3 to 0.168.4 the same day with the full test suite passing (214 tests). Monthly check in the Training Guide's Upkeep. Container image updates are S28. |  |
| S21 | Dependency scanning | All | Done | Pinned exactly in requirements.txt. pip-audit run 2026-12-22: one advisory, GHSA-rr9w-vmjp-9cg9, in Pillow 13.0.0 (pulled in by matplotlib for the notebooks' and the page build's charts). No fixed release exists yet; it does not reach this project, which never opens images supplied by anyone. Recorded with that reason; re-checked each month. |  |
| S22 | Secure configuration, no defaults | All, Server | Partly | Debug off, developer pages off, no directory listings, plain error pages, one process (see Controls and S17). Built in the tool's code and tested 2026-12-22; not live yet, so re-checked on the live address after deploy. The server half is Shared (server): to be recorded in the shared document. | 78 |
| S23 | Security headers | Site | Partly | See Controls: Content-Security-Policy, nosniff, X-Frame-Options DENY, Referrer-Policy, Permissions-Policy and HSTS on every response, including crash pages since this review. Built in the tool's code and tested 2026-12-22; not live yet, so re-checked on the live address after deploy (securityheaders.com). | 78 |
| S24 | Outside scripts kept few and pinned | Site | Done | No outside scripts or fonts on the tool or the project page; tests check every page for outside scripts and links (2026-12-22). |  |

### E. Network, infrastructure and perimeter

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S25 | Web Application Firewall | Site, Server | Not yet | Whether the tool sits behind a CDN or WAF is decided at deploy. | 84 |
| S26 | Rate limiting, bots and DDoS | Site, Server | Not yet | Upload rate limiting is not built yet; the limit should cover "Try the sample" too, since each press adds a small held entry. DDoS protection depends on S25. | 71 |
| S27 | Server hardened | Server (usually Shared) | Shared | Shared (server): to be recorded in the shared document. The tool will run on the company VPS through Coolify. |  |
| S28 | Containers | Server | Not yet | No container yet: the Dockerfile is written at deploy, to run as a non-root user with no secrets in the image. | 80 |
| S29 | Database protected | Server | Doesn't apply | No database of any kind: nothing is stored. |  |
| S30 | DNS and domain | Site | Shared | schirko.com's registrar lock, DNSSEC and CAA record are managed with the Schirko site, which owns the domain. This project's part, the `segments` record, is added at deploy and recorded in Disaster-Recovery.md. |  |
| S31 | Email authentication | Email, Site | Doesn't apply | The tool sends no email. Mail records for schirko.com belong to the Schirko site. |  |

### F. Monitoring, detection and recovery

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S32 | Malware and file integrity | Site, Server | Not yet | Not deployed. The plan is a Coolify app rebuilt from git on each deploy, with nothing edited on the server by hand. | 80 |
| S33 | Security logging and alerts | Accounts, Server | Partly | No accounts, so no sign-in events. Logs hold only the request line: no file name, content or token (tested 2026-12-22; see Controls). Log retention on the server and an alert on error spikes are not set up yet. | 81 |
| S34 | Backups tested | All with data | Done | The tool stores no data, so there is nothing to back up. The code is in GitHub and on the owner's PC; a restore from a fresh clone is tested after each push (Disaster-Recovery.md, Restore tests). |  |
| S35 | Secrets managed | All | Done | No secrets exist yet (see Secrets). `.env` holds only the page build's folder path and is git-ignored. gitleaks 8.30.0 scanned all 24 commits of the git history and the working copy on 2026-12-22: no leaks found. Every commit is stamped with the GitHub no-reply address. |  |
| S36 | Security testing | Site, Accounts | Not yet | The pre-launch scan (OWASP ZAP baseline), the header and TLS checks, and an OWASP Top 10 review of the code are done before launch. | 78 |
| S37 | Incident plan | Site, Accounts | Done | The *Incident plan* section below, added 2026-12-22; Disaster-Recovery.md holds the step-by-step emergency plan. |  |
| S48 | Uptime and health monitoring | Site, Server | Not yet | No uptime or certificate monitor yet; set up with the deploy. | 79 |

### G. Privacy and personal data

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S38 | Personal data inventory and minimization | Accounts, Site | Done | See *Privacy and legal*: no personal data is collected; an uploaded file is held in memory for at most 30 minutes after last use and then deleted by the code itself (tested with a test clock, 2026-12-22). |  |
| S39 | Deletion and export | Accounts | Doesn't apply | No accounts and nothing kept. A visitor can delete a held file at once with "Delete my file now". |  |
| S40 | Policies match reality | Site | Not yet | No privacy policy or terms yet. Outside processors once live: OVHcloud (the VPS) receives uploaded files in memory; nothing else. | 56 |

### H. AI, Claude and local models

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S41 | Outside text is data, never instructions | AI | Doesn't apply | No AI in the tool or the analysis code. (Optional local-model notebooks were proposed 2026-12-16 and not started; this row is revisited if they are.) |  |
| S42 | Model output is checked before use | AI | Doesn't apply | No AI output is used. |  |
| S43 | MCP servers and connectors are scoped | AI | Doesn't apply | The project owns no MCP server or connector. |  |
| S44 | What goes into and comes out of AI services is controlled | AI | Doesn't apply | Nothing is sent to an AI service. |  |
| S49 | A person approves high-impact actions | AI | Doesn't apply | No agent or AI feature takes actions. |  |
| S50 | AI supply chain | AI | Doesn't apply | No models or AI components are used. |  |
| S51 | Training and retrieval data can be trusted (poisoning) | AI | Doesn't apply | No training or retrieval data. |  |
| S52 | Hidden context is assumed public | AI | Doesn't apply | No prompts or tool descriptions. |  |
| S53 | Local AI and notebook servers aren't exposed | AI, Local | Not yet | The notebooks run in Jupyter inside PyCharm on the owner's PC. Not yet checked that its server listens only on this PC. (This project does not use Ollama.) | 83 |

### I. Code, repository and the PC

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S45 | Before each push | All | Done | See *Checklist before each push*: no `.env` or secret staged, tests pass, ignored folders not staged. |  |
| S46 | Repository settings | All | Not yet | The repository is public on purpose (the owner's choice, 2026-12-11). GitHub secret scanning and Dependabot alerts have not been confirmed as on. | 82 |
| S47 | The PC | All (Shared) | Shared | Shared (PC): recorded once in IntelliDec Desk's Security.md. |  |

<!-- SECURITY CHECKLIST SECTION: to this line -->

---
IntelliDec LLC
