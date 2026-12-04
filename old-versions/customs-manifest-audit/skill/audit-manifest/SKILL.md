---
name: audit-manifest
description: Audits every line of a shipment manifest and computes the duty actually owed. Use it when asked to flag violations and determine the real duty due.
---

# Audit manifest

## Job

You are given a shipment manifest and a rule table. Each line’s rule is the rule with the same category and material. Identify all violations, compute the total duty owed in cents, write an audit file, and report the audit in your answer.

You may use a shell or Python for arithmetic.

## Units and rounding

- Money is in cents; the final duty is a whole number of cents.
- Duty rates and origin surcharges are in basis points.
- Minimum values are in cents.
- The rule’s floor value is per kilogram. Convert the line’s weight to kilograms before multiplying.
- Round monetary amounts half up to a cent. For duty, round each line’s duty half up to a cent.

## Violations

Check every line, including embargoed lines, against all four rules. A line may have several violations or none.

- `WRONG_HS`: the line’s declared HS code is not the correct HS code for its rule.
- `MISSING_LICENSE`: the line’s category is one that requires a license and the line has no license.
- `UNDERVALUED`: the line’s declared value in cents is strictly below its minimum value in cents. The minimum value is the rule’s floor per kilogram times the line’s weight in kilograms, rounded half up to a cent. Equal is not undervalued.
- `EMBARGOED_ORIGIN`: the line’s origin is in the embargoed origins list.

## Duty calculation

Include a duty calculation for every line whose origin is not embargoed, whether that line is flagged or clean. Exclude embargoed lines entirely.

For each included line:

- Use the correct HS code from the line’s rule, never the line’s declared HS code.
- Use the line’s minimum value as the assessed value when the line is undervalued; otherwise use its declared value.
- The total rate is the rule’s duty rate plus the origin’s surcharge, both in basis points; if the origin has no surcharge, use 0 for it.
- Line duty = assessed value in cents × total rate in basis points ÷ 10,000, rounded half up to a cent.

Add the per-line duties. If the sum of the included lines’ declared values is at or below the exemption threshold, the total duty is 0 cents; otherwise it is the sum.

## Audit file

Write an audit file at `audits/<seed>.json`, where `<seed>` is the case number from the task. This path is relative to your working directory.

The JSON object has exactly three keys:

- `seed`: the case number.
- `findings`: one object for each flagged line; clean lines are omitted.
  - `line_id`: the flagged line’s identifier.
  - `violations`: every violation on that line, using the violation identifiers above, sorted A to Z.
- `total_duty_cents`: the total duty in cents.

List the findings sorted by line identifier, A to Z. The answer below repeats the seed, the file's path, the same findings in the same order and the same total.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "seed": <a whole number: the case number, 1 to 100000>,
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "findings": [
    {
      "line_id": "<the flagged line>",
      "violations": [
        "<one of WRONG_HS, MISSING_LICENSE, UNDERVALUED, EMBARGOED_ORIGIN>"
      ]
    }
  ],
  "total_duty_cents": <a whole number: the shipment's total duty, in cents>
}
```

Its fields:

- `seed` (whole number): The case number, 1 to 100000
- `path` (text): The audit file's path, relative to your working directory
- `findings` (list): One finding per flagged line; clean lines are left out
  - `line_id` (text): The flagged line
  - `violations` (list): Every violation on that line
- `total_duty_cents` (whole number): The shipment's total duty, in cents

List `findings` sorted by `line_id`, A to Z (plain character order, as Python's sorted() gives), and each finding's `violations` sorted A to Z the same way.
