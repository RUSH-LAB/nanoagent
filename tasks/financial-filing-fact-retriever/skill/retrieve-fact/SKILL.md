---
name: retrieve-fact
description: Retrieves an exact financial fact from a closed synthetic filing corpus by matching company, period, scope, and metric. Use when asked to look up a reported value.
---

# Retrieve fact

## Objective

Find the single financial fact in the closed synthetic filing corpus that exactly matches the requested company, period, scope, and metric. The corpus is complete: it contains only the records provided to you for this case.

## Matching rules

- Compare all four key parts exactly: company, period, scope, and metric.
- Comparisons are case-sensitive and character-for-character. Preserve spaces, punctuation, and special characters.
- The period is the exact fiscal-period label printed on the record, not an implied date range. For a balance-sheet item labeled with a fiscal year, use that fiscal-year label even though the item is measured at year-end.
- The scope is the exact scope label, such as a consolidation level or a named segment. Do not treat a segment record as matching a consolidated request, or vice versa.

## Working the answer out

- Use the case data in your message. You may use a shell, Python, or any available tools to inspect, search, or sort the records.
- Locate the one record whose company, period, scope, and metric all equal the requested values.
- Do not calculate, convert units, round, restate, or substitute a different company, period, scope, or metric. A near match is not a match.

## If the exact record exists

- Report found.
- Copy the value exactly as printed: preserve the sign, all leading/trailing zeros, the decimal point, and the decimal formatting.
- Copy the unit exactly as printed. Do not convert or reword it.
- Copy the source identifier exactly as printed on that record.

## If no exact record exists

- If no record in the complete corpus has the exact four-part key, report not_available and return empty strings for the value, unit, and source identifier.
- Use not_available only when the exact key is absent; do not use it when a near match exists.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of found, not_available>",
  "value": "<exact decimal string printed in the source, or empty when not_available>",
  "unit": "<exact unit printed in the source, or empty when not_available>",
  "source_id": "<supporting source identifier, or empty when not_available>"
}
```

Its fields:

- `status` (one of `found`, `not_available`): found when the exact fact exists; otherwise not_available
- `value` (text): Exact decimal string printed in the source, or empty when not_available
- `unit` (text): Exact unit printed in the source, or empty when not_available
- `source_id` (text): Supporting source identifier, or empty when not_available
