# Learning Guide — K-means and Hierarchical Clustering

A plain-language account of what was built, why decisions were made, and what someone picking this up needs to know.

## What clustering is

Clustering sorts things into groups when nobody has told you what the groups are. Here the "things" are customers and the measurements are how much they spend.

- **K-means** picks a number of groups (k), places a centre for each, and moves the centres until each customer sits with its nearest centre.
- **Hierarchical clustering** starts with every customer alone and keeps joining the two closest groups until there is one. The result is a tree (a dendrogram) that can be cut at any height to get any number of groups.

For a fuller explanation with pictures, see the Background section at the top of notebook 1.

## Three ideas this project leans on

1. **Scale matters.** Both methods work on distance. If one column runs to 100,000 and another to 1,000, the big column decides everything. Scaling puts columns on equal footing.  An easy mistake is to scale a copy of the data and then run the model on the original; the project guards against it by preparing data in one tested function.
2. **Skew matters.** A few very large customers pull centres toward them. Taking the logarithm of spend shrinks the gap between a big customer and a huge one, so ordinary customers are grouped on their own patterns.
3. **Picking k is a judgement backed by evidence.** Elbow, silhouette and gap statistic often disagree. The total within-group spread always shrinks as k grows, so "lowest spread" is never a reason to choose a k. A segment count is good when the groups are stable, separable and useful to act on.

## What notebook 1 showed

- As recorded, the Fresh column alone carries about 45% of the influence on distance and Delicassen about 2%. Clustering the raw table would mostly sort customers by how much Fresh they buy.
- The largest customer spends 13 to 50 times the typical amount, depending on the category.
- After the log and scaling, all six categories count equally.
- Grocery, Milk and Detergents_Paper rise and fall together. That looks like shops restocking shelves, as opposed to kitchens buying fresh and frozen food. Notebook 2 tests whether the clusters split that way.

## What notebook 2 showed

- The customers fall into two groups: 252 fresh-and-frozen buyers (mostly hotels, restaurants and cafes) and 188 shelf-goods buyers (mostly retailers). The smaller group brings in 58% of the spend.
- Two different methods placed 90% of customers the same way, and the groups match the sales channel for 86% of customers without the method ever seeing it.
- The groups overlap. They are two ends of a range, not two islands.

## Four ways to judge the number of groups

| Tool | Plain meaning | Its weakness |
|---|---|---|
| Spread removed (elbow) | How much tighter groups get when one more is added | The total always improves; only the size of each gain is informative |
| Silhouette | Whether customers sit closer to their own group than the next one. -1 to 1; above 0.5 is clear separation, around 0.25 means overlap | Favours round, similar-sized groups |
| Gap statistic | Whether the data is more tightly grouped than data with no groups would be | Depends on how the "no groups" data is made up |
| Stability | Whether the same groups come back when the customer list is redrawn at random | Takes many runs; a stable grouping can still be unhelpful |

No one of these settles it. The project uses all four and looks for agreement.

## Linkage, in one paragraph

Hierarchical clustering joins the two closest groups, over and over. "Closest" can mean nearest members (single), farthest members (complete), average distance (average), or least added scatter (Ward). On this data the first three mostly peel off isolated customers. Ward gives usable groups, because it has the same goal as k-means.

## Where the tool fits in the market

A general tool that turns an uploaded file into customer groups already exists and is nearly free. Tools for wholesale distributors exist too, built for larger companies. The recommended place for this project's tool is in between: small wholesale distributors. Whether they want it has not been tested. See Market-Research.md.

## Two terms from the market research

**RFM** stands for recency, frequency and monetary value: how recently a customer last bought, how often they buy, and how much they spend. Scoring customers on those three is the oldest and simplest way to sort them, and most of the cheap segmentation tools are built on it. It describes how much and how often someone buys. It says nothing about what they buy, which is what Phase 1's groups are based on. Phase 2 uses both.

**Klaviyo** is an email and text-message marketing platform for online shops. It appears in the research because it sells RFM analysis as an add-on, which shows that segmentation for online shops is already well served.

## What notebook 3 showed

- **Lateness** is the days since a customer's last order divided by their usual gap between orders. It lets one rule fit a weekly buyer and a monthly buyer.
- Stores more than 2 usual gaps late were many times more likely to stop ordering than stores on rhythm. Stores more than 4 gaps late had almost all gone.
- Against a plain "no order in 21 days" rule, lateness found nearly the same stores with 16 to 56 fewer false alarms.
- A store still ordering but spending 30% less (after allowing for the market) usually stays down the next quarter.
- **Backtesting** is how these were checked: stand at a past date, raise the flags with only what was known then, and compare with what happened after. A warning sign that has not been tested this way is a guess.
- Two cautions surfaced: a quarter-on-quarter comparison flags seasonal businesses every autumn, and a list drawn straight after the holidays has extra false alarms.

## What notebook 4 showed

- **Cluster on shares when customers differ greatly in size.** Turning each store's spend into shares that add up to 1 describes what it buys and takes size out. Size is then looked at separately.
- Three groups of stores: whiskey-liqueur buyers (mostly convenience stores), broad-range buyers (supermarkets, big-box stores, most liquor stores; three quarters of the money) and tequila-and-brandy buyers (a small group of sizeable accounts in the larger cities).
- **A held-out check is the strongest evidence a clustering can have.** The method saw only the mix of spirits. The groups still differed on kind of business, bottle size and price per liter.
- **Checking over time.** 91% of stores were in the same group in both halves of the year, so a group describes how a store buys, not a passing state.
- **Evidence can disagree or abstain.** The gap statistic could not pick a number of groups here. The honest report is that three kinds of evidence chose three and one gave no answer.
- **This result is less firm than Phase 1's**, and the notebook says by how much: more overlap, and more movement when unusual stores are removed.

## What notebook 5 showed

- **A margin says how firmly a customer sits in its group**: 1 minus (distance to its own centre divided by distance to the next nearest). Near 0 is on a border.
- **Test a confidence measure before trusting it.** The margin was checked against two things it was not built from: whether a second method places the store differently, and whether the store changes group over time. Both are common at low margins and almost absent at high ones.
- **Only judge against an expectation the data supports.** Convenience, grocery and big-box stores each have a typical group. Liquor stores do not, so no liquor store is called a misfit.
- 88% of judged stores fit their label. 132 clearly do not, and the largest kind is convenience stores that buy, and spend, like specialist accounts.
- **A mismatch is a question, not an answer.** It can mean an unusual customer or a wrong label. Someone who knows the account has to say which.

## What notebook 6 showed

- **A zip code is enough to put a customer on a map.** The Census Bureau publishes the centre point of every zip code area. It is right to about 5 miles, works in any state and needs no outside service.
- **A map can mislead, so test it.** Cities have more of everything. To ask whether a group is really gathered, count how many of each member's neighbours are in the same group, then shuffle the group labels many times and count again. If the real figure beats every shuffle, the gathering is not chance.
- **Rule out the obvious cause.** Shuffling labels only among stores of the same kind of business showed the pattern was about place, not about where liquor stores are.
- Tequila-and-brandy buyers are gathered in particular cities: six hold 65% of them. Neighbouring cities can be completely different.
- The "misfit" convenience stores of notebook 5 buy like the stores around them. **A customer that does not fit its label may fit its place.**
- Customers slipping away are spread out. That list is worked account by account, not territory by territory.
- **Say what the data cannot tell you.** It shows where, not why.

## A lesson from the Iowa data: adding up is not the same as being right

The first build of the Iowa tables passed its check to the cent, and the data was still wrong: the state's file holds every invoice line twice from 16 October. The check compared the tables with the invoice lines, and the lines were the problem.

Two kinds of check are needed, and they answer different questions:

| Check | Question | Catches |
|---|---|---|
| Reconciliation | Do my tables add up to my input? | Mistakes in my own code |
| Plausibility | Does the result look like the real world? | Mistakes in the input |

What gave it away was a plausibility check done by eye: December sales 2.3 times a normal month. The proof was a simple one. If every line arrives twice, every count is even, and from 16 October every one of 17,411 order days had an even number of lines. The build now carries a month-by-month table so that the next fault of this kind is flagged without anyone having to notice it.

## Decisions so far

The full list, with the options considered and when to revisit each, is in Beginning-End-Development-Guide.md section 5 (Decisions). The table below is the short version.

| Decision | Why |
|---|---|
| New repo with a fresh history | The project is a fresh Python build, not a port of earlier work |
| Earlier assignment files kept locally in `r-original\`, not in the repo | Background only; they carry the author's name |
| Phase 1 does the analysis properly instead of reproducing the 2020 assignment | The project is about the method, not the assignment |
| Log first, then scale | Scaling a column that still has a long tail leaves the tail in place |
| Channel and Region held out of clustering | Codes are not distances, and a held-out label is an outside check on the groups |
| Stores are clustered on the make-up of their spend, not the amounts | Stores differ a thousandfold in size; amounts would sort them by size |
| 48 category names are gathered into 12 families | Near-duplicate names, and too many columns to compare stores on |
| Lateness is measured against each customer's own rhythm | Most stores order weekly and many do not; tested against a fixed rule and found better |
| Warning signs are tested against what happened next | An untested cut-off is a guess |
| The tool is for small wholesale distributors | A general upload-and-segment tool already exists and is nearly free; small distributors sit between those and the suites built for larger ones |
| The tool must not depend on any one state or dataset | It runs on the user's own sales file; Iowa is test data |
| Two groups, not three | All four kinds of evidence agree on two; three does not come back reliably |
| K-means as the working answer, Ward as the cross-check | K-means was more stable and gives a simple rule for placing new customers |
| Groups named from what they buy, in code | Group numbers are arbitrary and can swap between runs |
| The data file ships with the project | Works offline and gives the same result on every run; the licence allows it |
| Three phases, small to large | Prove the method where it can be checked by hand before scaling up or building a product |
| Data preparation lives in one tested function (`segmentation\prep.py`) | Preparation is the step most easily got wrong; one checked copy is used everywhere |
| Package versions pinned exactly | The environment can be rebuilt the same way later |
| Geography included in Phase 2 | Ties segmentation to location and delivery questions, which sets the project apart from standard examples |
| The sales file is held in memory only, never stored (owner, 2026-12-17) | Nothing to leak, back up or delete later; the simplest privacy promise to keep |
| First version free, no accounts, shown on the portfolio (owner, 2026-12-17) | Show it to employers and distributors before building billing |
| FastAPI for the tool (owner, 2026-12-17) | A product look, the same framework as the owner's other apps, a base for accounts later; the analysis code is unchanged |
| The project writes only its own folder on the portfolio | The portfolio's standing rule: several projects share it, and edits to its front page by other projects have been lost before |

## The web tool's first piece

The tool lives in `app\`. The first piece is a start page and a file check, built privacy first:

- **Why the app reads uploads itself.** FastAPI's usual way of receiving a file keeps small files in memory but quietly writes anything over 1 MB to a temporary file on disk. The tool promises never to write a sales file to disk, so `app\uploads.py` streams the upload straight into memory and stops as soon as the size limit is passed. A test blocks every way of creating a temporary file and uploads a file bigger than 1 MB to prove it.
- **One place adds the privacy headers.** A small piece of middleware adds the noindex header and the security headers to every response, so a page added later cannot forget them, and neither can error pages or the style sheet.
- **Nothing from the file is logged or repeated.** Error messages are fixed text, and names from the file are escaped before they appear on a page.

## The web tool's second piece: matching the columns and checking the file

- **The file has to be held between pages.** Matching the columns is a second page, so the file must still be there when the visitor presses "Check the file". It is held in the app's memory under a long random token for up to 30 minutes after it was last used, and the visitor can delete it at once. This is what the owner decided on 2026-12-17 ("held in memory while the visitor's session is open, never written to disk"). The start page's promise was reworded to match.
- **The token never goes in a web address.** Addresses end up in logs and browser history; a hidden form field does not.
- **Guessing columns uses names and contents together.** A column called "Sales Date" holds dates, not money; an "Invoice Number" column holds unique whole numbers, not amounts. The guess is only a starting point: the visitor confirms every column.
- **The file check is the Iowa lesson, built in.** The Iowa file added up and still held every line twice from mid-October. The check looks for exact repeated lines and months that are far off their neighbours. Run on the project's own Iowa table with the October repeats put back, it found 17,411 repeated lines, the same number of affected order days found in notebook work, and flagged November.
- **Only small forms after the upload.** The pages after the upload accept only short plain forms. A file sent to them is refused, because FastAPI's usual way of reading a form would write a big file to disk.

## The web tool's third piece: a demonstration with no upload

- **Why it exists.** An employer or a distributor looking at the tool should not have to hand over a sales file to see what it does. "Try the sample" loads a ready-made file and runs the real pages on it.
- **The sample is the same file the tests use.** `data\sample\iowa-sample-sales.csv` was built from the Iowa download (one row per store, order day and product group, 300 stores, a fixed seed; first without product groups, rebuilt with them on 2026-12-24), with column names and formats a real export might have ("Sold To", "Inv Date" as MM/DD/YYYY, "Ext Price" with $ and commas). So the demonstration also shows the column guessing working on messy-looking names.
- **One copy, shared.** The file is read once when the app starts. Every visitor who tries it gets their own token, but all the tokens point to the same bytes, so a hundred visitors trying the sample use no more memory than one. That is also why the sample does not count against the cap on visitors' files: it can't fill it.
- **It is not held to the visitors' limits.** The row limit protects the server from visitors' files; the sample is our own fixed file, so a lower limit set on the server cannot break the demonstration. A test sets a 1,000-row limit to prove it.
- **The licence asks for credit.** CC BY 4.0 lets anyone reuse the data if they name the source and the licence, so every sample page links both.
- **A bug the demonstration caught.** The first version crashed with a plain "something went wrong" page when the row limit was lower than the sample, because it reused the visitors' limit. The page test found it; the fix is above.

## The web tool's fourth piece: the first answer, who is slipping away

- **Nothing new was invented.** The statuses, the cut-offs (2 and 4 usual gaps, 6 orders, 30%) and the buying-less sign are the ones built and tested in notebook 03 (`segmentation\attrition.py`). The new file, `segmentation\slipping.py`, only joins a visitor's file to them.
- **Judged as of the last date in the file.** Judging as of today would call every customer in an old export "gone quiet". The last date in the file is the honest "now" for that file.
- **A day with only returns is not an order.** Notebook 03 counted every store-day. A day that nets to zero or below is a credit, not an order, so the page leaves it out of the ordering rhythm (it still counts in spend). On the full Iowa year this moves one store, and a test pins that down: 1,954 on rhythm against the notebook's 1,955, and 182 buying less against 183.
- **The small-account floor scales with the file.** Iowa used a fixed 2,000 dollars, which was about 11% of its median store's quarter. A distributor's amounts could be in any currency or size, so the page uses a tenth of the median customer's base quarter. On Iowa that is 1,818 dollars, and it gives exactly the notebook's 183. A test multiplies every amount by 1,000 and checks nothing changes.
- **It says when to trust it less.** The holiday, seasons, short-history and few-customers warnings come straight from what notebook 03 found in the Iowa year.
- **The figures were checked a second way.** The sample's counts (260, 2, 16, 22, 24) and the overdue spend (194,523) were worked out separately from the raw CSV with plain pandas and the notebook's functions, and the page test checks the page shows those exact numbers.
- **The column choice travels in the form.** Nothing is saved between pages, so the check page's answer button carries the token and the chosen columns as hidden fields, and the answer page re-reads the held file.

## The web tool's fifth piece: the second answer, who buys alike

- **Notebook 04 decided by looking; the page decides by written rules.** Nobody is looking when a visitor uploads a file, so each judgement call became a rule, and each rule was checked to give notebook 04's answer on the Iowa year:
  - *How many groups:* of 2 to 6, the best silhouette among those that survive resampling (worst 5% of 30 redraws at 0.80 or better). On Iowa it picks 3, as the notebook did by weighing four kinds of evidence.
  - *Who is judged:* 6 order days and 7.5% of the median customer's spend. Iowa's 5,000 dollars was 7.4% of its median store; the share keeps the rule fair for any currency or size of business.
  - *Product groups:* the visitor's own column, the 11 largest kept and the rest together. Notebook 04 gathered 48 names into 12 by hand; a visitor's file could hold thousands of items.
  - *Names:* a group "leans to" a product group when its share is both 1.3 times the average customer's **and** 5 points above it. The first try used only the 1.3 times test, and Iowa's broad-range group came out as "Leans to Gin" because gin went from 1% to 2%. A lean has to be material as well as relative.
- **The result on Iowa:** 1,067 / 799 / 217 stores against the notebook's 1,075 / 793 / 217; 99.6% placed the same; the same 242 border stores as notebook 05.
- **The names compare with the average customer, not an even split.** In a made-up test, customers with an even mix of four products were named "Leans to Cheese and Dates", because the other groups pulled the average down to 15% for those two. That is the rule working: compared with the average customer, they do buy more of them.
- **A group of one isn't a group (added 2026-12-27).** On the rebuilt 300-store sample no grouping survived resampling, so the rule fell back to the most stable, and that was 5 groups, one of them a single store. A distributor shown a "group" of one customer would stop trusting the page. The rule now leaves out any grouping with a group under 2% of the customers (never under 5), then chooses as before. The sample now gives three groups that mirror Iowa's (whiskey liqueur, American whiskey, tequila and brandy), and the page still says the grouping isn't stable, because 300 stores are too few to be sure. Iowa's answer didn't change: its smallest group, 217 stores, is far above the line.
- **Ward only sees up to 3,000 customers.** Its memory grows with the square of the customers; the page says when it used a sample.
- **The sample needs a product column.** The sample file had none, so it is rebuilt from the raw Iowa download with a "Product Group" column (the 12 spirit families); `scripts\make_sample_sales.py` checks every store-day adds up to the processed table before writing.

## The web tool's sixth piece: the third answer, who doesn't fit their label

- **What it does.** A distributor labels each account (convenience store, restaurant). "Who buys alike" groups customers by what they buy. This page lines the two up: for each label, which group most of its customers are in, and which customers are somewhere else. Notebook 05 built and tested the method on Iowa; the page uses its function, `expected_groups`, unchanged apart from one new option.
- **One new rule: at least 10 customers before a label is checked.** With no minimum, a label carried by two customers who happen to share a group would get an "expected" group, and a third customer with that label would be called a misfit on the strength of two others. Ten is a judgement call, written down and tested, like the 80% and the 0.10 margin.
- **The latest label wins.** Labels are often on every invoice line and can change; the one on the latest line is the one the business uses now. The page counts customers whose label changed.
- **The sample needed a label.** Public Iowa data has no account type, so the sample got a Store Type column guessed from each store's name, with the same rules notebook 05 used. The page says plainly that the sample's labels are guesses. Some "misfits" are really bad guesses: "WMART / DAVENPORT" is read as a convenience store because its name ends in "MART". That is a good example of what the page is for: either the customer or the label needs a look.
- **Adding the column without the raw data.** The sample is normally built from the 653 MB Iowa download, which isn't in Claude's workspace. Because the store type depends only on the store's name, it was added to the existing file and the script was updated to produce it too; a check proved every other column stayed byte for byte the same.
- **A template bug caught by looking.** The first screenshot showed "Checked? Yes" for every label, including liquor stores at 49%. The counts were right (the code judged correctly) but the template tested the expected group with `if r.expected`, and an empty value in pandas (NaN) counts as true in Jinja. It now tests the reason instead, and a test reads that column.

## The web tool's seventh piece: the fourth answer, where each group is

- **Places without sending addresses anywhere.** Each customer is put at the centre of their zip code, from the Census Bureau's public file of zip code centres. The file ships with the tool, so nothing leaves the server. Notebook 06 checked the accuracy: about 5 miles outside cities.
- **Why one map per group.** The first idea was one map with a colour per group. Colour stops working beyond about three groups on a scatter map: some pairs of colours can't be told apart by colour-blind readers, or even by everyone. The tool can find six groups. So each group gets its own small map: its customers in blue, everyone else pale grey. Every reader can see where the group is, and dark mode just works.
- **No map underneath.** Real map tiles would come from an outside service and need a script, breaking the page's two promises (nothing sent out, no scripts). As in notebook 06, the customers trace the region themselves; Iowa's outline is clear on the sample.
- **"Gathered" is tested, not eyeballed.** For each group: of the customers within 10 miles of its members, how many are in the same group? Then shuffle the groups among the customers 999 times and see how often chance does as well. Only when 5 or fewer shuffles in 1,000 reach the real figure is a group called gathered.
- **The same test, made to scale.** Notebook 06 builds a table of every customer against every other: fine for 2,000 stores, gigabytes for 20,000. The tool lists only the pairs within 10 miles of each other, which gives exactly the same figures from the same random seed (a test compares them on random points and on the sample).
- **Zip codes from spreadsheets.** Excel drops leading zeros, so Boston's 02134 arrives as 2134. The tool pads 3- and 4-digit codes back, drops ZIP+4 and a stray ".0", and treats anything else as no zip code.
- **One far-off customer would shrink the map.** A mistyped zip code in Alaska would squash every Iowa customer into a dot. Customers far outside where nearly all the others are are left off the map and counted; they still count in the tables.
- **Item 106 closed on the way.** With places available, the label page now shows each customer's zip code, because notebook 06 found that customers who don't fit their label often buy like their neighbours.
- **Two display bugs, both caught before saving.** The first screenshot showed the maps using only two thirds of their frame, because the wide margin used to spot far-off customers was also used to draw. And a test found "10.0 customers" in the zip-area table: reading a table row by row gives the row one number type, so whole numbers came out with decimals.

## Bringing the code up to a shared baseline

- **Why.** Every IntelliDec project now gets code reviews, and a review is only fair if every project is measured the same way. The coding baseline is a short list of rules a tool can check cheaply, applied to new and changed code only. Old code is brought up to it when it is touched for another reason, never in a big rewrite.
- **What runs by itself.**
  - Ruff, a fast Python checker and formatter, on every commit.
  - gitleaks, a secret scanner, on every commit.
  - A check that each notebook being committed was run top to bottom in a fresh kernel.
  - The tests, on every push.
- **What adopting it changed here.** Ruff found 61 things. It fixed 29 small ones by itself (unused imports, import order, a few older forms) and reformatted the files. The other 32 were fixed by hand, because the commit check refuses any file with a finding left, and the formatting commit touches those files anyway.
  - **`zip()` calls:** they now say `strict=True`, so two lists of different lengths raise an error instead of being cut short in silence.
  - **The upload reader:** its two deliberate catch-alls are marked with the reason, so the code review knows they are meant.
  - The tests passed before and after (253), and all six notebooks re-ran cleanly.
- **What it showed about the notebooks.** Notebooks 02 and 04 had been saved after re-running some cells without restarting, so their cells ran 14, 15, 16 ... rather than 1, 2, 3. The saved results were right, but nobody could tell that from the file. The commit check now refuses that.
- **The push check earned its keep on day one.** The first push under the baseline was stopped by one failing test. While running the commit checks, git had rewritten the sample file with Windows line endings (CRLF); git on the PC is set to convert them. The test compared raw bytes ending in a Unix line ending, so it failed although the content was right. A test should check what matters (the header line), not how the file happens to be saved.
- **Where results come from.** Each notebook's first code cell now prints the computer, Python version and date it ran on. This was this project's own suggestion to the Desk (item 69), adopted in docs standard 12.

## Downloads: taking the lists away

- **Why.** A sales manager acts on a list, not a web page: sorting it, adding "called on", splitting it among reps. The pages show the 25 largest customers in each list; the download has every customer.
- **CSV, not Excel.** A CSV opens in Excel, Google Sheets and accounting tools, needs no new package, and is the same format the tool takes in. A native Excel file is a separate item (73).
- **The trap every CSV export must avoid.** Spreadsheets treat a cell that starts with `=`, `+`, `-` or `@` as a formula. The tool echoes customer names from the visitor's file, so a file could carry a "customer" named `=HYPERLINK(...)` that runs when the download is opened. This is CSV (or formula) injection. Every text cell starting with one of those characters gets an apostrophe in front, which spreadsheets show as plain text. Numbers are left alone, so a negative spend change stays a number. A real Iowa store name, `'DA BOOZE BARN`, already starts with an apostrophe; it passes through unchanged.
- **One calculation, two outputs.** Each answer is worked out once by a shared helper, then either drawn as the page or written as the file, so they cannot disagree. The wording for how firmly a customer sits moved from the page template into one function, `firmness()`, which both use.

## The project page

The page on the owner's portfolio is generated, never written by hand. `scripts\build_site.py` takes the saved notebooks, the documents and the front-page text in `site\index.html`, and writes a static folder into the portfolio project. Three things to know:

- **The portfolio has rules every project follows:** a shared back bar, a noindex tag on every page, absolute `/scott/` links, and never writing the portfolio's own front page. The build is tested against each of them.
- **The page shows the notebooks as they were last saved.** Re-run a notebook in PyCharm and save it before building, or the page shows the older results.
- **Numbers on the front page are typed in `site\index.html`.** When a notebook's result changes, that text must be checked by hand.

## Other files in this project

Files kept alongside the standard documents, and what each is for:

| File | What it holds |
|---|---|
| `docs\Project-Brief.md` | Why the tool is built, for whom, and what is in and out of scope (written after the fact, 2026-12-18) |
| `docs\Market-Research.md` | What already exists and why small wholesale distributors were chosen |
| `docs\Technical-Design.md` | How the code is built: the parts, the data, every route and command, the 25 business rules with the test that proves each, and the code review log |
| `docs\Tool-Design.md` | The four questions, the owner's design decisions, the portfolio's publishing rules and the page plan for the tool |
| `data\README.md` | Every dataset: source, licence, how it was checked |
| `notebooks\` | The six analysis notebooks, one per question or step (the standard's own folder name) |
| `baseline\`, `.pre-commit-config.yaml`, `pyproject.toml`, `requirements-dev.txt` | IntelliDec's coding baseline: the automatic checks on commit and push, the Ruff rules, and the development tools (Training-Guide.md, "The automatic checks") |
| `site\` | The portfolio page's front-page text, style sheet and card screenshot |
| `scripts\build_site.py` | Generates the portfolio page (Training-Guide.md says how to run it) |

## Rules for working on this project

One line each, with why. This is the one place they live.

| Rule | Why |
|---|---|
| Models run only on the output of `prepare_features` (Phase 1) or the share tables (Phase 2) | Clustering measures distance; raw amounts and long tails distort it |
| Choose the number of groups from several kinds of evidence, never one | Within-group spread always falls as groups are added |
| Hold label columns out of clustering and use them only as a check afterwards | A held-out label is independent evidence that the groups are real |
| Every notebook runs top to bottom from a clean start, and its text is checked against its output | A notebook that only works in one order, or whose text disagrees with its numbers, cannot be trusted |
| Never let an uploaded file touch disk: read uploads only through `app\uploads.py`, never with FastAPI's `UploadFile` or `request.form()` for files | FastAPI's usual handling writes files over 1 MB to disk, which breaks the promise to visitors |
| Pages after the upload accept only small url-encoded forms | A multipart form could carry a file to disk the same way |
| Never log a file's name, its contents, or a token | Logs are kept and read; the promise says nothing is recorded |
| The token goes in hidden form fields, never in a web address | Addresses are logged |
| Run the tool as one process (no `--workers`) | Held files live in that process's memory |
| Every response gets the noindex and security headers from `ToolApp` in `app\main.py`, which wraps the whole app; don't set them page by page, and don't move them into ordinary middleware | A page added later cannot forget them, and a crash page keeps them too (ordinary middleware runs inside Starlette's last-resort error handler) |
| No scripts in the tool's pages; charts are SVG drawn on the server | The strict Content-Security-Policy, and nothing to break |
| When the promise to visitors changes, change the start page, the Users Manual and Security.md in the same commit | The promise must stay true |
| Never write the portfolio's `index.html` or `styles.css`; the page build writes only `scott\customer-segmentation\` and its screenshot | The portfolio project owns them |
| Typed numbers on the project page (`site\index.html`) are checked by hand against the notebooks whenever a notebook's result changes | The build cannot know a typed number went stale |
| The milestone line and milestones page are never typed: the build reads them from `docs\Site-Milestones.md`; rebuild the page after a milestone changes | The portfolio shows employers the plan, and it must match |
| The sample `data\sample\iowa-sample-sales.csv` ships with the app and is only ever read by it; rebuild it with `scripts\make_sample_sales.py`, never edit it by hand, and re-check the figures in `tests\test_demo.py` if it changes | The demonstration and its tests rely on its exact figures, and its CC BY credit describes how it was made |
| The answer pages use the tested rules in `segmentation\attrition.py` (and the other notebook modules) unchanged; a cut-off changes there, in one place, with the notebook re-run and its test results re-checked | The page's "How sure is this?" figures come from those tests and are only true for those rules |
| Re-run a notebook with a restarted kernel before committing it, and never commit with `--no-verify` except in an emergency | The commit check refuses notebooks that didn't run 1, 2, 3 ... from a fresh kernel, and the code review notes any commit that skipped the checks |
| The code must run on Python 3.13 and 3.14: Ruff's `target-version` is `py313`, the oldest (baseline 15) | With `py314`, Ruff rewrote `except (A, B):` without brackets, which 3.13 can't read (found in Step 40, changed in Step 41) |
| A notebook's first cell prints `RUN_LABEL` from `.env`, never the computer's name; commit a notebook only after it has run | Notebooks are published, and on Windows the computer's name can hold the owner's name (standard 3.14, baseline 7) |
| In templates, format counts read from a table row with `{:,.0f}`, not `{:,}` | `iterrows()` gives each row one type, so whole numbers in a row with decimals come out as 10.0 (found on the map page, Step 40) |
| In templates, never test a pandas value for "empty" with a plain `if`: test a string or a count instead | A missing pandas value (NaN) counts as true in Jinja, so `if value` passes for empty cells (found on the label page, Step 39) |
| `data\raw\iowa*` is never committed | 653 MB, and the processed tables are enough to rebuild everything |
| Name people by role ("the owner"), never by name, in documents | Instructions version 11 |

## For whoever continues the work

- Read Beginning-End-Development-Guide.md section 2 for the six working rules. Every notebook follows them.
- The task list is Enhancements-and-Bugs.md. The plan is Site-Milestones.md.
- Notebooks go in `notebooks\` and follow the pattern: what we are looking for, code, result, how to read it, what it means, what is next and why.

---
IntelliDec LLC
