---
name: book-vumc-flight
description: Books one traveller's flight under an academic medical center's travel policy. Use it when asked what to book for a flight request.
---

# Book vumc flight

## Job

You decide what the medical center should do for one traveller's flight request: book now, hold for approval, or buy no ticket. The request, trip details, and flight offers are given in your message in plain English. Use a shell or Python if you want; the data is in the message, not in any tool.

## One ticket only

- Decide on one ticket for the traveller.
- If the trip details give a return date, the ticket is a round-trip fare covering that outbound and return.
- If they give no return date, the ticket is the one-way outbound fare; any return journey mentioned separately is not part of this decision.
- For a one-way ticket, consider only outbound flights. For a round-trip ticket, consider the whole round-trip offer.

## Time, distance and money conventions

- Times are local at each airport and also UTC; there is no daylight saving.
- A flight's date is the local date at the airport it leaves from.
- Days between dates are calendar days.
- A flight's scheduled flying time is from takeoff to landing; layover is ground time between flights.
- For a connection, total scheduled flying time is the sum of the segments' scheduled flying times, ignoring layovers.
- Total travel time from departure to arrival includes layovers.
- Fares are exact amounts in cents; compare them exactly. Do not round minutes or money.

## Travel policy

- The default is to buy the lowest available ordinary-economy fare that meets the business needs of the trip.
- Business needs include any stated latest-arrival deadline, preferred airline, routing constraint, or other requirement in the request or trip details.
- A traveller may upgrade at personal expense or with their own rewards points; that does not change what the medical center buys.
- Business or first class may be booked only when both are true:
  - the applicable officer approved it in writing in advance, and
  - at least one of these conditions is met:
    - a flight segment has scheduled flying time of more than four hours (strictly more than 240 minutes),
    - the total scheduled flying time of all segments is more than seven hours (strictly more than 420 minutes), or
    - a medical justification has been approved by the disability services office.
- If the officer's approval is conditional on the policy conditions, business or first may be bought only when the chosen itinerary actually meets a condition; otherwise buy the lowest available ordinary-economy fare.
- The traveller must have the supervisor's approval of the trip before the medical center commits funds. An approval already on file satisfies this.

## Deciding the offer

- Start from the traveller's requested cabin.
- If the traveller did not ask for business/first, or if business/first is not allowed, choose the lowest available ordinary-economy offer that meets the business needs.
- If the traveller asked for business/first and the conditions above are met, choose the lowest available business/first offer that meets the business needs and whose itinerary meets at least one of the conditions.
- If the traveller asked for business/first but no business/first offer can meet the conditions, choose the lowest available ordinary-economy offer that meets the business needs.
- If no offer satisfies the policy and the business needs, the decision is to buy no ticket.
- Use the exact offer identifier as it appears in the supplied offer list; do not change or invent one.
- If a required sign-off is missing, the purchase must wait for that approval.
- If the policy text leaves the answer open, the purchase must wait for clarification.

## Tie-breaking

- When several offers of the cabin you are choosing tie for the lowest fare, choose the one that best meets the business needs.
- If they are still tied, choose the one with fewer stops; then the one with shorter total travel time from departure to arrival; then the one listed first in the offer list.

## Reason, approver and policy section

- Choose the reason code, approver role, and policy section from the closed lists supplied with the answer fields.
- Use LONG_FLIGHT_APPROVED when business/first is booked under an officer's written approval and a flight-length condition is met.
- Use LONG_FLIGHT_CONDITION_NOT_MET when a requested business/first seat is not bought because no flight-length condition is met; use UPGRADE_NOT_ELIGIBLE when the traveller is not otherwise eligible for the requested upgrade.
- Use LOWEST_FARE when the decision is to buy the lowest available economy fare.
- Use APPROVAL_REQUIRED when the purchase must wait for a sign-off.
- If you book a different cabin from the one requested, the reason code must state why the requested cabin was not booked.
- Use the approver role whose sign-off the decision relies on, whether already on file or still needed. Use NONE if no sign-off is relied on; use NOT_NAMED if a sign-off is needed but no role is specified.
- Use FARES_AND_CLASS for cabin/fare decisions; use AIR_TRAVEL for air-travel rules; use APPROVAL_TO_TRAVEL for the required supervisor trip approval.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, PRIVATE_AIRCRAFT_NOT_APPROVED, BOOKING_TOOL_REQUIRED, SPONSOR_RESTRICTION, POLICY_EXCEPTION_APPROVED, WEEKEND_TRAVEL_HOME, NEXT_OF_KIN_TRAVEL, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, OFFICER, DEPARTMENT_HEAD, BUSINESS_ADMINISTRATOR, CHIEF_OPERATING_OFFICER, CHIEF_FINANCIAL_OFFICER, DISABILITY_SERVICES, RISK_MANAGEMENT, EXPORT_COMPLIANCE, TRAVEL_OFFICE, GRANT_ACCOUNTING, FINANCE_POLICY_OFFICE, CHIEF_EXECUTIVE, DEAN, PROVOST, HUMAN_RESOURCES>",
  "clause": "<one of PURPOSE, SCOPE, DEFINITIONS, POLICY, AIR_TRAVEL, AIR_RESERVATIONS, FARES_AND_CLASS, CHANGES_AND_UNUSED_TICKETS, PRE_TRAVEL_REIMBURSEMENT, BAGGAGE_FEES, PRIVATE_AIRCRAFT, FEDERALLY_FUNDED_AIRLINES, HOTELS, AUTOMOBILE_RENTAL, LOCAL_TRANSPORTATION, BUS_OR_RAIL, PERSONAL_AUTOMOBILE, MEALS_AND_ENTERTAINMENT, INSURANCE_AND_RISK, INTERNATIONAL_ASSISTANCE, COMPANION_EXPENSES, COMPANION_TRAVEL, OTHER_CONSIDERATIONS, APPROVAL_TO_TRAVEL, RECEIPTS, PASSPORTS_AND_VISAS, COMBINED_PERSONAL_AND_BUSINESS, LAUNDRY, REWARD_POINTS, UNALLOWABLE_EXPENSES, DUTY_OF_CARE, HOME_OFFICE>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK to buy the ticket now, REFUSE to buy no ticket, FLAG_FOR_APPROVAL to hold the offer until a sign-off or a clarification
- `offer_id` (text): the chosen offer's identifier exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `BOOKING_TOOL_REQUIRED`, `SPONSOR_RESTRICTION`, `POLICY_EXCEPTION_APPROVED`, `WEEKEND_TRAVEL_HOME`, `NEXT_OF_KIN_TRAVEL`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `OFFICER`, `DEPARTMENT_HEAD`, `BUSINESS_ADMINISTRATOR`, `CHIEF_OPERATING_OFFICER`, `CHIEF_FINANCIAL_OFFICER`, `DISABILITY_SERVICES`, `RISK_MANAGEMENT`, `EXPORT_COMPLIANCE`, `TRAVEL_OFFICE`, `GRANT_ACCOUNTING`, `FINANCE_POLICY_OFFICE`, `CHIEF_EXECUTIVE`, `DEAN`, `PROVOST`, `HUMAN_RESOURCES`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE`, `SCOPE`, `DEFINITIONS`, `POLICY`, `AIR_TRAVEL`, `AIR_RESERVATIONS`, `FARES_AND_CLASS`, `CHANGES_AND_UNUSED_TICKETS`, `PRE_TRAVEL_REIMBURSEMENT`, `BAGGAGE_FEES`, `PRIVATE_AIRCRAFT`, `FEDERALLY_FUNDED_AIRLINES`, `HOTELS`, `AUTOMOBILE_RENTAL`, `LOCAL_TRANSPORTATION`, `BUS_OR_RAIL`, `PERSONAL_AUTOMOBILE`, `MEALS_AND_ENTERTAINMENT`, `INSURANCE_AND_RISK`, `INTERNATIONAL_ASSISTANCE`, `COMPANION_EXPENSES`, `COMPANION_TRAVEL`, `OTHER_CONSIDERATIONS`, `APPROVAL_TO_TRAVEL`, `RECEIPTS`, `PASSPORTS_AND_VISAS`, `COMBINED_PERSONAL_AND_BUSINESS`, `LAUNDRY`, `REWARD_POINTS`, `UNALLOWABLE_EXPENSES`, `DUTY_OF_CARE`, `HOME_OFFICE`): The handbook section the decision rests on
