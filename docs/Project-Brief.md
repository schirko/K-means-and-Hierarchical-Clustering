# Project Brief — K-means and Hierarchical Clustering

Written after the fact (2026-12-18): records the project as it is, not as it was planned. The project started on 2026-12-11; this brief was added when the project adopted the IntelliDec documents standard, version 9. Where something was not written down at the time, it says "Not recorded".

## Purpose

Small wholesale distributors hold years of invoices but have no analyst to read them. This project builds a free tool that takes a distributor's sales file and answers four questions in plain language: which customers buy alike, which are slipping away, which do not fit their account type, and where each group is. It is also a learning project and a portfolio piece, so every method is shown, tested and explained in notebooks first.

## Audience

| Who | What they need | How they find it |
|---|---|---|
| Small wholesale distributors with no data person on staff | Answers about their own customers without hiring an analyst or setting up an analytics suite | Shown to them directly by the owner (item 28); the site is not indexed by search engines |
| Employers reviewing the owner's portfolio | Evidence of clear thinking: tested methods, honest limits, plain explanations | The card on the portfolio at schirko.com/scott |

The reasoning behind the distributor audience is in [Market-Research.md](Market-Research.md).

## Goals and how we'll measure them

Proposed 2026-12-18 from what the project knows; to be confirmed by the owner (item 66).

| Goal | Measure | 3 months after first use | 6 months | 12 months |
|---|---|---|---|---|
| The project shows employers clear, tested work | Project page and card live on the portfolio; every number traced to a notebook | Page and card live | Tool linked from the card | Kept current with each change |
| Distributors find the answers useful | Conversations held with distributors (item 28); their reactions recorded | 3 to 5 conversations | A decision on whether to go beyond the free version | Not set |
| The tool works on real files | Distributor files tried without errors (counted by the owner, since nothing is stored) | Not set | Not set | Not set |

## Competitors and alternatives

Full detail in [Market-Research.md](Market-Research.md#what-already-exists).

| Alternative | What it does | What this project does differently |
|---|---|---|
| Upload-a-file segmentation tools (for example Divisio, RFM Calc) | General customer groups from a spreadsheet, aimed at online shops | Written for distributors' questions; every answer says how far it can be trusted |
| Segmentation inside shop and email platforms (Shopify apps, Klaviyo) | RFM groups for online stores | Works on any distributor's invoice export, not inside one platform |
| Analytics suites for distributors (Phocas, White Cup, Proton.ai) | Full business intelligence fed from the ERP system | Free, no setup, no ERP connection; for businesses too small for those suites |
| A general AI assistant given a spreadsheet | Quick, cheap answers | Tested methods with stated limits, the same answer every time |

## Scope

**In:** the four questions; a file check page; a demonstration with the Iowa data; downloads of every list; the analysis notebooks; a project page on the portfolio.

**Out (first version):** accounts and passwords; payment; storing any customer data; connections to accounting or ERP systems; address-level maps and delivery routing (item 51); countries other than the United States for the map; explanations written by an AI model (decided 2026-12-18 in the local-model review: text is built by code with the real numbers).

## Constraints

- **Privacy:** an uploaded sales file is held in memory only and never written to disk, a database or logs.
- **Hosting:** the owner's VPS with Coolify. The VPS has no GPU, so nothing in the hosted tool uses a local AI model.
- **Public presence:** not indexed by search engines; no personal name on the tool's pages; the footer reads "an IntelliDec LLC project".
- **Budget:** free to run beyond the existing VPS. Not recorded as a formal limit.
- **Deadlines:** none set.

## Assumptions and dependencies

| Assumption or dependency | Status |
|---|---|
| Distributors can export a sales file with customer, date and amount | Not yet confirmed with any distributor (Owner: item 28) |
| The Census zip code file stays free and public | Public domain; re-issued yearly (item 54) |
| The Iowa data stays available for the demonstration | The tables built from it are in the repository |
| Owner: choose the project's name | Open (item 62) |
| Owner: confirm the goals above | Open (item 66) |

## Kind of project

A **business** in the documents standard's sense (section 2), decided 2026-12-21: the tool serves the public at segments.schirko.com, so the project keeps the full set of documents, including Security's privacy and legal section, the Users Manual, Disaster-Recovery and the Pre-Launch Checklist. It is also a learning and portfolio project.

## Revenue and costs

- **Revenue:** none. The first version is free (decided 2026-12-17). Whether to charge is decided after talking to distributors (item 28).
- **Costs:** no new spending. The tool runs on the owner's existing VPS through Coolify, and segments.schirko.com is a subdomain of a domain the owner already has. The data files are free and public. Not recorded: the share of the VPS's monthly cost this app takes.

## Brand

An IntelliDec LLC project. It sits under no other brand. Decided by the owner on 2026-12-18.

---
IntelliDec LLC
