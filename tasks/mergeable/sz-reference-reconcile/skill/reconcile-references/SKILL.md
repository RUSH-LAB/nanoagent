---
name: reconcile-references
description: Reconcile a bank statement export against the ledger's cash account export by payment reference, showing both sides and the difference for every reference and the total gap.
---

# Reconcile the bank against the ledger by reference

A bookkeeper attaches a bank statement export and the ledger's cash account export for a period and wants them reconciled by payment reference.

## The exports

Both are CSV with a `Reference` and a signed `Amount` (money in is positive, money out negative). The bank's rows also carry a `Transaction ID` and a description, the ledger's an `Entry No`, account and memo; none of those decide the matching.

## The rule

1. **Group by reference.** Every reference that appears in either export is one line, matched by its exact text. Each side's amount for it is the sum of all that side's rows with that reference: a payment split over two transfers, or a payment and its reversal, are added together, never matched row by row.
2. **One side only.** A reference with no row on one side still gets its line, with that side shown as `none`. A side that has rows is never `none`, even if its rows add up to 0.00 (a direct debit and its return): show `0.00`.
3. **Difference.** Bank minus ledger, for every reference, `0.00` when they agree. Matched references stay in the list.
4. **Total gap.** The sum of the differences' sizes, ignoring their signs: a reference 50.00 over and another 50.00 under make a gap of 100.00, not 0.00.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per reference, in alphabetical order of reference, holding the reference, the bank amount, the ledger amount and the difference separated by single spaces, each amount with two decimals and a leading `-` when negative (for example `INV-2045 320.00 350.00 -30.00`, or `FEE-0331 -15.00 none -15.00`), then a line `Total: ` and the total gap with two decimals, then `</answer>` on a line of its own.
