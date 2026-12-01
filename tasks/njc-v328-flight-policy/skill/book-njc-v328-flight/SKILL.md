---
name: book-njc-v328-flight
description: Books a public-service employee's flight under the employer's travel directive, or holds or refuses the booking. Use when asked to decide a flight request.
---

# Book njc v328 flight

## Job

You are handling one flight-booking request for a public service employer. The case message gives the trip record and the flight offers for the route and date you need. Decide whether the employer books one ticket now, holds one ticket for approval, or buys no ticket for this request.

## What the decision covers

- The decision is for one ticket: the ticket for the traveller in the trip record.
- If the trip record has no return date, that ticket is the one-way outbound fare.
- If the trip record has a return date, the ticket is one round-trip fare covering both directions.
- A return trip that is not in the trip record is booked separately and is not part of this decision.

## Conventions

- Fares are in cents of Canadian dollars. Compare exact cents; do not round.
- Times are local at the airport they refer to, with UTC also shown. There is no daylight saving time.
- A flight's date is the local date at the airport it leaves. Count days between dates as calendar days.
- Use the offer identifiers exactly as written. An offer shown with no available seats cannot be bought.
- You may use your own calculation tools if you want to check the arithmetic.

## Fare and cabin rules

- Economy is the standard class. You must seek the lowest available fare appropriate to the particular itinerary and book as far in advance as possible.
- Choose the lowest-priced available economy offer for the required route and date, unless a specific rule in the case allows or requires another cabin.
- If the lowest-priced economy offer has no available seats, move to the next lowest-priced available economy offer.
- Business or executive class is authorized only when continuous air travel—from scheduled departure to arrival at the destination terminal, or to an overnight stop or equivalent layover if one occurs first—exceeds nine hours. If that condition is not met, do not book a business/executive-class seat.
- For an itinerary with an overnight stop or a layover equivalent to an overnight stop, count the continuous travel only up to that stop; do not count the whole itinerary.

## Authorization

- Government travel must be authorized in advance in writing (section `WRITTEN_AUTHORIZATION`).
- A blanket travel authority covers continuous or repetitive travel with no variation in terms. Any exception to its parameters requires the individual trip to be specifically approved before travel status, where possible (section `DEFINITIONS`, which defines the blanket travel authority).
- A blanket travel authority does not apply to a group of employees (section `DEFINITIONS`).
- The manager with delegated authority, in consultation with the employee and the immediate supervisor, decides whether the travel is necessary, makes sure arrangements comply with the directive, and authorizes travel, including blanket travel authorities.
- A hold because a group relies only on a blanket travel authority gives reason `APPROVAL_REQUIRED`, the manager with delegated authority as approver, and section `DEFINITIONS` or `WRITTEN_AUTHORIZATION`.

## Decision

- BOOK when the employer can buy a compliant ticket now under an existing written authority, including a valid blanket authority.
- FLAG_FOR_APPROVAL when the ticket must wait for someone's sign-off, or when the directive's words leave the answer open. This includes a group trip that relies only on a blanket travel authority, an exception to a blanket authority's parameters, or another missing specific approval. Hold the offer you would book if approved.
- REFUSE when the organization buys no ticket at all for this request, for example because the trip is outside the directive's scope, a rule bars the booking, or there is no compliant offer. Use no offer identifier and no cabin.

## Selecting the answer values

- When you book or hold an offer, use the identifier and cabin of the offer you chose.
- Pick the reason code from the supplied closed list that best explains the decision. When you book something other than what the traveller asked for, the reason code says why the request is declined.
- Pick the approver role whose sign-off the decision relies on, whether already on file or still awaited. Use the "none" value when no one's sign-off is relied on, even if a sign-off for something else is on file; use the "not named" value when a sign-off is needed but the handbook names no role.
- Pick the directive clause from the supplied closed list that the decision rests on.
- If two or more otherwise identical offers tie for the lowest compliant fare after applying all rules, choose the one listed first in the case message.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<the offer's id exactly as listed, or empty text when refusing>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, WEEKEND_TRAVEL_HOME, SPOUSE_ALTERNATIVE, NEXT_OF_KIN_TRAVEL, WEEKEND_TRIP_NOT_EARNED, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CHANCELLOR_WRITTEN_AUTHORIZATION, AGENCY_EXEMPTION_NOT_MET, CANDIDATE_TRIP_NOT_COVERED, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, MANAGER_DELEGATED_AUTHORITY, IMMEDIATE_SUPERVISOR, EMPLOYER, DEPUTY_HEAD, TRAVEL_COORDINATOR, NJC_EXECUTIVE_COMMITTEE, TREASURY_BOARD, ATTENDING_PHYSICIAN>",
  "clause": "<one of EFFECTIVE_DATE, APPLICATION, DEFINITIONS, EMPLOYER_AUTHORIZATION, WRITTEN_AUTHORIZATION, LOYALTY_PROGRAMS, RESPONSIBILITIES, SUPPLIERS, CANADA_USA_MODULE, CANADA_USA_REST_PERIODS, CANADA_USA_TRANSPORTATION, CANADA_USA_WEEKEND_HOME, CANADA_USA_WEEKEND_ALTERNATIVES, INTERNATIONAL_MODULE, INTERNATIONAL_REST_PERIODS, INTERNATIONAL_TRANSPORTATION, INTERNATIONAL_WEEKEND_HOME, INTERNATIONAL_WEEKEND_ALTERNATIVES, ESCORT_OFFICERS, NEXT_OF_KIN, EARLY_OR_LATE_RETURN, APPENDIX_C, APPENDIX_D, NJC_DECISION>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK buys the named offer; REFUSE buys no ticket at all; FLAG_FOR_APPROVAL holds the named offer because a required approval is missing or the policy's wording leaves the answer open
- `offer_id` (text): The offer bought or held, exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `WEEKEND_TRAVEL_HOME`, `SPOUSE_ALTERNATIVE`, `NEXT_OF_KIN_TRAVEL`, `WEEKEND_TRIP_NOT_EARNED`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `AGENCY_EXEMPTION_NOT_MET`, `CANDIDATE_TRIP_NOT_COVERED`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `MANAGER_DELEGATED_AUTHORITY`, `IMMEDIATE_SUPERVISOR`, `EMPLOYER`, `DEPUTY_HEAD`, `TRAVEL_COORDINATOR`, `NJC_EXECUTIVE_COMMITTEE`, `TREASURY_BOARD`, `ATTENDING_PHYSICIAN`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `EFFECTIVE_DATE`, `APPLICATION`, `DEFINITIONS`, `EMPLOYER_AUTHORIZATION`, `WRITTEN_AUTHORIZATION`, `LOYALTY_PROGRAMS`, `RESPONSIBILITIES`, `SUPPLIERS`, `CANADA_USA_MODULE`, `CANADA_USA_REST_PERIODS`, `CANADA_USA_TRANSPORTATION`, `CANADA_USA_WEEKEND_HOME`, `CANADA_USA_WEEKEND_ALTERNATIVES`, `INTERNATIONAL_MODULE`, `INTERNATIONAL_REST_PERIODS`, `INTERNATIONAL_TRANSPORTATION`, `INTERNATIONAL_WEEKEND_HOME`, `INTERNATIONAL_WEEKEND_ALTERNATIVES`, `ESCORT_OFFICERS`, `NEXT_OF_KIN`, `EARLY_OR_LATE_RETURN`, `APPENDIX_C`, `APPENDIX_D`, `NJC_DECISION`): The handbook section the decision rests on
