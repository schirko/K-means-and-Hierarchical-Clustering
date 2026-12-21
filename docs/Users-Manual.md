# User's Manual — Customer Segmentation for Distributors

What the tool does, how to use each feature, and what to do when something goes wrong. Started 2026-12-19, when the first feature could be used.

The tool is being built. Today it does one thing: it checks that a sales file can be read. The four answers (customers who buy alike, who are slipping away, who don't fit their account type, and where each group is) are added one at a time, and this manual grows with them.

## What the tool does

A distributor uploads an export of their sales invoices. The tool reads it and, when finished, will answer four questions about the customers in it, each with a note on how far the answer can be trusted.

## What happens to your file

- **Nothing is stored.** The file is read into the server's memory, used to make the page you see, and discarded. It is never written to disk, saved in a database or recorded in logs.
- **Nothing is kept after you leave.** There are no accounts.
- **The connection is encrypted** (once the tool is live at its address), and the site is hidden from search engines.

## Preparing your sales file

- **Format:** a CSV file. In Excel, choose File, Save As, and pick "CSV UTF-8" or "CSV (Comma delimited)". Excel workbooks themselves are not read yet.
- **Layout:** one row per invoice line, with a header row naming the columns.
- **Columns:** the customer, the invoice date and the amount are enough to start. A product or category column, an account type column and a zip code column each unlock more answers.
- **Size:** up to 50 MB and 1,000,000 rows. For a larger business, export a shorter date range.
- **Separators and text:** commas, semicolons, tabs and vertical bars are recognised, and both modern (UTF-8) and older Windows text encodings are read.

## Checking a file

1. Open the tool's start page.
2. Under **Check your file**, choose your CSV file and press **Check the file**.
3. The tool shows the file's size, its number of rows and columns, the separator and text encoding it found, and the name of every column.

If those look right, your file is ready for the answers as they arrive.

## When something goes wrong

| Message | What it means | What to do |
|---|---|---|
| "This looks like an Excel file" | The file is a workbook, not a CSV | Save it from Excel as CSV and upload that |
| "This does not look like a text (CSV) file" | The file is some other kind of file | Check you chose the export, not another file |
| "The file is empty" | The file has no content | Export again |
| "The file could not be read as a table" | The rows don't line up with the header row | Open the file in Excel to check it has one header row and the same columns on every row, then save it again as CSV |
| "The file needs a header row and at least one row of data in two or more columns" | Only a header, or only one column | Check the export settings |
| "The file is larger than 50 MB" or "more than 1,000,000 rows" | The file is over the tool's limits | Export a shorter date range |
| "No file was chosen" | The form was sent without a file | Choose a file before pressing the button |

In every case, nothing from your file is kept.

---
IntelliDec LLC
