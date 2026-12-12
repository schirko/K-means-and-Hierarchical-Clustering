# Security — K-means and Hierarchical Clustering

Every security measure and check for this project.

## Rules

- No secrets (passwords, keys, tokens, the admin path) in chat, docs or git. Secrets live only in Coolify's environment variables.
- No personal email address, name or photo in public files or on the site. The site reads as a small business; the footer names IntelliDec LLC.

## Measures in place

| Date | Measure | How it was checked |
|---|---|---|
| 2026-12-11 | `.gitignore` excludes `.env` and `.env.*` so local settings files cannot be committed | File read back after writing |
| 2026-12-11 | `.gitignore` excludes `r-original\`, which holds college files carrying the author's name | `git status` showed a clean tree with the folder present |
| 2026-12-11 | New repository started with a fresh history, so the college files are not in any commit | Only `.gitignore` was added in the first commit |
| 2026-12-12 | Git on the project PC uses the GitHub noreply address (global setting), so commits do not expose a personal email address | A fresh clone of the public repo showed the noreply address as author and committer on all 4 commits; a search of the repo files for the old address found nothing |
| 2026-12-12 | History re-stamped and force-pushed to remove a personal email address from earlier commits | Same clone check |

## Open checks

- Old repository carries the author's name: see item 15.
- Other public repositories may still carry the personal email address in older commits: see item 19.
- GitHub may keep the replaced commits reachable by their old IDs for a time. Deleting and recreating the repository would remove them fully; not done, by choice.
- Turn on "Block command line pushes that expose my email" in GitHub (Settings > Emails) if it is not already on.

## Later

Upload handling, input validation, hosting and access controls for the Phase 3 tool are recorded here when designed (Milestone 9).

---
IntelliDec LLC
