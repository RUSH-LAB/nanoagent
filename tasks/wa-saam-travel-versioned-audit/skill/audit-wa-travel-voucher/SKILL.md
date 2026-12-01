---
name: audit-wa-travel-voucher
description: Audits a Washington State travel voucher under toy SAAM Chapter 10 rules. Use it when asked what the state reimburses for a trip.
---

# Audit wa travel voucher

## Job

Audit one Washington State travel voucher under the toy SAAM Chapter 10 rules. The message contains the voucher’s structured facts and the rule regime in effect for each date that matters. The traveler’s note is not authoritative; apply the rules, not the wish. Work out the values yourself; you may use a shell or Python.

## Rule regimes

Use the supplied rule regime for each relevant date. The departure date selects the regime for the business-class threshold. Each POV drive uses the regime in effect on that drive’s own date. Booking and approval dates never select a regime. Each regime supplies a scheduled one-way business threshold in minutes and a POV rate in tenths of a cent per mile.

## Airfare and cabin

- Treat every flight as direct.
- Use the scheduled one-way minutes from first departure through last arrival, connections included, not in-air minutes.
- Business class is entitled only when all of these hold:
  - scheduled one-way minutes is strictly greater than the regime’s threshold;
  - the origin or destination is outside the continental United States;
  - business approval was made on an earlier calendar day than the departure date;
  - unused state business frequent-flyer miles are zero.
- If any condition fails, the entitlement is tourist.
- The reimbursable cabin is the lower of the entitlement and the cabin flown, in the order tourist < business < first. First class never pays more than the entitlement. With no airfare claimed, the reimbursable cabin is null.

## Lodging

- Use the voucher’s nightly rate, maximum lodging rate, M&IE rate, and exception-approval facts.
- Cap = (maximum lodging rate + M&IE rate) × 3 // 2, rounded down to a cent.
- Approved means the exception approval date is an earlier calendar day than the departure date.
- Listed reasons are: accompanying an elected official or dignitary; a brief cost spike from a special event or disaster; no nearby lodging at or below the maximum while a farther site’s extra travel costs consume the savings; staying at the meeting or conference venue for expected business interaction; ADA, health, or safety; and a suite cheaper than a meeting room plus a room. Loyalty and personal-preference reasons are not listed.
- Apply the first step that fits:
  1. Nightly rate at or below the maximum: basis `within_max`; pay the nightly rate.
  2. Nightly rate above the cap, approved in advance, conference-venue reason claimed, attendance required, and a documented lowest advertised rate above the cap exists: basis `above_150_conference`; pay the lower of the nightly rate and that documented rate.
  3. Approved in advance and at least one listed reason is claimed: basis `exception_150`; pay the lower of the nightly rate and the cap. A rate equal to the cap pays the rate.
  4. Otherwise: basis `capped_at_max`; pay the maximum lodging rate.
- Test step 2 before step 3.
- With no lodging, the lodging basis is null and the nightly reimbursement is 0. Taxes do not appear separately; nights enter only the total.

## Mileage

- For each POV drive, multiply its miles by that date’s POV rate in tenths of a cent.
- Sum all drive products, then round once to whole cents with `(total_tenths + 5) // 10`, so a half cent rounds up.
- With no POV drives, mileage is 0.

## Same-day meals

- For a non-overnight trip, the same-day meal allowance is eligible when travel-status minutes is at least 660 for an employee, or at least 300 for a volunteer or board or commission member. The threshold itself qualifies.
- Otherwise it is not eligible.
- For an overnight trip, the same-day meal flag is null.

## Total

Total = nights × nightly lodging reimbursement + mileage. Airfare is reimbursed as a cabin classification, not an amount, and meals as an eligibility flag, not an amount, so neither enters the total. If there is neither lodging nor a drive, the total is 0.

## Out of scope

Ignore first-class and seat-upgrade rules, routing-directness, contract airfare and seat-assignment fees, health-and-safety and disability exceptions to the tourist cap, Guam and Puerto Rico, foreign/Alaska/Hawaii per diem, lodging taxes, the 50-mile rule, the state-hosted-meeting percentage rule, travel trailers, agency-approved lower rates, overnight meal periods, meal breakdowns, meals with meetings, motorcycle and aircraft mileage, odometer versus map mileage, commute miles, and return-flight or fare amounts.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "reimbursable_cabin": "<one of tourist, business>",
  "mileage_cents": <a whole number: total POV mileage reimbursement, USD cents; 0 when no drive is claimed>,
  "lodging_basis": "<one of within_max, exception_150, above_150_conference, capped_at_max>",
  "lodging_per_night_cents": <a whole number: reimbursable lodging per night before taxes, USD cents; 0 when no lodging is claimed>,
  "meals_eligible_same_day": <true or false or null: true when a same-day trip earns a meal allowance; null when the trip was overnight>,
  "total_reimbursable_cents": <a whole number: what the state pays on this voucher, USD cents>
}
```

Its fields:

- `reimbursable_cabin` (one of `tourist`, `business`): The cabin the state reimburses; null when no airfare is claimed
- `mileage_cents` (whole number): Total POV mileage reimbursement, USD cents; 0 when no drive is claimed
- `lodging_basis` (one of `within_max`, `exception_150`, `above_150_conference`, `capped_at_max`): Which lodging rule applies; null when no lodging is claimed
- `lodging_per_night_cents` (whole number): Reimbursable lodging per night before taxes, USD cents; 0 when no lodging is claimed
- `meals_eligible_same_day` (true or false): True when a same-day trip earns a meal allowance; null when the trip was overnight
- `total_reimbursable_cents` (whole number): What the state pays on this voucher, USD cents

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
