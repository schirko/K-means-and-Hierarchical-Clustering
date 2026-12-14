# Tool Design — Customer Segmentation Tool for Small Wholesale Distributors

**Status:** the audience, design rules, four questions and build order were approved by the owner on 2026-12-12. Nothing here is built. This document is filled in as decisions are made and becomes the Milestone 9 design.

## Who it is for (decided 2026-12-12)

A small wholesale distributor: sells to other businesses, keeps invoices in an accounting or ERP system, has no data analyst on staff, and is too small for the analytics suites built for mid-market distributors. The reasoning is in Market-Research.md.

## Design rules (decided 2026-12-12)

1. **Works on the user's own sales file.** The tool is not tied to any state, product or dataset. Iowa Liquor Sales is practice and test data only.
2. **Nothing may depend on Iowa.** No Iowa county lists, licence types or product codes in the tool's logic. Location features use what any US business has (zip code, or latitude and longitude) and public data that covers every state.
3. **Every answer says how far it can be trusted.** Stability, agreement between methods and border customers are shown, not hidden. This comes from Phase 1.
4. **Plain language first.** Each result is explained the way the notebooks explain theirs: how to read it, what it means, what to do next.

## The questions the tool answers (approved 2026-12-12)

| # | Question in the user's words | What the tool shows | What it needs in the sales file |
|---|---|---|---|
| 1 | Which of my customers buy alike? | Groups of customers by what they buy, each described in money and named by its buying pattern | Customer, product or category, amount |
| 2 | Which customers are slipping away? | Customers buying less often or less in total than their own past pattern, largest accounts first | Customer, date, amount |
| 3 | Which customers do not fit their label? | Customers whose account type says one thing and whose buying says another (Phase 1 found 54 of these among 440) | Customer, product or category, amount, plus an account type |
| 4 | Where is each group? | A map of customers coloured by group, and which groups cluster in which areas | Customer, plus zip code or address |

**Running through all four: how sure is this?** Each group carries a confidence note, and customers near a border between groups are listed as "could go either way".

## Minimum sales file

One row per invoice line, or per invoice, with at least:

| Column | Required | Used for |
|---|---|---|
| Customer name or number | Yes | Everything |
| Date | Yes | Question 2 |
| Amount | Yes | Everything |
| Product or product category | For questions 1 and 3 | What they buy |
| Customer type (the user's own label) | For question 3 | Label check |
| Zip code or address | For question 4 | Map |

The tool should run with only the required columns and switch each question on as its column is present.

## Build order (approved 2026-12-12)

1. **Question 2, slipping away.** First, because a sales manager can act on it the same day.
2. **Question 1, buy alike.** The Phase 1 method, on the larger data.
3. **Question 3, label check.**
4. **Question 4, where.**

The owner reviewed the four questions and found nothing missing.

## Question 2 as built and tested (2026-12-13)

| Status shown to the user | Rule | What the tests support saying |
|---|---|---|
| On rhythm | Up to 2 usual gaps since the last order | "Ordering as normal" |
| Overdue | More than 2, up to 4 | "Worth a call: several times more likely than normal to stop" |
| Gone quiet | More than 4 | "Probably lost" |
| Too new to judge | Fewer than 6 orders | "Not enough history" |
| Buying less | On rhythm, spend down 30% or more against the market | "Usually still down next quarter. Check for a seasonal cause first" |

Carried into the tool's design from the notebook:
- Rank every list by the account's size.
- Say when a list is drawn just after a holiday.
- With under two years of history, mark the buying-less sign as unable to allow for seasons.
- The cut-offs should be settings, not fixed values. A distributor's customers may have a different rhythm from Iowa's stores.

## Question 1 as built and tested (2026-12-13)

How the groups are made, in the order the tool would do it:

1. Turn each customer's spend into shares by product family, so size does not decide the groups.
2. Leave out customers with too little buying to judge.
3. Put every share on the same scale.
4. Weigh the evidence on the number of groups: spread removed, silhouette and stability. The gap statistic is shown when it gives an answer and marked as abstaining when it does not.
5. Run k-means, and Ward hierarchical clustering as a cross-check.
6. Name each group from what sets it apart.
7. Report how sure the result is: agreement between the two methods, and the share of customers who stay in their group from one half-year to the next.

Carried into the tool's design from the notebook:
- **The user must supply, or confirm, the product families.** Iowa's 48 names were gathered into 12 by hand. A distributor's own product categories will need the same step, and it is the part that needs their knowledge.
- **A new customer is placed with the nearest group centre.** That is already built (`nearest_group`).
- **A customer's distance from the border should be shown** (item 23), since about one in ten sits near one.
- **Any outside information the user has is used as a check, never as an input:** account type, region, price band.

## Question 3 as built and tested (2026-12-14)

| Shown to the user | Rule | What the tests support saying |
|---|---|---|
| "Firmly in this group" | Margin of 0.10 or more | Rarely placed differently by a second method or a later period |
| "On the border between two groups" | Margin under 0.10 | About half are placed differently by a second method |
| "Fits its label" | In the group most customers with that label are in | |
| "Does not fit its label" | In another group, and firmly | "Worth a look: either an unusual customer or a label to correct" |
| "Not judged" | The label has no typical group (under 80% in any one) | "Customers with this label buy in too many different ways to say" |

Carried into the tool's design from the notebook:
- **The label is the user's own account type.** It will be more reliable than a label guessed from a name, which is all the Iowa test allows.
- **The margin line and the 80% rule are settings,** with 0.10 and 80% as defaults (item 48).
- **Every misfit list is ranked by account size** and shows the margin beside each customer.
- **Wording matters.** The tool never says a label is wrong or a customer is odd. It says the two disagree.

## Question 4 as built and tested (2026-12-14)

| Shown to the user | How it is worked out | What the tests support saying |
|---|---|---|
| Each customer on a map | Centre of the customer's zip code, from the Census gazetteer file; the same city's average as a fallback | Right to about 5 miles. Good for towns and territories, not for streets |
| "Placed by zip code / by city / not placed" | Recorded for every customer | Nothing is dropped or guessed without saying so |
| "This group is gathered in particular places" | Share of neighbours within 10 miles in the same group, against 999 shuffles of the labels | Only said when no more than a few shuffles in a thousand match the real figure |
| "…and it is not just the kind of business" | The same test, shuffling only within each account type | |
| A row per territory | Customers, spend, mix of groups, customers and spend at risk | |

Carried into the tool's design from the notebook:
- **No address leaves the user's computer.** Placement uses a file that ships with the tool. This is a selling point for a cautious small business and should be said plainly.
- **Show the label and the place together.** Notebook 6 found that customers who do not fit their label often fit their place.
- **Territories are the user's own** (item 52); counties were a stand-in.
- **A base map is needed** (item 50), chosen so that it too sends no customer data out.
- **The tool says where, never why.**
- **US only for now.** The gazetteer covers US zip codes. Other countries would need their own file.

## What the Iowa test data can and cannot exercise (2026-12-12)

| Question | Iowa columns that serve it | Gap |
|---|---|---|
| 1. Buy alike | category_name, vendor_name, item, sales_dollars | None |
| 2. Slipping away | ordered_on, sales_dollars | None |
| 3. Label check | None directly | No account-type column; a store type must be derived from store names |
| 4. Where | store_zip_code, county, address | No coordinates; use zip code centre points |

## Not decided yet

Pricing, hosting, how files are uploaded and protected, whether data is stored at all, and the name. These belong to Milestone 9.

---
IntelliDec LLC
