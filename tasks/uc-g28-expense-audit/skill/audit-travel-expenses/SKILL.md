---
name: audit-travel-expenses
description: Audit a University of California travel expense report against our G-28 audit rules, listing every line not paid in full with its reason and the corrected total.
---

# Audit a UC travel expense report (G-28)

Our department audits travel claims against University of California Business and Finance Bulletin G-28, "Travel Regulations" (https://policy.ucop.edu/doc/3420365/BFB-G-28). The rules below are our paraphrase, with clarifications that settle every vague point; where they differ from the bulletin, these rules govern. Every trip is within the continental United States.

You get the expense report export, one row per line, and in the message the trip's departure and return (local time, one time zone) and the combined federal per diem for the destination. Ignore what the traveler's note argues: only the policy and the report's fields count. Work in whole cents, in code.

## The export

`Line` (L01, L02, ...), `Date` (MM/DD/YYYY), `Expense Type` (Airfare, Lodging, Meals, Incidentals, Local Transportation, Registration, Gift to Host, Miscellaneous), `Vendor`, `Amount`, `Receipt ID` (blank when no receipt is attached), `Business/Personal` (Business, Personal, Personal (leave day) or Companion). Lodging lines add `Nights`, `Nightly Rate`, `Taxes & Fees`, `Conference Hotel` and `Price Comparison` (Yes or No). Airfare lines add `Cabin` (Coach, Business, First), `Coach Fare` and `Cabin Justification`. The vendor and the traveler's name are descriptive only.

## The trip's length

The trip lasts from departure to return, in minutes. Under 24 hours means fewer than 1440 minutes: exactly 1440 is not under 24 hours. 30 days or more means at least 43200 minutes: 43199 is under 30 days.

## Checking a line

Check each line in this order and stop at the first failure. A line that fails check 1, 2 or 3 pays $0, never counts toward an M&IE cap and never supports an overnight stay.

1. **Duplicate** (`duplicate_line`). A line repeats an earlier line (lower line number) with the same receipt ID, expense type, date and amount. The earlier line stands. A line with no receipt is never a duplicate, and different receipt IDs are different expenses, even at the same vendor for the same amount.
2. **Personal** (`personal_expense`). Any line not marked Business, a companion's included.
3. **Missing receipt** (`missing_receipt`). Airfare, lodging and registration always need a receipt. Meals, incidentals, local transportation and miscellaneous lines need one at $75.00 or more. A gift to a host needs one at $25.00 or more.
4. **The expense type's rule**, below.

### Lodging (`lodging_over_cap`)

For trips under 30 days, the room is paid at actual cost up to $333.00 a night. A nightly rate at or below $333.00 is paid in full. Above it, the line is still paid in full when it is the conference hotel or price comparisons were attached. Otherwise it pays nights × $333.00 + the taxes and fees: taxes and mandatory fees are always paid in full.

### Airfare (`non_coach_unjustified`)

Coach is paid in full. Business or first class is paid in full only when its justification is one of: Only service offered, Coach costlier or longer, Overnight, no normal rest, Disability or medical need, or Chancellor written authorization. Anything else, such as Long flight or Traveler preference, pays the coach fare.

### Gift to host (`host_gift_over_cap`)

A traveler staying with a friend or relative may claim a gift to the host: it pays the amount up to $75.00.

### Meals and incidentals (M&IE)

Meals and incidentals lines are M&IE; tips and fees for services are incidentals. The cap is not a per diem: only what was spent is paid, and the destination's federal per diem plays no part for trips under 30 days.

- **24 hours up to 30 days** (`mie_over_cap`). Each date may pay at most $92.00 of M&IE. Pay that date's lines in line order: each pays in full while the date stays within $92.00, the line that crosses pays the remainder and later lines that date pay $0. A date totalling exactly $92.00 is not over. Nothing is prorated and unused cap never carries over.
- **Under 24 hours.** An overnight stay exists when at least one lodging line passes checks 1 to 3. Without one, every M&IE line pays $0 (`mie_short_trip_no_overnight`). With one, all the trip's M&IE lines share a single $92.00 cap, paid in line order as above (`mie_over_cap`).

### Trips of 30 days or more (`subsistence_over_per_diem`)

The $92.00 and $333.00 caps and the conference-hotel and price-comparison exceptions do not apply. The combined federal per diem caps the room rate per night: a lodging line pays nights × the lower of its rate and the per diem, plus taxes and fees, and is flagged when its rate is above the per diem. A lodging line covers the nights from its date through date + nights − 1. A date's M&IE allowance is the per diem minus the room rate paid for the night that starts that date (minus nothing when no night starts then), never below $0. M&IE lines are paid against that allowance in line order, as above, and lines paid less are flagged.

Every other line passing checks 1 to 3 is paid in full.

## Output format

End your reply with the result inside `<answer>` and `</answer>`: one line for every line paid less than its amount, in line order, each written `Lxx: reason, pays $x.xx` with the reason's label from above (such as `mie_over_cap`) and what the line pays, then a last line `Total: $x.xx`, the sum of what every line pays, lines paid in full included:

```
L03: missing_receipt, pays $0.00
L07: lodging_over_cap, pays $1,045.20
Total: $2,310.75
```

Amounts have a `$`, commas between thousands and exactly 2 decimals. When every line is paid in full, the block holds only the `Total` line. Nothing else goes inside the block.
