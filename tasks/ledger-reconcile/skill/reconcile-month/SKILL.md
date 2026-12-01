---
name: reconcile-month
description: Reconciles one month of bank statement lines to ledger entries, matching each bank line to the book entries it pays. Use it when asked to match a business's bank transactions to its books.
---

# Reconcile month

## Job

Reconcile a small business's bank statement for one month against its books. For each bank line, decide which book entry or entries it pays, and identify any bank line or book entry with no counterpart.

## Input

The message contains the bank statement and the books in plain English. The bank statement is a list of dated lines with an amount, a descriptor (merchant name, abbreviation, processor, check number, or payout marker). The books are dated entries with an amount, a vendor or customer, a memo, and sometimes a payment method (card processor, check number, or deposit marker).

You may use a shell or Python to help with calculations.

## Matching rules

Match each bank line to book entries from the same vendor or customer. Read the descriptor's merchant name, abbreviation, or processor against the entry's vendor and memo.

Do not match on amount and date alone; several entries can share both.

A bank line's date must be 0 to 3 days after each entry it pays. Its amount must equal the sum of the entry amounts it pays.

- A payout line pays book entries recorded as paid by card with that same processor. For each such entry, subtract the processor's fee before summing: the fee is a percentage of the payment, rounded half up to the nearest cent, plus a fixed part.
- A mobile deposit line pays a customer's check recorded as deposited.
- A check-number line pays the book entry with that exact check number.

Every case has exactly one bank line that pays two entries; every other matched bank line pays one entry.

## Unmatched items

If a bank line has no corresponding book entry, leave it unmatched. If a book entry has no corresponding bank line, leave it unmatched. Put bank lines with no book counterpart in the unmatched bank list and book entries with no bank counterpart in the unmatched books list.

## Files to write

Write `answer.json` in the current working directory.

Also write the saved reconciliation JSON file. Its path is formed as `<plugin>/<run>/case-<case>.json`, where `<plugin>` is the plugin identifier, `<run>` is the run identifier from the case data, and `<case>` is the case number. Create directories as needed.

The saved reconciliation file must contain exactly these keys:

- `case`: the case number
- `case_sha256`: the SHA-256 hash of the case data
- `format`: the format version as a whole number
- `generator`: the generator version as a whole number
- `plugin`: the plugin identifier
- `run`: the run identifier
- `saved_at`: an ISO 8601 timestamp for when it was saved
- `matches`: an array of objects, each with a `bank` identifier and an `entries` array of identifiers
- `unmatched_bank`: an array of bank line identifiers that were left unmatched
- `unmatched_books`: an array of book entry identifiers that were left unmatched

Use every bank line and book entry exactly once across the matches and unmatched lists. The saved file's path is relative to your working directory.

## Constraints

Keep your replies, including thinking, within 2,048 tokens; a cut-off reply ends the task with zero credit. Every case can be answered; say nothing about declining.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "case": <a whole number: the case number>,
  "receipt": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "digest": "<sHA-256 of the saved reconciliation>",
  "matched": <a whole number: how many bank lines it matches to book entries>,
  "unmatched_bank": <a whole number: how many bank lines it leaves unmatched>,
  "unmatched_books": <a whole number: how many book entries it leaves unmatched>
}
```

Its fields:

- `case` (whole number): The case number
- `receipt` (text): The saved reconciliation's file, relative to your working directory
- `digest` (text): SHA-256 of the saved reconciliation
- `matched` (whole number): How many bank lines it matches to book entries
- `unmatched_bank` (whole number): How many bank lines it leaves unmatched
- `unmatched_books` (whole number): How many book entries it leaves unmatched
