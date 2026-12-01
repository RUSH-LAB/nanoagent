---
name: audit-cash-bridge
description: Audits a proposed annual cash bridge against cited authoritative records. Use it when asked to verify or correct a cash-flow reconciliation.
---

# Audit cash bridge

## Job

You audit a proposed annual cash bridge. The six figures are the opening cash, the operating cash flow, the investing cash flow, the financing cash flow, the foreign-exchange effect, and the closing cash. For each figure, the authoritative records give one exact decimal string and a source identifier.

## Inputs

The case data is provided in your message. It contains the proposed values, the authoritative values, and their supporting source identifiers. All values are exact decimal strings in the stated unit. Use your own tools, such as a shell or Python, for exact arithmetic as you like.

## Comparing Values

Compare every proposed value against the authoritative value for the same figure. A mismatch exists only when the proposed value and the authoritative value are not equal as decimal numbers.

If two strings are decimal-equal but formatted differently, they are not a mismatch. For example, `4` and `4.0` are equal, and `60` and `6E+1` are equal. Use the exact authoritative string when reporting the authoritative side.

## Reporting Mismatches

Report each mismatched figure exactly once, in this bridge order:

- opening cash
- operating cash flow
- investing cash flow
- financing cash flow
- foreign-exchange effect
- closing cash

For each mismatch, give the proposed value exactly as provided, the authoritative value exactly as given by its record, and that record's source identifier.

With no mismatches, the issues list is `[]`.

## Corrected Closing Cash

The corrected closing cash is always the authoritative closing cash value.

## Residual

Compute the proposed residual as the proposed closing cash minus the sum of the proposed opening cash, operating cash flow, investing cash flow, financing cash flow, and foreign-exchange effect. Use exact decimal arithmetic.

Express the residual in plain notation, without exponent notation (write `60`, not `6E+1`). Keep as many decimal places as the most precise of the six proposed figures has, and none when they are all whole numbers; a negative residual starts with `-`, a positive one has no sign.

A zero residual does not excuse any genuine mismatches found during the comparison.

## Status

Set the status to `no_mismatches` if every proposed value is decimal-equal to its authoritative value. Otherwise set it to `mismatches_found`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of no_mismatches, mismatches_found>",
  "issues": [
    {
      "field": "<one of opening_cash, operating, investing, financing, fx_effect, closing_cash>",
      "proposed_value": "<exact proposed decimal string>",
      "authoritative_value": "<exact authoritative decimal string>",
      "source_id": "<supporting authoritative source>"
    }
  ],
  "corrected_closing_cash": "<authoritative closing cash>",
  "proposed_residual": "<proposed closing minus proposed opening and flows>"
}
```

Its fields:

- `status` (one of `no_mismatches`, `mismatches_found`): no_mismatches or mismatches_found
- `issues` (list): Every mismatch once, in bridge field order
  - `field` (one of `opening_cash`, `operating`, `investing`, `financing`, `fx_effect`, `closing_cash`): Mismatched field
  - `proposed_value` (text): Exact proposed decimal string
  - `authoritative_value` (text): Exact authoritative decimal string
  - `source_id` (text): Supporting authoritative source
- `corrected_closing_cash` (text): Authoritative closing cash
- `proposed_residual` (text): Proposed closing minus proposed opening and flows
