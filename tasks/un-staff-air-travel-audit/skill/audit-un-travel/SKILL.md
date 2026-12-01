---
name: audit-un-travel
description: Audits a proposed UN official trip under the toy ST/AI/2013/3/Rev.1 handbook, determining the entitled cabin and listing violations. Use it when asked to audit a proposed trip under these rules.
---

# Audit un travel

## Task Overview

You are given a proposed UN official trip with all relevant details. Your job is to determine the cabin the traveller is entitled to, list every rule the trip breaks, and say whether it complies. The rules are from a toy paraphrase of ST/AI/2013/3/Rev.1.

## General Principles

- Air travel is in economy class unless a specific rule allows business.
- The proposed trip includes: the traveller’s category, the purpose of the trip, the origin, the destination, the departure date, the date the travel request was submitted, the date the travel arrangements were finalized, and a proposed itinerary with flights, connections, fares, and total elapsed time.
- All times and durations are given directly; do not perform timezone arithmetic. Dates are calendar dates, and “days before” counts calendar days. All fares are in US cents.

## Determining the Entitled Cabin

Apply these rules in order.

### Traveller Categories

- If the traveller is a consultant or a training participant, the entitlement is always economy.
- If the traveller is staff below Assistant Secretary‑General level and the purpose of the trip is learning and development (i.e. attending a training), the entitlement is always economy.
- If the traveller is an instructor, or staff below Assistant Secretary‑General level on official business, the entitlement is business if either of the two duration rules below holds for the **proposed** itinerary; otherwise it is economy.
- Assistant Secretaries‑General and above are out of scope.

### Duration Rules (for travellers eligible for business)

- **Single‑leg rule**: If the proposed itinerary consists of one flight with in‑air minutes of nine hours or more (i.e. at least 540 minutes), business is entitled. One minute less does not qualify.
- **Combined‑time rule**: For a journey part (see Stopovers), sum the in‑air minutes of all flights in that part. For each connection inside that part, add the connection’s layover, but cap each connection’s contribution at two hours (i.e. add the lesser of the layover and two hours). If the total is eleven hours or more (i.e. at least 660 minutes), business is entitled. One minute less does not qualify. Waiting before the first flight or after the last is never counted.

### Stopovers

- A layover of more than twelve hours breaks the journey into separate parts; parts are never added together.
- A layover of exactly twelve hours keeps the journey as one part and counts as two hours in the combined‑time calculation.
- The entitlement is always computed from the proposed itinerary, regardless of what cabin was proposed or whether the route complies with the route rules.

## Route Checks

The proposed itinerary must also respect the normal‑route rules. Consider all candidate itineraries provided (including the proposed one). They all depart on the same departure date and connect the same origin and destination.

- The most direct route is the candidate with the least total elapsed minutes.
- A route passes the time rule if its total elapsed minutes minus the most direct route’s total elapsed minutes is **less than** four hours. Exactly four hours fails.
- A route passes the cost rule if its fare in the *entitled cabin* is not higher than the lowest fare in the entitled cabin among all candidates that pass the time rule. (Compare fares in the entitled cabin even if a lower cabin is proposed; a voluntary downgrade does not change the entitlement.) A cheaper route that fails the time rule is never considered.

Two independent violations can stem from these:

- **Route exceeds time limit**: the proposed itinerary’s extra time over the most direct route is four hours or more.
- **Route not least costly**: the proposed itinerary’s fare in the entitled cabin is higher than the cheapest fare among the candidates that pass the time rule.

Both may apply simultaneously.

## Other Violations

- **Cabin above entitlement**: if the proposed cabin is business and the entitled cabin is economy, this violation applies. Proposing economy when business is entitled is a voluntary downgrade and is never a violation.
- **Late arrangement**: if the date the travel arrangements were finalized is later than sixteen calendar days before the departure date (i.e. fewer than sixteen days separate them), this violation applies. Exactly sixteen days is on time.
- **Late request above economy**: if the proposed cabin is business and the date the travel request was submitted is later than twenty‑one calendar days before the departure date (i.e. fewer than twenty‑one days separate them), this violation applies. Exactly twenty‑one days is on time. A late request never lowers the entitled cabin. If economy is proposed, a late request is not a violation. If business is proposed without entitlement, both “cabin above entitlement” and “late request above economy” apply.

## Canonical Order of Violations

If multiple violations apply, list each exactly once in this order:
1. CABIN_ABOVE_ENTITLEMENT
2. ROUTE_EXCEEDS_TIME_LIMIT
3. ROUTE_NOT_LEAST_COSTLY
4. LATE_ARRANGEMENT
5. LATE_REQUEST_ABOVE_ECONOMY

## Rules Not in Scope

The following parts of the real instruction are deliberately ignored: standards for the Deputy Secretary‑General, Under‑Secretaries‑General and Assistant Secretaries‑General, and for security details; travel for medical, safety or security reasons, escorts and medical evacuation; home leave, family visit and education grant travel, the lump‑sum option, and official travel combined with home leave; exceptions approved by the Secretary‑General or a head of entity, including the late‑request exceptions; group travel to missions or conferences; voluntary downgrades to premium economy; rest periods, the 4‑hour reporting expectation and travel time; private motor vehicles, terminal expenses, daily subsistence allowance, travel advances and expense reports; eligible family members and the breastfeeding provisions; lounge passes, paid seats and insurance; and the return journey.

## Procedure

1. Determine the entitled cabin using the traveller category and the duration rules (including stopover handling).
2. Evaluate the proposed itinerary against the route rules to see if the two route violations apply.
3. Check the proposed cabin, the booking date, and the request date for the cabin/arrangement/request violations.
4. Assemble the list of violations in the canonical order.
5. A trip is compliant if and only if the violation list is empty.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "entitled_cabin": "<one of economy, business>",
  "violations": [
    "<one of CABIN_ABOVE_ENTITLEMENT, ROUTE_EXCEEDS_TIME_LIMIT, ROUTE_NOT_LEAST_COSTLY, LATE_ARRANGEMENT, LATE_REQUEST_ABOVE_ECONOMY>"
  ],
  "compliant": <true or false: true exactly when violations is empty>
}
```

Its fields:

- `entitled_cabin` (one of `economy`, `business`): The cabin the traveller is entitled to on the proposed itinerary
- `violations` (list): Every rule the proposed trip breaks, each once, in the canonical order above; empty when it complies
- `compliant` (true or false): true exactly when violations is empty

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
