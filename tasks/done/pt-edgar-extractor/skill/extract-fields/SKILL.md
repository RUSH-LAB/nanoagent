---
name: extract-fields
description: Pull total revenue, net income and total assets out of the financial statements of a 10-K or 10-Q, as full US dollars, for the latest period.
---

# Extract key figures from a filing

You get financial statement pages of a 10-K or 10-Q, copied from the filing as text. Report three figures, each read from its statement:

- **Revenue**, from the statement of operations (also called the income statement or statement of income): its total revenue line, such as `Total revenues`, `Total revenue`, `Revenues`, `Revenue` or `Net sales`. When the statement lists revenue lines and then their total, take the total, never one of the lines above it.
- **Net income**, from the same statement: the net income or net loss line. When the statement splits it into the part attributable to noncontrolling interests and the part attributable to the company, take the company's part (such as `Net income attributable to Example Corp.`), never the figure including noncontrolling interests.
- **Total assets**, from the balance sheet: the `Total assets` line.

Ignore every other statement and line, including the statement of comprehensive income, per-share amounts and the notes.

## Which column

Read each statement's column headers: filings put the periods in either order, oldest first or latest first.

- **10-K**: the latest fiscal year the statements show, and the balance sheet at that year's end.
- **10-Q**: the three-month column of the latest quarter (`Three Months Ended`), never the year-to-date column (`Six Months Ended`, `Nine Months Ended`), and the balance sheet at that quarter's end, never the prior year-end.

## Units and signs

- Each statement's header names its unit: `in thousands` means multiply by 1,000, `in millions` by 1,000,000; with no unit the figures are dollars. Report full US dollars as whole numbers: 4,218,330 in thousands is 4218330000.
- A number in parentheses is negative: `(54,307)` in thousands is -54307000.
- If the pages do not include a statement at all (for example no balance sheet), report `none` for its figure. Never guess it and never write 0 for it.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding these three lines, each a whole number of dollars without commas (a minus sign for a negative), or `none`:

```
<answer>
Revenue: 4218330000
Net income: -54307000
Total assets: none
</answer>
```
