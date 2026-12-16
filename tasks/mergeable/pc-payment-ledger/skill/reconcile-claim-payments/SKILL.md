---
name: reconcile-claim-payments
description: Reconcile insurer payments posted against a practice's open claims at a month-end close, with takebacks and ERA files received twice, into each claim's status and balance.
---

# Reconcile claim payments

## The reports

The billing system exports two reports:

- the open-claims report, one row per claim: `Claim`, `Payer`, `Date of Service`, `Expected` (what the insurer should pay, in dollars);
- the payment postings export, one row per posting: `Posting ID`, `Claim`, `Posted` (the date), `Type` (`Payment` or `Reversal`), `Amount` (dollars) and, for a reversal, `Reverses` (the posting ID of the payment it takes back).

## The rules

1. **Received twice.** An ERA file loaded twice leaves identical rows with the same posting ID: they are one posting, counted once. Two postings with different IDs are two payments, even for the same amount on the same claim.
2. **The close.** Count only postings dated on or before the close date; the close date itself is included. A posting dated after it belongs to the next period, whether a payment or a reversal.
3. **Reversals.** A reversal (a takeback or recoupment) cancels the whole payment it names, for the same amount.
4. **Paid** is the counted payments minus the counted reversals. **Balance** is expected minus paid: positive is **underpaid**, negative is **overpaid**, zero is **balanced**. A claim with nothing posted is underpaid by its whole expected amount, unless that is zero (a denied claim expected at nothing is balanced).

Work in whole cents; nothing is rounded.

## Output format

End your reply with `<answer>`, then one line per claim in the open-claims report's order, then `</answer>`, each on a line of its own. Each line is `<claim>: <balanced|underpaid|overpaid>, balance <dollars>`, the balance with two decimals and a minus sign when it is negative:

```
<answer>
CLM-10001: balanced, balance 0.00
CLM-10002: underpaid, balance 42.50
CLM-10003: overpaid, balance -15.00
</answer>
```
