# Disaster Recovery — K-means and Hierarchical Clustering

How to rebuild everything outside the PC. Updated in the same change as any setting, address, DNS, server, outside service, scheduled job or database change. No secrets are written here; secrets live only in Coolify's environment variables.

## Outside services in use

| Service | What it holds | Address or setting | Since |
|---|---|---|---|
| GitHub | Project code and docs | https://github.com/schirko/K-means-and-Hierarchical-Clustering, default branch `main` | 2026-12-11 |
| GitHub | College original (R script and write-up) | https://github.com/schirko/K-means-and-Hierarchical-Clustering-Using-R, default branch `main` | 2020 |

Repository visibility: the new repository is **public** (recorded 2026-12-11). Anyone can read its files and its commit history, including the author name and email attached to each commit.

## Outside data sources

Nothing here is a service the project depends on while running: each is a file downloaded once. They are listed so the data can be fetched again.

| Source | What it gives | Where | In the repository | Since |
|---|---|---|---|---|
| UCI Machine Learning Repository | Wholesale customers data (Phase 1) | See `data\README.md` | Yes | 2026-12-12 |
| Iowa Department of Revenue (Iowa Data Hub) | Iowa Liquor Sales 2025 (Phase 2) | See `data\README.md` | No (653 MB); the tables built from it are | 2026-12-12 |
| U.S. Census Bureau | 2025 zip code centre points | https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/ | Yes | 2026-12-14 |

## Settings on the PC that affect outside services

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

## Not in use yet

No VPS, Coolify app, DNS record, email, database or scheduled job exists for this project. Each is recorded here when it is created.

## If the GitHub repository is lost

The local project folder holds the full history. Create an empty repository with the same name and run:

```powershell
.venv\Scripts\activate
git remote set-url origin https://github.com/schirko/K-means-and-Hierarchical-Clustering.git
git push -u origin main
```

## Change log

| Date | Change |
|---|---|
| 2026-12-14 | Outside data sources table added; Census Bureau zip code file added as a data source |
| 2026-12-12 | Git global author email changed to the GitHub noreply address; repository history re-stamped and force-pushed |
| 2026-12-11 | New repository's visibility recorded as public |
| 2026-12-11 | New GitHub repository created and connected; local project's remote changed from the Using-R repository to the new one |

---
IntelliDec LLC
