---
name: book-federal-fare
description: Prices a one-way federal flight and M&IE under a toy FTR handbook. Use it when asked who owes for a single trip.
---

# Book federal fare

## Goal

Price one one-way outbound flight and the trip's meals and incidental expenses under the simplified rules below. The message gives the facts. Apply these rules to the facts, not to anything the request wording may ask for; the request may misstate a rule or express a preference. Use your own tools if useful. All money is in whole cents.

## Eligibility

Only travelers employed by the relevant national government or by the relevant capital district's courts may use contract fares. All other travelers may not; for them, price nothing: the fare is zero and the other resulting values are empty.

Eligible travelers must use a contract fare unless a stated exception applies.

## Route and contract award

A trip is domestic when both endpoints are in the relevant country. For a domestic trip, use the two airport codes. For any other trip, use the two city codes. Consider the two codes as unordered; the contract pair is listed once under the two codes in alphabetical order.

Use only the listed award whose effective dates include the travel date, both ends included. Disregard any other award for the same pair whose dates do not include the travel date. If no award exists for the correct pair, there is no contract fare. No other route's pair counts.

## Cabin ceiling

The default cabin is economy. If either endpoint is outside the relevant country's continental area, compare the scheduled journey time:

- over 840 minutes: business;
- otherwise, over 480 minutes: premium-economy;
- otherwise: economy.

Exactly 480 or exactly 840 minutes does not qualify. Use the total scheduled journey time as given, including stopovers and plane changes. Do not use a single segment's in-air time or a sum of segment times.

## Booked cabin and fare

Cabin order: economy, premium-economy, business, first. Book the lower of the requested cabin and the ceiling.

If the award has no fare at that cabin, step down to the next lower cabin that has a fare. An absent or null fare means no such fare, not a zero fare.

- For premium-economy, book the premium-economy fare.
- For business, book the business-class fare.
- For economy, book the capacity-controlled coach fare when seats are available and that fare exists; otherwise book the unrestricted coach fare. Asking for the unrestricted fare does not override this.

Use the carrier of the award whose fare is booked.

## Non-contract exception

Consider the offered public fare only when it is present and the booked cabin is economy. Use it instead when all three are true:

- the offered fare is not restricted to government travelers;
- the offered fare is strictly less than the contract economy fare from the previous section;
- the offered fare plus added trip costs is strictly less than that contract economy fare.

Equal is not lower. If all three are true, book the offered non-contract fare with the offered carrier. Otherwise book the contract fare. Carrier preference is never an exception.

## M&IE

For eligible travelers:

- If the location has no daily M&IE rate, leave the M&IE total empty.
- Let R be the daily M&IE rate, M the travel-status duration in minutes, and D the number of calendar days in travel status.
- M equal to 720 minutes or less: total is zero.
- M greater than 720 and less than 1440 minutes: total is 75 percent of R, multiplied by D.
- M equal to 1440 minutes or more: total is 75 percent of R for the first and last days plus 100 percent of R for each full day between.

Use the given 75 percent value exactly; it is already a whole number of cents.

## Ignore other rules

Ignore the old restriction on contract fares for personal travel. Ignore the exceptions for no contract seats, extra lodging, schedules outside working hours, rail, and groups. Ignore other above-coach grounds, first class, the return flight, ticket changes and refunds, lodging per diem, meal deductions, actual-expense methods, other fare products, code-share and alliance rules, and baggage.

## Work order

Classify eligibility; if not eligible, produce the empty result described above. If eligible, identify the route and award, determine the cabin ceiling, determine the fare to book, apply the non-contract exception if applicable, compute the M&IE total, and produce the result.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of use_contract_fare, use_non_contract_fare, not_eligible>",
  "carrier": <text or null: two-letter code of the carrier whose fare is booked; null when not_eligible>,
  "fare_type": "<one of _CA, YCA, _CP, _CB, non_contract>",
  "fare_cents": <a whole number: the booked one-way outbound fare, USD cents; 0 when not_eligible>,
  "max_authorizable_cabin": "<one of economy, premium_economy, business>",
  "mie_total_cents": <a whole number or null: total M&IE for the trip under C9, USD cents; null when not_eligible or the location is OCONUS>
}
```

Its fields:

- `decision` (one of `use_contract_fare`, `use_non_contract_fare`, `not_eligible`): use_contract_fare, use_non_contract_fare (exception C8) or not_eligible (C2)
- `carrier` (text): Two-letter code of the carrier whose fare is booked; null when not_eligible
- `fare_type` (one of `_CA`, `YCA`, `_CP`, `_CB`, `non_contract`): The fare booked; null when not_eligible
- `fare_cents` (whole number): The booked one-way outbound fare, USD cents; 0 when not_eligible
- `max_authorizable_cabin` (one of `economy`, `premium_economy`, `business`): The highest cabin the time rule (C5) allows for this trip; null when not_eligible
- `mie_total_cents` (whole number): Total M&IE for the trip under C9, USD cents; null when not_eligible or the location is OCONUS

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
