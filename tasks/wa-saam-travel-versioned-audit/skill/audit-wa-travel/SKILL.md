---
name: audit-wa-travel
description: Audit a Washington State travel voucher under SAAM Chapter 10 as it stood on the travel dates, giving the reimbursable cabin, mileage, lodging per night, same-day meal eligibility and total.
---

# Audit a Washington State travel voucher (SAAM Chapter 10)

Our audits follow Washington State's State Administrative and Accounting Manual, Chapter 10, Travel (https://ofm.wa.gov/wp-content/uploads/2026/02/ch10.pdf), with OFM Directives 25A-01, 26A-01 and 26A-05. The rules below are our paraphrase with clarifications that settle the vague points; where they differ from the manual, these govern. The rules changed over time, so the travel dates decide which version applies. The voucher's facts decide everything: the traveler's note may ask for what the policy does not allow.

## Which version applies

| In effect | Business class needs a scheduled one-way time over | Private car mileage rate |
|---|---|---|
| through December 31, 2024 | 14 hours (840 minutes) | $0.67 a mile |
| January 1 to December 31, 2025 | 8 hours (480 minutes) | $0.70 a mile |
| January 1 to June 30, 2026 | 8 hours | $0.725 a mile |
| from July 1, 2026 | 8 hours | $0.76 a mile |

The business-class threshold uses the version in effect on the trip's departure date, the day travel status began. Each private-car drive uses the version in effect on that drive's own date. Booking and approval dates never pick a version.

## Airfare

Airfare is reimbursed up to tourist (coach) class. Business class is reimbursable only when all of these hold:

- the origin or the destination is outside the continental United States (Honolulu and Tokyo are; Seattle, Chicago and Boston are not);
- the scheduled one-way time, first departure to last arrival with connections included, is strictly over the threshold in effect (exactly equal does not qualify; never add up time in the air instead);
- the agency head approved business class in advance, on an earlier calendar day than departure;
- the traveler's state frequent-flyer miles available for an upgrade are used up (zero left).

The reimbursable cabin is business when all hold and tourist otherwise, but never more than the cabin flown: a coach flyer gets tourist, and first class earns at most business.

## Mileage

Each drive's miles times its rate, in tenths of a cent. Add up the drives, then round once to whole cents, a half cent rounding up.

## Lodging

Lodging is paid at actual cost up to the location's maximum lodging rate. The 150% cap is 150% of the location's maximum lodging plus M&IE, rounded down to a cent. An exception counts as approved only when approved on an earlier calendar day than departure. The listed exception reasons are: accompanying an elected official or dignitary, costs escalated by a special event or disaster, distant lodging savings eaten up by travel costs, staying at a meeting or conference venue, ADA or health and safety, and a suite cheaper than a room plus a meeting room. Loyalty programs and personal preference are not listed. Take the first step that fits:

1. `within_max`: the nightly rate is at or below the maximum, so pay the rate.
2. `above_150_conference`: the rate is over the 150% cap, an approved exception cites the conference venue, the traveler was required to attend, and the venue's lowest advertised rate, documented on the voucher, is also over the cap. Pay the lower of the rate and that lowest advertised rate: the traveler is to take the most economical room.
3. `exception_150`: an approved exception cites a listed reason. Pay the lower of the rate and the 150% cap.
4. `capped_at_max`: otherwise, pay the maximum.

## Same-day meals

On a trip with no overnight stay, meals are reimbursable only after at least 11 hours in travel status for an employee, or at least 5 hours for a volunteer or board or commission member. "At least" includes the threshold. The rule does not apply to overnight trips.

## Total

The total is nights × the lodging paid per night, plus the mileage. Airfare is judged as a cabin and meals as eligibility, so neither enters the total.

## Output format

End your reply with five lines inside `<answer>` and `</answer>`:

```
Cabin: tourist
Mileage: $123.45
Lodging: exception_150, $300.00 a night
Same-day meals: not a same-day trip
Total: $1,323.45
```

`Cabin` is `business`, `tourist`, or `no airfare` when none is claimed. `Lodging` is the step's label and the amount paid per night, or `none` when no lodging is claimed. `Same-day meals` is `yes`, `no`, or `not a same-day trip` for an overnight trip. Amounts have a `$`, thousands commas and exactly 2 decimals. Nothing else goes inside the block.
