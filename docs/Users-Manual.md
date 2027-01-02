# User's Manual — Customer Segmentation for Distributors

What the tool does, how to use each feature, and what to do when something goes wrong. Started 2026-12-19, when the first feature could be used; updated 2026-12-30.

The tool is being built. Today a visitor can upload a sales file, match its columns, get a file check, and all four answers: who is slipping away, who buys alike, who doesn't fit their label, and where each group is. It is not yet online (it runs on the admin's computer); this manual grows with it.

There are two kinds of user:

| Who | What they do | Section |
|---|---|---|
| **Visitors** (a distributor, or an employer trying the tool) | Upload a file and read the results | *For visitors*, below |
| **The admin** (the owner) | Run, configure and deploy the tool | *For the admin*, below; tasks that need code are in Training-Guide.md |

## For visitors

### What the tool does

You upload an export of your sales invoices. The tool reads it, asks you to confirm which column holds what, checks the file for problems, and (when finished) answers four questions about your customers, each with a note on how far the answer can be trusted.

### What happens to your file

- **Nothing is stored.** Your file is held in the server's memory only while you work through the pages, and deleted 30 minutes after you last use it, or straight away when you press **Delete my file now**. It is never written to disk, saved in a database or recorded in logs.
- **Nothing is kept after you leave.** There are no accounts.
- **The connection is encrypted** (once the tool is live at its address), and the site is hidden from search engines.

### Preparing your sales file

- **Format:** a CSV file. In Excel, choose File, Save As, and pick "CSV UTF-8" or "CSV (Comma delimited)". Excel workbooks themselves are not read yet.
- **Layout:** one row per invoice line, with a header row naming the columns, each name used once.
- **Columns:** the customer, the invoice date and the amount are enough to start. A product or category column, an account type column and a zip code column each unlock more answers.
- **Size:** up to 50 MB and 1,000,000 rows. For a larger business, export a shorter date range.
- **History:** about a year or more. The slipping-away answer judges each customer against their own usual rhythm, which needs that much.
- **What is read:** commas, semicolons, tabs and vertical bars between columns; modern (UTF-8) and older Windows text; dates such as 2025-03-31, 03/31/2025 or 31/03/2025; amounts such as 1234.50, $1,234.50, (12.00) for a credit, or 12,50 with a decimal comma.

### Try it with the sample first

No file to hand, or want to see the tool before sharing yours? On the start page, under **Try it with sample data**, press **Try the sample**. The tool loads a sample sales file and carries on exactly as if you had uploaded it: the same column matching, the same check.

The sample is a year (2025) of orders from 300 Iowa liquor stores, one row per store, order day and product group, with the columns **Sold To**, **Inv Date**, **Product Group**, **Ext Price**, **Bottles** and **Zip**. The product group is one of 12 kinds of spirits, so the sample also shows "Who buys alike". It is made from Iowa Liquor Sales, published by the Iowa Department of Revenue under the CC BY 4.0 licence; the credit is shown on every sample page. The check really runs on it, so what you see (300 customers, a total of 45,678,561.96, a note about 263 credits) is what the sample holds.

Nothing of yours is involved. **Close the sample** ends it; otherwise it is closed 30 minutes after you last use it.

### Step 1: upload

On the start page, under **Upload your sales file**, choose your CSV and press **Upload and continue**.

### Step 2: match the columns

The tool shows every column in your file and guesses which one is the customer, the date, the amount, and (if present) the product, the account type and the zip code. It guesses from the column's name and from what is in it: dates must read as dates, amounts as money, zip codes as five digits. Under each guess it says why.

Check each one, change any that are wrong, and choose **Not in my file** for an optional one you don't have. The first five rows of your file are shown underneath to help. Then press **Check the file**.

### Step 3: the file check

The check page shows how many lines could be used, how many customers there are, the dates covered and the total amount, and then a list of what it found, each marked:

- **Fine:** checked and nothing wrong.
- **Note:** worth knowing, not a problem (for example credits and returns).
- **Look at this:** something that could make the answers wrong.

What it looks for, and why:

| Check | Why it matters |
|---|---|
| Lines that are exact repeats of another line | An export that ran twice doubles part of the year without changing anything else. The project found exactly this in the state of Iowa's published sales file |
| Lines with no customer, or a date or amount that can't be read | They are left out of every answer |
| Negative amounts | Usually credits or returns; they are kept, so totals are net |
| Dates after today | Usually a wrong date format |
| Months with far more or far fewer lines than usual, and months with none | What a repeated or partial export looks like; a seasonal business may see this for real |
| A first or last month only partly covered | Those months look low on the chart |
| Less than about a year of history, or fewer than 30 customers | The answers need both to mean anything |

A bar chart shows the invoice lines in each month. Bars should be roughly even unless the business is seasonal.

### Step 4: who is slipping away

At the bottom of the check page, under **The answers**, press **Who is slipping away?**. The page judges every customer **as of the last date in your file**, not today, so an export from last year still gives a fair answer.

Each customer is compared with their own usual gap between orders (the middle value of all their gaps), so a customer who orders monthly is not called late after two weeks:

| Status | What it means | What to do |
|---|---|---|
| **On rhythm** | No more than two of their usual gaps since the last order | Nothing |
| **Overdue** | More than two, up to four | Worth a call |
| **Gone quiet** | More than four | Probably lost; find out why |
| **Too new to judge** | Fewer than six order days in the file | Nothing yet |
| **Buying less** | On rhythm, but the latest 13 weeks are 30% or more below the 13 before, after allowing for how all customers moved | Worth a look; check for a seasonal reason first |

How to read it:
- **The table at the top** counts the customers in each status and their spend over the last 12 months, so you can see how much business sits in each.
- **Read this first** appears when the answer is weaker than usual: a file ending in the holiday weeks, under two years of history (seasons can look like slipping), under 182 days (buying less is left out), fewer than 30 customers who can be judged, or customers who only have returns.
- **The three lists** (overdue, buying less, gone quiet) show the 25 largest customers in each, by spend over the last 12 months, with the last order, the usual gap, the days since, and for buying less the spend change.
- **How sure is this?** gives what the same rules did when they were tested on Iowa's liquor stores. Your customers are not those stores, so take it as a guide.

Amounts are net of credits. A day with only returns does not count as an order. Customers whose earlier 13 weeks were under a tenth of the typical customer's are left out of "buying less", because small accounts swing for no reason; the page says what that amount was.

**Back to the file check** returns to the previous page without uploading again.

### Step 5: who buys alike

This answer needs a **product** column: product groups or categories work best (an item class, a department), single items less well. If you chose none on the match page, the **Who buys alike?** button is greyed out; go back and choose one.

The page groups customers by the **make-up** of what they buy, not how much. Each customer's spend becomes shares that add up to 100%, so a store spending 2,000 a month and one spending 200,000 land together if they buy the same mix.

How to read it:
- **The table at the top** lists the groups with their customers, share of all spend, and typical (median) spend.
- **Who is left out:** customers with fewer than 6 order days, or total spend under 7.5% of the typical customer's. A mix worked out from a handful of orders is noise. The page says how many and what share of spend.
- **What sets each group apart** shows each group's average mix next to the average customer's. **Bold** marks a lean: at least 1.3 times the average share and 5 points above it. A group is named from its leans ("Leans to Tequila and Brandy"), or "Broad-range buyers" if it has none.
- **The group lists** show the 25 largest customers in each, how firmly each sits (**Firmly**, **Leans this way**, or **Could go either way** when it is about as close to a second group), and that second group.
- **How sure is this?** shows how the number of groups was chosen (the evidence for 2 to 6 groups, with the chosen one marked, and each grouping's smallest group), how often a second method agrees, and how many customers could go either way. A grouping whose smallest group holds under 2% of the customers (or under 5) is never chosen: one or two customers on their own are outliers, not a group.
- **On the sample**, the page shows three groups of 133, 103 and 42 stores, and warns that the grouping isn't stable: 300 stores are too few to be sure.

If the product column has more than 12 values, the 11 with the most spend are kept and the rest are counted together as "Everything else"; the page says so.

### Step 6: who doesn't fit their label

This answer needs a **product** column (it uses the groups from Step 5) and a column with **your own label** for each customer: an account type, customer type, channel or segment. If either is missing, the **Who doesn't fit their label?** button is greyed out; choose them on the match page.

It sets each customer's label against the group they buy like. Most customers with the same label buy alike; the ones who don't are worth a look, because they are being treated as one kind of business and buy like another.

How to read it:
- **The table at the top** counts the grouped customers four ways: **Does not fit its label** (in another group, and firmly inside it), **Does not fit, but on a border** (in another group, but about as close to a second one), **Fits its label**, and **Not judged**. Customers with no label on any line are counted as **No label**.
- **Each label and the group typical of it** shows, for every label, how many grouped customers carry it, the group most of them are in, and the share. A label is **checked** only when at least **10** grouped customers carry it and at least **80%** of them are in one group. A label whose customers are spread across groups (a liquor store can buy any way) says nothing about how a customer with it should buy, so its customers are not judged.
- **The two lists** show the 25 largest customers that don't fit, firm ones first, with their label, the group they buy like, the group typical of their label, and how firmly they sit. The download has them all.
- **The tool never says which is right.** A customer who doesn't fit may be a business that really is different, or its label may be out of date. Either is worth knowing.
- **If a customer's label changes during the file,** the label on their latest line is used, and the page says how many changed.
- **If the file has a zip code column,** each customer's zip code is shown beside them, because a customer that doesn't fit its label often buys like the customers around it (Step 7 shows where each group is).
- **On the sample**, the labels are store types guessed from the stores' names (public data has no account type), and the page says so. Three types are checked: convenience stores, grocery stores and big-box stores. 18 stores firmly don't fit their type and 8 more don't but sit on a border; 152 fit; 100 aren't judged.

### Step 7: where each group is

This answer needs a **product** column (it maps the groups from Step 5) and a **zip code** column (US 5-digit codes; ZIP+4 is fine, and codes that lost their leading zero in a spreadsheet, like 2134 for 02134, are put right). If either is missing, the **Where is each group?** button is greyed out.

Each customer is placed at the **centre of their zip code**, from a public Census Bureau file that ships with the tool. **No address is sent anywhere to be looked up.** Outside cities a zip code covers about 70 square miles, so a customer can be about 5 miles from where the map puts them: good for towns and territories, not for streets. If a customer's zip code changes during the file, the latest is used.

How to read it:
- **The count at the top** says how many grouped customers were placed, and how many weren't: no zip code, or a code that isn't a US zip code area (a post office box, a mistype, or an address abroad).
- **One map per group.** The group's customers are in colour, everyone else pale, one circle per zip code (bigger where more customers share it). There is no map underneath; your customers trace your region. Hover over a circle for its zip code. The maps can't be zoomed, because the page runs no scripts. A customer far from all the others (often a mistyped zip code) is left off the map so the rest stay readable; the page says how many.
- **Is each group gathered in places?** For each group, of the customers within 10 miles of its members, the share in the same group, against the same figure with the groups shuffled 999 times among the customers. A group is called **gathered in particular places** only when no more than 5 shuffles in 1,000 reach its real figure. If the file has a label column, a second figure shuffles only among customers with the same label: a group still gathered then isn't just following where that kind of business is found.
- **By zip area.** A zip area is the first three digits of the zip code, a region of a few counties, standing in for a sales territory. Each row gives customers, 12-month spend, the mix of groups, and the customers **at risk** (overdue or gone quiet on Step 4) with their spend. The 15 areas with the most spend are shown; the download has every customer with their zip area, so you can build your own territories in a spreadsheet.
- **On the sample**, 276 of the 278 grouped stores are placed. One group, the tequila-and-brandy buyers, is gathered in particular places (32% of their neighbours are in the same group, against 14% by chance), and the store type doesn't explain it; the other two groups are not. That mirrors the full Iowa test.

### Downloading a list

Each answer page has a **Download** button under its top table:
- **Who is slipping away:** "Download all N customers". It gives every customer judged, not just the 25 largest the page shows.
- **Who buys alike:** "Download all N grouped customers".
- **Who doesn't fit their label:** "Download all N checked customers".
- **Where each group is:** "Download all N customers with their places".

The file is a CSV, which opens in Excel, Google Sheets or most accounting tools. It is made when you press the button, sent straight to your browser, and not kept on the server.

| File | One row per | Columns |
|---|---|---|
| `slipping-away-…-YYYY-MM-DD.csv` (the date the file was judged as of) | Customer, largest spend first | Customer, Status, Buying less (Yes/No), Last order, Order days, Usual gap (days), Days since last order, Usual gaps since last order, Spend in the last 12 months, Spend in the earlier and latest 13 weeks, Spend change after the market (%) |
| `who-buys-alike-….csv` | Grouped customer, by group (largest first), then spend | Customer, Group, How firmly, Border margin, Next nearest group, Spend, and each product group's share of the customer's spend (%) |
| `where-each-group-is-….csv` | Customer judged on Step 4, largest spend first | Customer, Zip code, Zip area, Placed (by zip code, no zip code, or not a US zip code area), Latitude, Longitude, Group (or Not grouped), Slipping-away status, Spend in the last 12 months |
| `label-check-….csv` | Grouped customer: those that don't fit first, then those on a border, those that fit, not judged and no label; largest spend first within each | Customer, Zip code (when the file has one), Label, Verdict, Group, Group typical of the label, How firmly, Border margin, Next nearest group, Spend |

**Tips:**
- Filter the Status, Group or Verdict column to get one list; add your own columns (who called, when) next to them.
- The figures are the same ones the page shows. A test checks that the two always agree.
- **A customer name that starts with `=`, `+`, `-` or `@` shows with an apostrophe in front** ("'=SUM…"). That is deliberate: spreadsheets would otherwise treat the name as a formula, which a malicious file could use to run something on your computer. The apostrophe makes it plain text.

### Deleting your file

**Delete my file now** is on every page after the upload. It removes the file from the server's memory at once, and the next page confirms it. If you don't press it, the file is deleted 30 minutes after you last used it.

### When something goes wrong

| Message | What it means | What to do |
|---|---|---|
| "This looks like an Excel file" | The file is a workbook, not a CSV | Save it from Excel as CSV and upload that |
| "This does not look like a text (CSV) file" | The file is some other kind of file | Check you chose the export, not another file |
| "The file is empty" | The file has no content | Export again |
| "The file could not be read as a table" | The rows don't line up with the header row | Open the file in Excel to check it has one header row and the same columns on every row, then save it again as CSV |
| "The file needs a header row and at least one row of data in two or more columns" | Only a header, or only one column | Check the export settings |
| "Two or more columns have the same name" | The header repeats a name | Rename one of them and upload again |
| "The file is larger than 50 MB" or "more than 1,000,000 rows" | The file is over the tool's limits | Export a shorter date range |
| "No file was chosen" | The form was sent without a file | Choose a file before pressing the button |
| "Choose the column that holds the …" | A needed column was left unchosen | Pick it on the matching page |
| "… is chosen for more than one thing" | One column was picked twice | Each column can be used once |
| "Your file is no longer held" | 30 minutes passed, the file was deleted, or the tool restarted | Upload it again |
| "The tool is busy" | Many files are being held at once | Try again in a few minutes. The sample still works while the tool is busy |
| "There are no groups to download" | The buy-alike page found too few customers or a single product group, so there was nothing to group | See the page's "Read this first" for the reason |
| "Checking customers against their labels needs a column with your own label" | No label column was chosen | Go back to the match page and choose the column with your account types, then check the file again |
| "There are no groups to check labels against" | The buy-alike step found no groups (too few customers, or one product group) | The reason follows the message; see Step 5 |
| "No label has a typical group" on the label page | No label has 10 grouped customers with 80% in one group | Your label column may describe something else (a region, a sales rep); try another column, or read it as "your labels don't predict buying" |
| "Putting customers on a map needs a zip code column" | No zip code column was chosen | Go back to the match page and choose it, then check the file again |
| "None of the zip codes in the chosen column is a US zip code area" | The column holds something else, or addresses outside the US | Check the column; the map works for US 5-digit zip codes only |
| "The map's zip code data is not available right now" | The Census file wasn't installed with the tool | The other answers still work; the admin should check the file (below) |
| "Grouping customers by what they buy needs a product or product group column" | No product column was chosen | Go back to the match page and choose one, then check the file again |
| "Too few customers to group" or "Only one product group" on the buy-alike page | Fewer than 30 customers have enough history, or the product column holds one value | Use a longer export, or a column with several product groups |
| "No line in the file has a readable customer, date and amount" on the slipping-away page | The columns chosen hold no usable values | Go back to the file check: it shows what could not be read, and the match page lets you change the columns |
| "The sample file is not available right now" or "could not be read" | The sample was not installed with the tool, or is damaged | Upload your own file; the admin should check the sample (below) |

In every case, nothing from your file is kept.

## For the admin

The tool has no admin pages: nothing is stored, so there is nothing to manage from a browser. Everything the admin does (running it on the PC, changing its limits, deploying it) needs a terminal or Coolify and is in **Training-Guide.md**, *Run the web tool on this PC*. Its settings are:

| Setting | Default | What it changes |
|---|---|---|
| `MAX_UPLOAD_MB` | 50 | The largest file accepted |
| `MAX_ROWS` | 1000000 | The most rows accepted |
| `HOLD_MINUTES` | 30 | How long an unused file stays in memory |
| `MAX_HELD_MB` | 300 | All visitors' files held at once; beyond it, new uploads are asked to wait |

**If "Try the sample" is missing or reports a problem:** the sample file `data\sample\iowa-sample-sales.csv` was not shipped with the app or is damaged. How to rebuild it and check it is in **Training-Guide.md**, *Run the web tool on this PC*.

**If "Where is each group?" says the zip code data is not available:** the Census file `data\raw\2025_Gaz_zcta_national.zip` was not shipped with the app or is damaged. It is in the repository; copy it back from a fresh clone (its size and checksum are in `data\README.md`) and restart the app. The other answers keep working meanwhile.

---
IntelliDec LLC
