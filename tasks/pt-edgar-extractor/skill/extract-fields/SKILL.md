---
name: extract-fields
description: Pull total revenues, net income and total assets out of a 10-K or 10-Q excerpt, as full US dollars, for the latest period.
---

# Extract key figures from a filing

You get the text of a 10-K or 10-Q excerpt. Report three figures:

- **Revenue**: the line `Total revenues`.
- **Net income**: the line `Net income (loss)`.
- **Total assets**: the line `Total assets`.

Ignore every other line (cost of revenues, total liabilities, cash) and the discussion text, even when it quotes numbers.

## Which column

- **10-K**: the fiscal year ended December 31, 2025 (`Fiscal 2025`, `Dec 31, 2025`). Read the column headers of each table: filings put the years in either order.
- **10-Q**: the three-month column of the latest quarter (`3M Sep 2025`), never the nine-month column, and the balance sheet at `Sep 30, 2025`.

## Units and signs

- Each table's header names its unit: `in thousands` means multiply by 1,000, `in millions` by 1,000,000, `in dollars` by 1. Report full US dollars as whole numbers: 4,218,330 in thousands is 4218330000.
- A number in parentheses is negative: `(54,307)` in thousands is -54307000.
- If the excerpt does not contain a figure at all (for example no balance sheet), report `none`. Never guess it and never write 0 for it.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding these three lines, each a whole number of dollars without commas (a minus sign for a negative), or `none`:

```
<answer>
Revenue: 4218330000
Net income: -54307000
Total assets: none
</answer>
```
