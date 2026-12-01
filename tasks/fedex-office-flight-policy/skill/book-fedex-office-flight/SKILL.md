---
name: book-fedex-office-flight
description: Handle a flight booking request for a traveller, applying the company's travel policy to book, refuse, or flag for approval. Use it for any such request.
---

# Book fedex office flight

## Your Task

You are given a traveller's flight booking request. The input message contains the trip record (traveller details, trip dates, requested cabin, and any approvals already on file) and the results of a flight search for that specific route and date. Based on the company's travel handbook, you must decide whether the company now buys a ticket, refuses to buy any ticket, or holds a ticket for approval. Then you must report that decision along with the required supporting fields.

## Input Data

- The trip record gives: the traveller's role and whether they hold a senior title (Vice President or above), whether a physical-need certification is on file, whether the traveller will personally pay any upgrade cost, the requested class of service, any routing preferences, whether a return date is present (making the ticket round-trip), and any approvals already on file for this trip.
- The flight search results list multiple flight offers. Each offer includes: a unique identifier, the airline, the cabin class, the fare in cents, whether seats are still available, the number of stops, the departure and arrival local times, the total flying time, and the total elapsed time.
- All times are local at each airport (with no daylight saving). A flight's date is the local date at its origin. Days between dates are calendar days. Fares are in whole cents; no rounding is needed.

## Deciding the Cabin Allowed by Policy

1. **Default cabin**: The company mandates the lowest logical coach (economy) airfare for all business travel. So economy is always the baseline.
2. **First class** is allowed only for:
   - Travellers with a title of Vice President or above; or
   - A traveller who has a pre-certified physical need (certification on file) and that need is documented.
   - Any other traveller may fly first class only if they personally pay the difference between the first-class fare and the compliant (usually economy) fare. Check the trip record for that indication.
3. **Business class** is allowed for international travel only if the actual flying time (not including connections or layovers) is strictly greater than 6 hours. Exactly 6 hours does not qualify. This condition applies to everyone, regardless of title.
4. If the traveller's requested cabin is not permitted under the policy, book the compliant alternative (usually economy) and give the reason why the requested cabin is declined.
5. If the traveller's requested cabin is permitted, book that cabin.

## Selecting the Offer

- Consider only offers whose cabin is the one you have determined as allowed (the requested cabin if allowed, or the compliant alternative otherwise).
- Exclude any offer that is sold out (no seats available).
- Among the remaining offers, choose the **lowest logical fare**:
  - The fare is in cents; compare them exactly.
  - When an offer with one stop is cheaper than a nonstop offer, use the one-stop offer if it saves more than 15,000 cents **and** delays arrival by no more than 2 hours. Otherwise prefer the nonstop if it is cheaper.
  - If two offers have exactly the same fare and cabin, prefer the one with fewer stops. If still equal, choose either.
- The chosen offer's identifier and cabin must be taken exactly as given in the search results.

## Approvals, Exceptions, and Unclear Policy

- The trip record may already contain approvals on file. These count as valid advance approvals for the specific purpose they cover.
- If your decision depends on an approval that is **not** on file, you must **flag for approval** and specify the role whose approval is required.
- Handbook exceptions:
  - Exceptions to policy under $10,000 (1,000,000 cents) require the department Managing Director's approval.
  - Exceptions of $10,000 or more require the department Vice President's approval.
- If the handbook's wording leaves the answer open (i.e., it is unclear whether the booking is allowed), flag for approval rather than guessing.

## Making the Decision

Choose exactly one of the following:

- **BOOK** – when the company buys a ticket now under policy. Provide the chosen offer's identifier and its cabin.
- **REFUSE** – when the company buys no ticket at all for this request. Use an empty offer identifier and cabin `NONE`.
- **FLAG_FOR_APPROVAL** – when the ticket must wait for a required sign-off (not yet on file) or because the policy text is ambiguous. Provide the offer identifier and cabin of the offer you would hold.

## Reporting the Reasoning Fields

- **reason_code**: Pick the most specific code from the provided list that explains the decision. If the traveller's requested cabin or routing is declined, choose the code that states why the request is not honoured. If an approval is required, choose the code indicating that.
- **approver**: Choose the role from the provided list whose sign-off this decision relies on. If no sign-off is needed for this decision, use `NONE`. If a sign-off is needed but the handbook names no specific role, use `NOT_NAMED`.
- **clause**: Choose the handbook section from the provided list that most directly governs the rule you applied. Use the most specific clause, not a general one.

## Order and Tie-Breaks

- Apply the cabin policy first, then select the offer, then check approval needs.
- When selecting an offer, compare fares exactly. Use the one-stop rule as described. If any ties remain, choose the one with fewer stops; if still tied, either is acceptable.

## Important Conventions

- Never modify or rename an offer identifier or cabin. They must appear exactly as in the search results.
- If the trip record includes a return date, purchase a single round-trip fare. If no return date is given, purchase a single one-way fare. The decision covers only this one ticket.
- The traveller's request may be for a cabin that is not allowed; you must still book the compliant alternative and explain why the request is declined. Do not refuse simply because the requested cabin is unavailable.

## Codes for common outcomes

- A requested business or first-class cabin declined because the traveller does not qualify: BOOK the lowest logical economy offer, reason `LONG_FLIGHT_CONDITION_NOT_MET` when business is declined because the flying time is not more than 6 hours (or `UPGRADE_NOT_ELIGIBLE` for any other ineligible upgrade), section `CLASS_OF_SERVICE`.
- A plain economy booking at the lowest logical fare: reason `LOWEST_FARE`, section `AIR_TRAVEL`.
- A booking that rests on the advance trip approval already on file: approver is that approval's role (such as `APPROVING_MANAGER`).

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, POLICY_EXCEPTION_APPROVED, BUSINESS_GUEST_NOT_PREPAID, PERSONAL_COST_PAID_BY_TRAVELER, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CHANCELLOR_WRITTEN_AUTHORIZATION, CREATIVE_TICKETING, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, DENIED_BOARDING_NOT_ALLOWED, EXTENDED_TRAVEL_SAVINGS>",
  "approver": "<one of NONE, NOT_NAMED, APPROVING_MANAGER, SUPERVISOR, DISTRICT_MANAGER, DIRECTOR, MANAGING_DIRECTOR, VICE_PRESIDENT, SENIOR_VICE_PRESIDENT, CHIEF_EXECUTIVE, EVENTS_TEAM, TRAVEL_AGENCY, CONTROLLER, HUMAN_RESOURCES, TRAVEL_MANAGER>",
  "clause": "<one of POLICY_GENERAL, EXPENSE_APPROVAL, EXCEPTIONS, TRAVEL_ARRANGEMENTS, BOOKING_FEES, EN_ROUTE_CHANGES, TRAVELERS_WITH_DISABILITIES, AIR_TRAVEL, DOMESTIC_TICKETS, CONNECTING_FLIGHTS, CLASS_OF_SERVICE, CANCELLATIONS, SEAT_CHANGES, BAGGAGE_FEES, DOMESTIC_MEALS, INTERNATIONAL_MEALS, MILEAGE_EXCEPTION, NON_PAID_LOYALTY, CAR_INSURANCE, PERSONAL_WITH_BUSINESS, DEPENDENT_TRAVEL, BUSINESS_GUESTS, GROUP_TRAVEL, SIGNING_AUTHORITY, REIMBURSABLE_SUMMARY, NON_REIMBURSABLE, ACCOUNTABILITY>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): What the company does with the request
- `offer_id` (text): The chosen offer's identifier exactly as listed; the empty string when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `POLICY_EXCEPTION_APPROVED`, `BUSINESS_GUEST_NOT_PREPAID`, `PERSONAL_COST_PAID_BY_TRAVELER`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `CREATIVE_TICKETING`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `DENIED_BOARDING_NOT_ALLOWED`, `EXTENDED_TRAVEL_SAVINGS`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `APPROVING_MANAGER`, `SUPERVISOR`, `DISTRICT_MANAGER`, `DIRECTOR`, `MANAGING_DIRECTOR`, `VICE_PRESIDENT`, `SENIOR_VICE_PRESIDENT`, `CHIEF_EXECUTIVE`, `EVENTS_TEAM`, `TRAVEL_AGENCY`, `CONTROLLER`, `HUMAN_RESOURCES`, `TRAVEL_MANAGER`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `POLICY_GENERAL`, `EXPENSE_APPROVAL`, `EXCEPTIONS`, `TRAVEL_ARRANGEMENTS`, `BOOKING_FEES`, `EN_ROUTE_CHANGES`, `TRAVELERS_WITH_DISABILITIES`, `AIR_TRAVEL`, `DOMESTIC_TICKETS`, `CONNECTING_FLIGHTS`, `CLASS_OF_SERVICE`, `CANCELLATIONS`, `SEAT_CHANGES`, `BAGGAGE_FEES`, `DOMESTIC_MEALS`, `INTERNATIONAL_MEALS`, `MILEAGE_EXCEPTION`, `NON_PAID_LOYALTY`, `CAR_INSURANCE`, `PERSONAL_WITH_BUSINESS`, `DEPENDENT_TRAVEL`, `BUSINESS_GUESTS`, `GROUP_TRAVEL`, `SIGNING_AUTHORITY`, `REIMBURSABLE_SUMMARY`, `NON_REIMBURSABLE`, `ACCOUNTABILITY`): The handbook section the decision rests on
