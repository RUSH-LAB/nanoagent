---
name: reconcile-entries
description: Reconciles two signed integer-cent transaction lists by exact reference, preserving zero-net and one-sided groups. Use when comparing bank and ledger entries.
---

# Reconcile entries

## Job
You are reconciling two transaction lists: the bank list and the ledger list. Each transaction has a reference string and an integer amount in cents, which may be positive or negative. Group transactions by their reference string, treated as exact and case-sensitive: references that differ only by letter case are different groups.

## Grouping
- Create one group for every reference that appears in either list. Keep all such groups, including references whose amounts net to zero and references present on only one side.
- A side is present for a reference if at least one transaction on that side has that reference. Presence is based on entries, not on whether the summed amount is zero.
- For each reference, sum all bank cents to get the bank amount, or use 0 if there are no bank entries. Sum all ledger cents to get the ledger amount, or use 0 if there are no ledger entries.
- The difference is the bank amount minus the ledger amount.
- Ignore any other transaction identifier; the reference is the only grouping key.

## Ordering
Sort references in ascending lexicographic order by Unicode code point. For ASCII references this is ASCII order: hyphen, digits, uppercase letters, underscore, lowercase letters appear from earliest to latest.

## Total
The total is the sum of the absolute values of all per-reference differences. Positive and negative differences must not cancel. Keep all arithmetic in integer cents; do not round.

## Result file
Compute the result yourself from the entries in the message; a shell or Python helps. Write a new UTF-8 JSON file at the destination path the message gives, relative to your working directory, creating any missing parent directories and never overwriting an existing file.

Its shape is one object with exactly two keys:
- `records`: the sorted list of records.
- `total`: the computed total, as an integer.

Each record in `records` has exactly these six keys:
- `bank_cents`
- `bank_present`
- `difference_cents`
- `ledger_cents`
- `ledger_present`
- `reference`


## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "records": [
    {
      "reference": "<reference shared by the grouped entries>",
      "bank_present": <true or false: whether at least one bank entry has this reference>,
      "ledger_present": <true or false: whether at least one ledger entry has this reference>,
      "bank_cents": <a whole number: sum of bank amounts for the reference>,
      "ledger_cents": <a whole number: sum of ledger amounts for the reference>,
      "difference_cents": <a whole number: bank sum minus ledger sum>
    }
  ],
  "total": <a whole number: sum of absolute per-reference differences in cents>
}
```

Its fields:

- `path` (text): The destination path, exactly as the message gives it
- `records` (list): Complete ordered task results
  - `reference` (text): Reference shared by the grouped entries
  - `bank_present` (true or false): Whether at least one bank entry has this reference
  - `ledger_present` (true or false): Whether at least one ledger entry has this reference
  - `bank_cents` (whole number): Sum of bank amounts for the reference
  - `ledger_cents` (whole number): Sum of ledger amounts for the reference
  - `difference_cents` (whole number): Bank sum minus ledger sum
- `total` (whole number): Sum of absolute per-reference differences in cents
