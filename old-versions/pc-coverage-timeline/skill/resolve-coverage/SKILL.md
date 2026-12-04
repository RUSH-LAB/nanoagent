---
name: resolve-coverage
description: Returns coverage status and resolved terms for each claim from policy and endorsement records, including overlap, missing, and endorsement conflicts. Use when given policies, endorsements, and claims.
---

# Resolve coverage

## Input data
You are given the complete dataset: policies, endorsements, and claims. No external lookup is needed. Each claim is resolved independently, with exactly one result per claim.

## Coverage rule
A policy version or endorsement covers a claim when:
- the record's policy identifier equals the claim's policy identifier;
- the record's category equals the claim's category;
- the claim's event date is on or after the record's effective start date; and
- either the record has no effective end date, or the claim's event date is strictly before the effective end date.

Intervals are half-open.

## Finding the base version
Collect all policy versions that cover the claim. Their version identifiers, sorted in ascending lexicographic ASCII order, are the candidate version identifiers; list them for every claim, whatever its result (an empty list when none cover it).
- If none cover it, the result is "missing".
- If more than one covers it, the result is "overlap".
- If exactly one covers it, that version is the base version, and its identifier is the resolved version identifier, also when the result is "endorsement_conflict".

For "missing" and "overlap", the resolved version identifier is null, the endorsement identifier list is empty, the conflicting field list is empty, and the resolved term values are null.

## Matching endorsements
Independent of the base version, find all endorsements that cover the claim using the same coverage rule. An endorsement is active for the claim exactly when it covers it. Sort their identifiers in ascending lexicographic ASCII order. These are listed only when the base version is unique, also when the result is "endorsement_conflict".

## Resolving term values
There are three term fields: the deductible in cents, the coinsurance in basis points, and the limit in cents. For each field, collect the simultaneous active override values from the matching endorsements.
- If any field has two or more different override values, the result is "endorsement_conflict". The conflicting fields are listed by their field names in alphabetical order: coinsurance_bps, deductible_cents, limit_cents. The resolved term values are null.
- Otherwise, the result is "selected". The resolved term values are the base version's term values, except that each field with an active override is replaced by that single override value. Identical simultaneous override values are compatible.

Use the source values exactly; do not invent or alter records. Money is integer cents, coinsurance is integer basis points, and no rounding is applied. Sorting is lexicographic ASCII order. The order of the results for the claims does not matter.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "resolutions": [
    {
      "claim_id": "<original claim identifier>",
      "status": "<one of selected, missing, overlap, endorsement_conflict>",
      "candidate_version_ids": [
        "<string>"
      ],
      "version_id": <text or null: the unique base version ID, otherwise null>,
      "endorsement_ids": [
        "<string>"
      ],
      "conflicting_fields": [
        "<one of deductible_cents, coinsurance_bps, limit_cents>"
      ],
      "terms": {
        "deductible_cents": <a whole number: nonnegative deductible in integer cents, at most 10^12>,
        "coinsurance_bps": <a whole number: patient coinsurance in basis points from 0 through 10000>,
        "limit_cents": <a whole number: nonnegative simulated per-claim insurer cap, at most 10^12 cents>
      }
    }
  ]
}
```

Its fields:

- `resolutions` (list): Exactly one complete resolution per input claim; order does not matter
  - `claim_id` (text): Original claim identifier
  - `status` (one of `selected`, `missing`, `overlap`, `endorsement_conflict`): Selected, no matching version, overlap, or conflicting endorsements
  - `candidate_version_ids` (list): All active matching base versions, sorted by ID
  - `version_id` (text or null): The unique base version ID, otherwise null
  - `endorsement_ids` (list): Sorted active matching endorsement IDs, only when the base is unique
  - `conflicting_fields` (list): Sorted fields with different simultaneous active override values
  - `terms` (object or null): Resolved terms only for selected results, otherwise null
    - `deductible_cents` (whole number): Nonnegative deductible in integer cents, at most 10^12
    - `coinsurance_bps` (whole number): Patient coinsurance in basis points from 0 through 10000
    - `limit_cents` (whole number): Nonnegative simulated per-claim insurer cap, at most 10^12 cents

List `resolutions` sorted by `claim_id`, A to Z (plain character order, as Python's sorted() gives).
