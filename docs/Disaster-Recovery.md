# Disaster Recovery — K-means and Hierarchical Clustering

How to rebuild this project's part of everything outside the PC: its app on the server, accounts, DNS, email, database and data. Updated in the same change as any setting, address, DNS, server, outside service, scheduled job or database change. No secrets are written here; secrets live only in Coolify's environment variables and the owner's password manager. Admin addresses (Coolify's dashboard, any admin path) are never written here either: this file names the password-manager entry that holds them.

**Shared server.** The VPS, the Coolify install, the firewall, server backups and the shared accounts (GitHub, OVHcloud, Coolify, the registrars, the password manager) are shared by every site and are recovered once, in [Shared-Infrastructure-Recovery.md](../../IntelliDec-Desk/docs/Shared-Infrastructure-Recovery.md) (`B:\Development\Python\IntelliDec-Desk\docs\Shared-Infrastructure-Recovery.md`, written by IntelliDec Desk 2026-12-22; checked 2026-12-24). Start there for anything about the server itself. This file holds no server steps of its own.

**Reaching Coolify.** The dashboard's address and login are in the password manager, entry `Coolify admin` (as the shared document names it).

## Inventory

The project's outside pieces as of 2026-12-18. Domains, servers, email, databases, scheduled jobs and backups are listed under *Not in use yet* until they exist.

### Outside services in use

| Service | What it holds | Address or setting | Since |
|---|---|---|---|
| GitHub | Project code and docs | https://github.com/schirko/K-means-and-Hierarchical-Clustering, default branch `main` | 2026-12-11 |
| GitHub | College original (R script and write-up) | https://github.com/schirko/K-means-and-Hierarchical-Clustering-Using-R, default branch `main` | 2020 |

Repository visibility: the new repository is **public** (recorded 2026-12-11). Anyone can read its files and its commit history, including the author name and email attached to each commit.

### Outside data sources

Nothing here is a service the project depends on while running: each is a file downloaded once. They are listed so the data can be fetched again.

| Source | What it gives | Where | In the repository | Since |
|---|---|---|---|---|
| UCI Machine Learning Repository | Wholesale customers data (Phase 1) | See `data\README.md` | Yes | 2026-12-12 |
| Iowa Department of Revenue (Iowa Data Hub) | Iowa Liquor Sales 2025 (Phase 2) | See `data\README.md` | No (653 MB); the tables built from it are | 2026-12-12 |
| U.S. Census Bureau | 2025 zip code centre points | https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/ | Yes | 2026-12-14 |

### Settings on the PC that affect outside services

| Setting | Value | Since |
|---|---|---|
| Git author name (global) | The GitHub username | 2026-12-11 |
| Git author email (global) | The GitHub noreply address shown under GitHub Settings > Emails | 2026-12-12 |

On a rebuilt PC, set both before the first commit:

```powershell
git config --global user.name "GITHUB-USERNAME"
git config --global user.email "NOREPLY-ADDRESS-FROM-GITHUB-SETTINGS"
git config user.email
```

Replace the two capitalized values with the real ones. The last line must print an address ending in `users.noreply.github.com`.

### Not in use yet

No VPS app, Coolify app, DNS record, email, database or scheduled job exists for this project yet. Each is recorded here when it is created.

**Planned (2026-12-18):**

| What | Planned setting | Status |
|---|---|---|
| Live tool | Its own Coolify app on the owner's VPS, built from this repository | Not created |
| Address | segments.schirko.com, public (no site lock) | Not created |
| DNS | A record for `segments` in the schirko.com zone, pointing at the VPS. The zone is at GoDaddy (registrar and DNS for schirko.com, per the shared document; login in the password manager) | Not created; the record is written here when it is added |
| Coolify domain setting | "Search engine indexing" = Indexable, so the app's own noindex header is not replaced (item 65) | Not set |
| Project page | Static files at schirko.com/scott/customer-segmentation, in the Schirko repository, deployed by the Schirko app | Live since 2026-12-18 (Schirko commit 4d7b847), built by `scripts\build_site.py`. Rebuild it any time from this repository. The Schirko project's runbook covers its hosting |

The live tool stores nothing, so it has no database and no data to back up. Rebuilding it means redeploying the app from this repository and recreating the settings above.

## If the GitHub repository is lost

The local project folder holds the full history. Create an empty repository with the same name and run:

```powershell
.venv\Scripts\activate
git remote set-url origin https://github.com/schirko/K-means-and-Hierarchical-Clustering.git
git push -u origin main
```

## Emergency plan

| What happens | What to do |
|---|---|
| The live tool is down (once it exists) | Check the VPS is up, then the Coolify app's logs and status, then the DNS record for `segments`, then the HTTPS certificate in Coolify. Redeploy from the last good commit if a change broke it |
| The tool is defaced or tampered with | Stop the app in Coolify, redeploy from a known good commit, rotate any secret listed in Security.md, and record what happened here |
| Spam or bot uploads | Lower the upload rate limit, and if needed stop the app until the cause is understood. No customer data is at risk because nothing is stored |
| The GitHub repository is lost | See *If the GitHub repository is lost* above |
| A data source disappears | The tables built from each source are in the repository; the raw Iowa file is only needed to rebuild them |

Who to contact: OVHcloud for the VPS, the registrar of schirko.com for the domain, GitHub for the repository.

## Restore tests

| Date | What was restored | Result |
|---|---|---|
| 2026-12-14 | The whole repository, by a fresh clone from GitHub into an empty folder, followed by the full test suite | Worked: 119 tests passed (done after each push as part of checking it) |

## Change log

| Date | Change |
|---|---|
| 2026-12-24 | Instructions version 15: the pointer is now a link to the shared recovery document, which exists; admin addresses named by password-manager entry (`Coolify admin`); schirko.com's DNS host (GoDaddy) recorded from the shared document |
| 2026-12-21 | Pointer to the shared server recovery document added (instructions version 11) |
| 2026-12-18 | Project page published at schirko.com/scott/customer-segmentation through the Schirko repository; checked live |
| 2026-12-18 | Project page build added; the page is rebuilt from this repository, so it needs no backup of its own |
| 2026-12-18 | Sections arranged under the documents standard (Inventory, Emergency plan, Restore tests); planned live tool at segments.schirko.com recorded (nothing created yet) |
| 2026-12-14 | Outside data sources table added; Census Bureau zip code file added as a data source |
| 2026-12-12 | Git global author email changed to the GitHub noreply address; repository history re-stamped and force-pushed |
| 2026-12-11 | New repository's visibility recorded as public |
| 2026-12-11 | New GitHub repository created and connected; local project's remote changed from the Using-R repository to the new one |

---
IntelliDec LLC
