---
name: retrieve-fact
description: Look up one reported figure (revenue, operating income, total assets, segment revenue) in a company's report pages exactly as printed, or say the report does not print it.
---

# Look up a reported figure

Someone asks for one figure from a company's reports: which company, which period, the whole company or one segment, and which line. Find the one line in the report pages they gave you that matches all four, and report it exactly as printed.

## Matching

- **Period.** A fiscal year (FY2025) is the annual report's figure for the full year; a quarter (Q2 of FY2025, FY2025 Q2) is that quarterly report's figure. Never answer a quarter with the year's figure or the year with a quarter's. A quarterly report prints the quarter ("Three months ended") beside the year to date ("Six months ended"); the quarter's figure is the three-month column. Reports also print the prior year beside the current one: take the column headed with the year asked for. Total assets are measured at the end of the year; "total assets for FY2025" and "at the end of FY2025" are the same figure.
- **Scope.** "The company", "whole company", "consolidated" or no scope at all means the consolidated statements. A named segment ("their Frozen Foods business") means that segment's line in the segment note. Never answer one with the other.
- **Line.** Companies name the lines their own way. Revenue is the top line, whether it is called revenue, revenues, total revenues or net sales (a segment note's net sales line for a segment). Operating income is the operating line, whether it is called operating income, operating profit, or income or loss from operations. Total assets is the total assets line. A line that only resembles one of these (income before income taxes, net interest income, a revenue line for one kind of fee) is not it. Do not compute a figure the report does not print, and do not take a neighbouring year, quarter or segment instead.
- **Not printed.** If no line in the pages matches all four, the figure is not reported. A near match is not a match.

## Copying the figure

- Keep every digit and decimal the report prints (`1,402.0` stays `1402.0`, `60,400` stays `60400`). Do not round, rescale or convert currency.
- Drop the thousands separators. A figure in parentheses is negative: `(12.50)` is `-12.50`.
- The unit is the statement's heading: `(in thousands, except per share amounts)` is `USD thousand`, `(in millions, except per share amounts)` is `USD million`, `(in millions of euros)` is `EUR million`.

## Output format

Say briefly where the figure is, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own. For a figure the report prints, two lines: `Value:` with the amount as copied above and `Unit:` with its unit.

```
<answer>
Value: -12.50
Unit: USD million
</answer>
```

When the report does not print it, one line:

```
<answer>
Value: not reported
</answer>
```
