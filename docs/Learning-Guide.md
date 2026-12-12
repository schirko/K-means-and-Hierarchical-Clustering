# Learning Guide — K-means and Hierarchical Clustering

A plain-language account of what was built, why decisions were made, and what someone picking this up needs to know.

## What clustering is

Clustering sorts things into groups when nobody has told you what the groups are. Here the "things" are customers and the measurements are how much they spend.

- **K-means** picks a number of groups (k), places a centre for each, and moves the centres until each customer sits with its nearest centre.
- **Hierarchical clustering** starts with every customer alone and keeps joining the two closest groups until there is one. The result is a tree (a dendrogram) that can be cut at any height to get any number of groups.

## Three ideas this project leans on

1. **Scale matters.** Both methods work on distance. If one column runs to 100,000 and another to 1,000, the big column decides everything. Scaling puts columns on equal footing. The college version scaled the data and then ran the models on the unscaled copy, which is the main thing Phase 1 corrects.
2. **Skew matters.** A few very large customers pull centres toward them. Taking the logarithm of spend shrinks the gap between a big customer and a huge one, so ordinary customers are grouped on their own patterns.
3. **Picking k is a judgement backed by evidence.** Elbow, silhouette and gap statistic often disagree. The total within-group spread always shrinks as k grows, so "lowest spread" is never a reason to choose a k. A segment count is good when the groups are stable, separable and useful to act on.

## Decisions so far

| Decision | Why |
|---|---|
| New repo instead of renaming the old one | Keeps the college version intact as the "before"; the new project is Python, not R |
| College files kept locally in `r-original\`, not in the new repo | They are needed for reference in Phase 1 but carry the author's name, and the old repo already holds them |
| Three phases, small to large | Prove the method where it can be checked by hand before scaling up or building a product |
| Data preparation lives in one tested function (`segmentation\prep.py`) | This is the step the college version got wrong; one checked copy is used everywhere |
| Package versions pinned exactly | The environment can be rebuilt the same way later |
| Geography included in Phase 2 | Ties segmentation to location and delivery questions, which sets the project apart from standard examples |

## For whoever continues the work

- Read Beginning-End-Development-Guide.md section 2 for the review of the college assignment. Phase 1 is built around those findings.
- The task list is Enhancements-and-Bugs.md. The plan is Site-Milestones.md.
- Notebooks go in `notebooks\` and follow the pattern: what we are looking for, code, result, how to read it, what it means, what is next and why.

---
IntelliDec LLC
