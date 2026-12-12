# Disaster Recovery — K-means and Hierarchical Clustering

How to rebuild everything outside the PC. Updated in the same change as any setting, address, DNS, server, outside service, scheduled job or database change. No secrets are written here; secrets live only in Coolify's environment variables.

## Outside services in use

| Service | What it holds | Address or setting | Since |
|---|---|---|---|
| GitHub | Project code and docs | https://github.com/schirko/K-means-and-Hierarchical-Clustering, default branch `main` | 2026-12-11 |
| GitHub | College original (R script and write-up) | https://github.com/schirko/K-means-and-Hierarchical-Clustering-Using-R, default branch `main` | 2020 |

Repository visibility (public or private) is not yet recorded: see Enhancements-and-Bugs.md item 16.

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
| 2026-12-11 | New GitHub repository created and connected; local project's remote changed from the Using-R repository to the new one |

---
IntelliDec LLC
