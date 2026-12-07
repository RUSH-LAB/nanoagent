---
name: resolve-coverage
description: Work out which policy version and terms (deductible, coinsurance, limit) apply to each claim on its loss date, from policy admin exports of versions, endorsements and claims.
---

# Resolving the coverage terms of claims

The policy admin system exports three CSVs:

- `policy_versions.csv`: `policy`, `line` (health or auto), `version`, `effective_from`, `effective_to`, `deductible`, `coinsurance_pct`, `limit` (dollars).
- `endorsements.csv`: `endorsement`, `policy`, `line`, `effective_from`, `effective_to`, `field` (`deductible`, `coinsurance_pct` or `limit`), `new_value`. An endorsement that changes several terms has one row per term.
- `claims.csv`: `claim`, `policy`, `line`, `loss_date`.

Read them in code, not by eye.

## Each claim

1. A version or endorsement is **in force** on the loss date when it is for the claim's policy and line, its `effective_from` is on or before the loss date, and its `effective_to` is after it or empty. `effective_to` is exclusive: on that date the record no longer applies. A record for the same policy but the other line never applies.
2. Find the versions in force. None: the claim has **no coverage**. More than one: the records **overlap** and no version is chosen, however recent one of them is.
3. With exactly one version, take its terms and apply every endorsement in force. If two of them set the same term to different values, the endorsements **conflict** on that term and no terms are given: a later endorsement does not override an earlier one. Endorsements setting a term to the same value agree.
4. Otherwise each endorsed term replaces the version's.

## Output format

End your reply with one line per claim inside `<answer>` and `</answer>`, in the order of `claims.csv`, each starting with the claim id and a colon:

- `CLM-1000: HP-12345-v2, deductible $1,000.00, coinsurance 20%, limit $50,000.00` when the terms resolve: the version, then the dollar amounts with a thousands comma and cents, the coinsurance as a percent without needless decimals;
- `CLM-1000: no coverage`;
- `CLM-1000: overlapping versions HP-12345-v1, HP-12345-v2`, the versions in force sorted;
- `CLM-1000: conflicting endorsements on limit`, the conflicting terms (`coinsurance`, `deductible`, `limit`) in that order, joined by `, `.

Nothing else goes inside the block.
