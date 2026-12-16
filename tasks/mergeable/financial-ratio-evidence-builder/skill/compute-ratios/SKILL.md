---
name: compute-ratios
description: Compute a company's current ratio or return on assets for a fiscal year from its financial statements, minding each statement's units.
---

# Current ratio and return on assets from financial statements

The person gives a company's financial statements (a balance sheet, often an income statement too, for example exported from an annual report to CSV) and asks for the current ratio or the return on assets for one or more fiscal years.

## Reading the statements

- Each statement states its unit, such as "(In thousands of U.S. dollars)" or "(Amounts in SEK millions)". Statements in the same file can use different units: convert every amount to plain currency units (× 1,000 for thousands, × 1,000,000 for millions) before combining amounts from different statements.
- An amount in parentheses is negative: `(1,250)` is −1,250. Commas are thousands separators.
- A fiscal year is named by the calendar year in which it ends: a year ending 30 June 2024 is fiscal 2024. A balance-sheet column is the position at the end of that fiscal year; an income-statement column covers the whole year.
- Use the lines `Total current assets`, `Total current liabilities` and `Total assets` from the balance sheet, and from the income statement the consolidated `Net income` line (`Net income (loss)` or `Net loss` in some statements), which includes any non-controlling interests, not a line of net income attributable to one group of owners.

## The ratios

- **Current ratio** for fiscal year Y = total current assets at the end of Y ÷ total current liabilities at the end of Y. Never total liabilities.
- **Return on assets** for fiscal year Y = net income for Y ÷ the average of total assets at the end of Y−1 and at the end of Y, × 100. It needs the balance sheet at the end of the previous year as well; the end of Y alone is not enough.

If an amount a ratio needs is not in the statements (say, total assets at the end of the year before the earliest balance sheet), or the amounts it needs are in different currencies, the ratio has missing data: do not estimate it. If the denominator (current liabilities, or the average total assets) is zero or negative, the ratio is undefined. A net loss is fine: the return on assets is then negative.

Compute with the exact amounts and round only the final result to two decimal places, halves away from zero (2.345 becomes 2.35, −1.005 becomes −1.01).

## Output format

End your reply with `<answer>`, then one line per ratio asked for, in the order the person asked, then `</answer>`, each on a line of its own.

Each line is `Current ratio FY` or `Return on assets FY`, the four-digit fiscal year, `: ` and the result: for a current ratio the number with exactly two decimals (`Current ratio FY2021: 2.35`), for a return on assets the number with exactly two decimals followed by `%` (`Return on assets FY2021: -1.01%`), or `missing data` or `undefined` instead of the number when that is the case (`Return on assets FY2020: missing data`).
