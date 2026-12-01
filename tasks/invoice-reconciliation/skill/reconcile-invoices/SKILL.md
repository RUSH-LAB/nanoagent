---
name: reconcile-invoices
description: Reconciles a batch of invoices and payments to cent balances, saves a report file. Use whenever given invoice and payment records to balance.
---

# Reconcile invoices

## Objective
For each invoice in a batch, compute its balance in integer cents: its charge minus the sum of its signed payments. Save a report file that lists every invoice's balance, named after the SHA-256 digest of its own bytes.

## Input
Your message gives the batch's name, its invoices (each with an id and a charge in cents) and its payments (each for one invoice, with a signed amount in cents: positive for a payment, negative for a refund).

## Computation rules
- For each invoice, balance = charge - the sum of all signed payment amounts for that invoice.
- Negative balances (overpayments) are valid and are recorded as negative whole numbers.
- Use whole cents throughout, never floating-point dollars.
- Include every invoice exactly once, even a fully paid one; never add, drop or duplicate an invoice id.

## Report file
The report is a JSON object with exactly two keys:
- `batch`: the batch's name, as text.
- `balances`: a list with one object per invoice, each with exactly the keys `invoice_id` (text, exactly as given) and `balance_cents` (a whole number), sorted by `invoice_id` as text, A to Z.

Write its bytes in this one canonical form, so the digest is fixed:
- keys sorted alphabetically at every level;
- no spaces at all: items separated by `,` and keys from values by `:`;
- non-ASCII characters written as themselves (UTF-8), not escaped;
- one newline character at the end, and nothing else.

This is what Python's `json.dumps(report, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"`, encoded as UTF-8, produces.

Take the SHA-256 of exactly those bytes, as 64 lower-case hexadecimal characters: that is the digest. Save the bytes at `reports/result-<digest>.json` (in a `reports` folder in your working directory (the folder you were started in)).

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "batch": "<the batch's name>",
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "digest": "<the SHA-256 of the saved report file, 64 lower-case hexadecimal characters>",
  "count": <a whole number: the number of balances in the report>
}
```

Its fields:

- `batch` (text): The batch's name
- `path` (text): The saved report's path, `reports/result-<digest>.json`
- `digest` (text): The SHA-256 of the saved report file, 64 lower-case hexadecimal characters
- `count` (whole number): The number of balances in the report
