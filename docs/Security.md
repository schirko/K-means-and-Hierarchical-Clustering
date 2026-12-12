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

## Open checks

- Commits on the public repository carry a personal email address (found 2026-12-11, not yet fixed): see Enhancements-and-Bugs.md item 14.
- Old repository carries the author's name: see item 15.

## Later

Upload handling, input validation, hosting and access controls for the Phase 3 tool are recorded here when designed (Milestone 9).

---
IntelliDec LLC
