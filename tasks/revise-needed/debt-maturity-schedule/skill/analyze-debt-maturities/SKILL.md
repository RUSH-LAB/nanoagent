---
name: analyze-debt-maturities
description: Prepare a debt maturity schedule from filing extracts for the entity, obligation and period requested.
---

# Prepare a debt maturity schedule

Identify the reporting date, obligation, entity and units in the filing.
Use only the periods requested. A lease payment schedule can cover the
same years as a note maturity schedule. Check which obligation the
analyst named. Avoid adding a subtotal to its underlying rows.

## Output format

For a request for annual amounts and their combined total, end the reply
with <answer> and </answer> on separate lines. Between them, give one
line per requested fiscal year in chronological order, then the total.
Use `FY2025: 1234` as the annual line format and `Total: 5678` as the
total line format. Use the requested units. For whole amounts, use digits
without a currency symbol; thousands separators are optional.

When the analyst supplies labels, use those labels in the requested order.
Inside the answer block, write one line per label as `Label: value`.
Use the requested units and preserve the sign of changes and adjustments.
For these whole-number amounts, thousands separators and a leading plus
on positive values are optional. A dash in a filing amount means zero.

Give a year as four digits. If the filing cannot establish an exact amount for the requested period, write `not disclosed` for that value.
