---
name: audit-manifest
description: Audit an import shipment's manifest against the tariff schedule and trade measures, flag every violation and work out the duty owed.
---

# Audit a shipment manifest

You have the shipment's manifest (one row per line: category, material, declared HS code, declared value, net weight, origin, import licence number if any), the tariff schedule (for each category and material: the right HS code, the duty rate in percent and the minimum believable value in USD per kg) and the notice of trade measures in force (which categories need a licence, which origins are prohibited, the additional duties by origin and the de minimis threshold). A line's rule is the schedule row with the same category and material.

## Violations

Check all four on every line, prohibited lines included. A line may have several, or none.

- **wrong HS code**: the declared HS code is not the rule's HS code.
- **missing licence**: the line's category needs an import licence and the line has no licence number.
- **undervalued**: the declared value is below the line's minimum value, which is the rule's minimum value per kg times the net weight, rounded half up to a cent. A declared value exactly at the minimum is fine.
- **embargoed origin**: the line originates in a prohibited country.

## Duty

- A line from a prohibited origin is refused: it pays no duty.
- Every other line pays duty, flagged or not: the assessed value times the rate, rounded half up to a cent, line by line.
  - The rate is the duty rate of the rule's HS code (never the declared code's) plus the origin's additional percentage points, if the notice lists any for it.
  - The assessed value is the line's minimum value when the line is undervalued, otherwise its declared value.
- The total duty is the sum of the lines' duties. But when the declared values of the lines that are not refused add up to the de minimis threshold or less, the total duty is 0.00.

## Output format

End your reply with `<answer>` on a line of its own, then one line for each flagged line, in manifest order, then the total, then `</answer>` on a line of its own:

```
<line>: <violation>, <violation>
Total duty: <amount>
```

`<line>` is the line's value in the manifest's `Line` column, as written there (such as `L4`). Write the violations in this order: `wrong HS code`, `missing licence`, `undervalued`, `embargoed origin`. Leave out lines with no violation. The amount is in USD with two decimals and no thousands separator, e.g. `Total duty: 1234.56`.
