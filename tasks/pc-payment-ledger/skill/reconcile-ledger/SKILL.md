---
name: reconcile-ledger
description: Reconciles a claim payment ledger at a cutoff date, with reversals and retransmitted rows, into each claim's exact balance and status. Use when asked to reconcile claim payments.
---

# Reconcile ledger

## Task

Reconcile every claim in the supplied payment ledger using the cutoff date provided. Use no external data; all needed records are in the message.

## Events

- A payment event adds its amount to the claim and does not cancel anything.
- A reversal event cancels exactly one payment event on the same claim. It must name the identifier of that payment, have the same amount in cents, and be posted on or after that payment.
- A payment event can be canceled at most once. A reversal event cannot be canceled.

## Cutoff

- Include events posted on or before the cutoff; exclude events posted after it.
- If an event identifier appears more than once and every appearance is identical, count it as one event and include it in that claim's duplicates, whether or not it is posted before the cutoff.
- If an event identifier appears more than once with different details, the ledger is invalid.
- A claim with no events has no included, excluded, or duplicate events.

## Arithmetic

- All amounts are integer cents; do not round.
- Net paid is the sum of included payments minus the sum of included reversals.
- Balance is the expected insurer payment minus net paid.
- Status is balanced when balance is zero, underpaid when positive, overpaid when negative.

## Output rules

- Produce one complete reconciliation for every claim, including claims with no events.
- List each claim's included, excluded and duplicate event identifiers once each, sorted A to Z (plain character order, as Python's sorted() gives).
- Put all grouping, duplicate detection, cutoff inclusion, and arithmetic into code. Use a shell, Python, or any other available tool.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "balances": [
    {
      "claim_id": "<the reconciled claim>",
      "expected_cents": <a whole number: expected insurer payment, copied from the claim>,
      "paid_cents": <a whole number: net payment after full reversals posted on or before the cutoff>,
      "balance_cents": <a whole number: expected minus net paid; negative means overpayment>,
      "status": "<one of balanced, underpaid, overpaid>",
      "included_event_ids": [
        "<string>"
      ],
      "excluded_event_ids": [
        "<string>"
      ],
      "duplicate_event_ids": [
        "<string>"
      ]
    }
  ]
}
```

Its fields:

- `balances` (list): Exactly one complete reconciliation for each input claim
  - `claim_id` (text): The reconciled claim
  - `expected_cents` (whole number): Expected insurer payment, copied from the claim
  - `paid_cents` (whole number): Net payment after full reversals posted on or before the cutoff
  - `balance_cents` (whole number): Expected minus net paid; negative means overpayment
  - `status` (one of `balanced`, `underpaid`, `overpaid`): Classification of the signed balance
  - `included_event_ids` (list): Unique payment and reversal events included at the cutoff
  - `excluded_event_ids` (list): Unique events excluded solely because posted after the cutoff
  - `duplicate_event_ids` (list): IDs occurring more than once as identical input rows

List `balances` sorted by `claim_id`, A to Z (plain character order, as Python's sorted() gives).
