---
name: book-uc-g28-flight
description: Decides a UC traveller's flight booking under the G-28 travel regulations (cabin, fare, federal-grant carrier rule) and reports the decision with its codes.
---

# Book uc g28 flight

Handle one flight booking request for a traveller of a public university under the university's travel regulations. The case message gives the trip record — who is travelling, where and when, the funding source, and any other circumstances — and the available flight offers with their carriers, cabins, fares, schedules, and timings. Decide whether the university buys a ticket now, waits for approval, or buys no ticket at all for this request.

## Trip type

- Book a **one-way** ticket unless the trip record includes a **return date**; only then book one **round-trip** fare covering both directions.
- When there is no return date, the return journey is a separate booking and is not part of this decision.

## Cabin

- Only **coach / economy** or any discounted class may be used, regardless of purpose or funding source.

## Fare selection

- The fare must be the **most economical fare** on the **most commonly travelled route** for the origin, destination, and departure date.
- A more expensive offer may be chosen only when another rule explicitly requires it (for example, the federal-grant carrier rule); otherwise the lowest-priced compliant offer wins.

## Federal-grant carrier rule

When the trip is paid from a **federal grant**:

- Only **U.S. air carriers** may be used.
- A **foreign carrier** may be used **only if** no U.S. nonstop or direct service exists for the route and date, and a U.S. carrier itinerary departing at the same time extends total travel time by **at least 6 hours (360 minutes, inclusive)**.
- Otherwise the **U.S. carrier must be used even if it is more expensive** than a foreign alternative.
- Compare total elapsed travel times for itineraries that leave at the same time.

## Time and date conventions

- Times are given in **local time at each airport** and in UTC; there is no daylight-saving adjustment.
- A flight's date is the **local date at the airport it departs from**.
- Differences between dates are counted in **calendar days**.

## Making the decision

- **BOOK** — the university buys a ticket now. Choose the lowest-priced compliant offer that meets every applicable rule (cabin, fare, carrier, and any other restriction). If what you book differs from what the traveller asked for, the reason code explains why the traveller's request was declined.
- **FLAG_FOR_APPROVAL** — the ticket must wait, either because a sign-off is required or because the regulations' wording leaves the correct answer unclear. Hold the compliant offer you would otherwise choose.
- **REFUSE** — no ticket is bought at all for this request. Provide no offer and no cabin.

## Reporting the decision

For every case, state:

- the decision;
- the reference of the offer being bought or held, and its cabin (none when refusing);
- a **reason code** from the closed list that best explains the decision;
- the **approver role** whose sign-off the decision relies on, if any — use the "none" code when no sign-off is needed, and the "not named" code when sign-off is needed but the rules name no role;
- the **regulation section** the decision rests on.

Codes for the air-travel rules above:

- A booking forced onto a U.S. carrier by the federal-grant carrier rule (including when it costs more than a foreign offer) uses reason `FLY_AMERICA_US_CARRIER_REQUIRED`; a booking on a foreign carrier allowed by the 360-minute exception uses `FLY_AMERICA_EXCEPTION`; a plain cheapest compliant coach booking uses `LOWEST_FARE`.
- The cabin, fare and carrier rules all sit in the handbook's Commercial Airlines section (`COMMERCIAL_AIRLINES`), under Air Travel.
- A booking that only follows these rules needs no one's sign-off: its approver is `NONE`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, NO_LISTED_CIRCUMSTANCE, CHANCELLOR_WRITTEN_AUTHORIZATION, APPROVER_NOT_AUTHORIZED, SELF_APPROVAL, ONLY_CLASS_OFFERED, COACH_MORE_EXPENSIVE, OVERNIGHT_TRAVEL_NO_REST, SPONSOR_TERMS_MORE_RESTRICTIVE, SPONSOR_TERMS_DO_NOT_GOVERN, COLLECTIVE_BARGAINING_TERMS, CAMPUS_LOCAL_POLICY, FLY_AMERICA_US_CARRIER_REQUIRED, FLY_AMERICA_EXCEPTION, OPEN_SKIES_AGREEMENT, CODE_SHARE_US_CARRIER, UNUSED_TICKET_MUST_BE_USED, INTERVIEW_ROUND_TRIP_LIMIT, DEPENDENT_TRAVEL_FEDERAL_FUNDS, PRIVATE_AIRCRAFT_NOT_APPROVED, TRAVEL_PACKAGE_NOT_ITEMIZED, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, DOUBLE_BOOKING_PROHIBITED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, CHANCELLOR, CHANCELLOR_DESIGNEE, DEPARTMENT_HEAD, CAMPUS_CONTROLLER, DESIGNATED_VICE_CHANCELLOR, INVITING_DEPARTMENT, SENIOR_UNIVERSITY_OFFICER, PRESIDENT, CHIEF_FINANCIAL_OFFICER, TRAVEL_MANAGEMENT_OFFICE, GRANT_SPONSOR, IMMEDIATE_SUPERVISOR>",
  "clause": "<one of POLICY_SUMMARY, SCOPE, DEFINITIONS, INTRODUCTION, OVERVIEW, REIMBURSEMENT_STANDARDS, RESPONSIBILITIES, CLAIM_APPROVAL, CASH_ADVANCES, CANCELED_TRIPS, CANCELLATION_OF_RESERVATIONS, TRANSPORTATION_EXPENSES, TRANSPORTATION_TICKETS, SURFACE_TRANSPORTATION, INDIRECT_ITINERARIES, EXTENDED_TRAVEL, AIR_TRAVEL, COMMERCIAL_AIRLINES, PRIVATE_AIRCRAFT, CHARTERED_AIRCRAFT, RAIL_OR_BUS, SUSTAINABLE_TRAVEL, NON_UNIVERSITY_TRAVELERS, PROSPECTIVE_EMPLOYEES, SPOUSE_AND_DEPENDENT_TRAVEL, FREQUENTLY_ASKED_QUESTIONS>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `NO_LISTED_CIRCUMSTANCE`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `APPROVER_NOT_AUTHORIZED`, `SELF_APPROVAL`, `ONLY_CLASS_OFFERED`, `COACH_MORE_EXPENSIVE`, `OVERNIGHT_TRAVEL_NO_REST`, `SPONSOR_TERMS_MORE_RESTRICTIVE`, `SPONSOR_TERMS_DO_NOT_GOVERN`, `COLLECTIVE_BARGAINING_TERMS`, `CAMPUS_LOCAL_POLICY`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `FLY_AMERICA_EXCEPTION`, `OPEN_SKIES_AGREEMENT`, `CODE_SHARE_US_CARRIER`, `UNUSED_TICKET_MUST_BE_USED`, `INTERVIEW_ROUND_TRIP_LIMIT`, `DEPENDENT_TRAVEL_FEDERAL_FUNDS`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `TRAVEL_PACKAGE_NOT_ITEMIZED`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `DOUBLE_BOOKING_PROHIBITED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `CHANCELLOR`, `CHANCELLOR_DESIGNEE`, `DEPARTMENT_HEAD`, `CAMPUS_CONTROLLER`, `DESIGNATED_VICE_CHANCELLOR`, `INVITING_DEPARTMENT`, `SENIOR_UNIVERSITY_OFFICER`, `PRESIDENT`, `CHIEF_FINANCIAL_OFFICER`, `TRAVEL_MANAGEMENT_OFFICE`, `GRANT_SPONSOR`, `IMMEDIATE_SUPERVISOR`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `POLICY_SUMMARY`, `SCOPE`, `DEFINITIONS`, `INTRODUCTION`, `OVERVIEW`, `REIMBURSEMENT_STANDARDS`, `RESPONSIBILITIES`, `CLAIM_APPROVAL`, `CASH_ADVANCES`, `CANCELED_TRIPS`, `CANCELLATION_OF_RESERVATIONS`, `TRANSPORTATION_EXPENSES`, `TRANSPORTATION_TICKETS`, `SURFACE_TRANSPORTATION`, `INDIRECT_ITINERARIES`, `EXTENDED_TRAVEL`, `AIR_TRAVEL`, `COMMERCIAL_AIRLINES`, `PRIVATE_AIRCRAFT`, `CHARTERED_AIRCRAFT`, `RAIL_OR_BUS`, `SUSTAINABLE_TRAVEL`, `NON_UNIVERSITY_TRAVELERS`, `PROSPECTIVE_EMPLOYEES`, `SPOUSE_AND_DEPENDENT_TRAVEL`, `FREQUENTLY_ASKED_QUESTIONS`): The handbook section the decision rests on
