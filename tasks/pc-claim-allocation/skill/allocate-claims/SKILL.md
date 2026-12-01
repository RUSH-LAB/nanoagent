---
name: allocate-claims
description: Allocates health and auto claim costs between insurer and patient after deductibles, coinsurance, and caps. Use when asked to audit claim records.
---

# Allocate claims

## Job

You are given the full set of claim records in the message, in plain English. For each claim, compute its complete cost allocation from those records alone. Do not invent records, do not combine claims, and do not change any source value. You may use a shell or Python if you like; all arithmetic must be exact integer-cent arithmetic.

## Source values and totals

- Each source record may have multiple lines; an empty set of lines contributes zero.
- The total billed amount is the sum of the line billed amounts.
- The total allowed amount is the sum of the line allowed amounts.
- Ignore the difference between billed and allowed in every allocation.

## Deductible

- For a health claim, the remaining deductible is the stated deductible reduced by the stated amount already used, but never below zero.
- For an auto claim, the remaining deductible is exactly the stated deductible; do not subtract any used amount.
- The deductible share of the allowed total is the smaller of the total allowed amount and the remaining deductible.

## Coinsurance

- For a health claim, take the allowed total minus the deductible share, multiply by the stated coinsurance rate, then round once, half-up, to the nearest integer cent. An exact half-cent rounds up.
- The rate is given in basis points; convert it using the standard meaning of basis points.
- For an auto claim, the coinsurance amount is zero.

## Insurer and patient

- The insurer amount before the cap is the allowed total minus the deductible share minus the coinsurance.
- Apply the stated cap: the final insurer amount is the smaller of that pre-cap amount and the cap.
- The cap reduction is the pre-cap insurer amount minus the final insurer amount.
- The patient amount is the allowed total minus the final insurer amount.
- Verify that the final insurer amount plus the patient amount equals the allowed total. Billed-minus-allowed does not enter this check.

## Result requirements

- Produce exactly one complete allocation result per input claim, using the source claim's identifier exactly as provided.
- Derive every total independently from the source lines and recheck the arithmetic.
- Ensure each allocation balances, and do not include any amount from billed-minus-allowed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "allocations": [
    {
      "claim_id": "<source claim identifier>",
      "billed_cents": "<a whole number, not text: sum of source billed amounts>",
      "allowed_cents": "<a whole number, not text: sum of source allowed amounts>",
      "remaining_deductible_cents": "<a whole number, not text: max(deductible-used,0) for health; event deductible for auto>",
      "deductible_share_cents": "<a whole number, not text: allowed amount consumed by the remaining deductible>",
      "coinsurance_cents": "<a whole number, not text: patient coinsurance on post-deductible allowed amount, half-up to cents>",
      "insurer_before_limit_cents": "<a whole number, not text: post-deductible amount minus coinsurance before applying the cap>",
      "limit_reduction_cents": "<a whole number, not text: amount of insurer liability shifted by the simulated cap>",
      "insurer_cents": "<a whole number, not text: final capped insurer share>",
      "patient_cents": "<a whole number, not text: allowed cents minus insurer cents; excludes billed-minus-allowed>"
    }
  ]
}
```

Its fields:

- `allocations` (list): Exactly one full monetary decomposition per input claim; order is irrelevant
  - `claim_id` (text): Source claim identifier
  - `billed_cents` (whole number): Sum of source billed amounts
  - `allowed_cents` (whole number): Sum of source allowed amounts
  - `remaining_deductible_cents` (whole number): max(deductible-used,0) for health; event deductible for auto
  - `deductible_share_cents` (whole number): Allowed amount consumed by the remaining deductible
  - `coinsurance_cents` (whole number): Patient coinsurance on post-deductible allowed amount, half-up to cents
  - `insurer_before_limit_cents` (whole number): Post-deductible amount minus coinsurance before applying the cap
  - `limit_reduction_cents` (whole number): Amount of insurer liability shifted by the simulated cap
  - `insurer_cents` (whole number): Final capped insurer share
  - `patient_cents` (whole number): Allowed cents minus insurer cents; excludes billed-minus-allowed

List `allocations` sorted by `claim_id`, A to Z (plain character order, as Python's sorted() gives).
