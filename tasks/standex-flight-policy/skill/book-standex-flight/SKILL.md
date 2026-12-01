---
name: book-standex-flight
description: Decides one traveller's flight booking under a company travel handbook. Use it when a single flight request must be resolved from trip and fare data.
---

# Book standex flight

## Role and input
You are deciding how the company should handle one traveller's flight request. The message contains the trip record and the available flight offers. Use only that data. You may use a shell, Python, or other calculation tools; there is no external booking service to call.

## Decision
- `BOOK` when the company should buy a ticket now: name the offer to buy and its cabin class.
- `REFUSE` when the company should buy no ticket for this request: `offer_id` is an empty string and `cabin` is `NONE`.
- `FLAG_FOR_APPROVAL` when the ticket must wait for someone's sign-off, or when the handbook's wording leaves the answer open: name the offer to hold and its cabin class.
- If the chosen action is not what the traveller asked for, choose the reason that explains why the requested option was not booked.
- Choose the reason, the approver role, and the handbook section from the closed lists supplied for the decision. Use the "none" value where the list provides one and nothing applies. If a sign-off is needed but the handbook names no role, use the "not named" approver role.
- If a required sign-off is already recorded in the trip data, the ticket does not have to wait.
- If no sign-off is needed for this decision, use "none" for the approver even if the trip data shows some other approval.
- If the rules do not uniquely identify the offer to use, choose hold for approval.

## Reason and section
- A booking made because it is the lowest logical airfare gives the reason `LOWEST_FARE`; a choice between a nonstop and a connection may instead name the routing reason that decided it.
- The lowest-airfare, cabin, routing and ticket-approval rules are in the handbook's Airline Travel section (`AIRLINE_TRAVEL`); its Travel Management section (`TRAVEL_MANAGEMENT`) also requires the lowest airfare.

## Ticket scope
- This decision covers one ticket.
- If the trip record includes a return date, the ticket is one round-trip fare.
- If the trip record has no return date, the decision covers only the one-way outbound fare; the return is a separate booking and is not part of this decision.
- A flight's date is the local date at the airport where it departs. Times are local at each airport and also in UTC; no daylight saving is used. Days between dates are calendar days.
- Segment durations are the scheduled minutes shown.

## Fares and cabin class
- Keep fares in cents and durations in minutes as given; convert cents to dollars only when applying a dollar threshold.
- Consider only offers that still have seats available; an offer with no seats available cannot be bought.
- The traveller must receive the lowest logical airfare for the itinerary and needs they stated.
- If the traveller asked for economy, book the lowest logical economy fare.
- Economy is required on a flight when every segment is under 180 minutes.
- A flight with any segment of 180 minutes or more may be booked in premium economy.
- A flight with any segment of 600 minutes or more may be booked in business class.
- These higher cabins are options, not requirements.
- Upgrades are not reimbursable.

## Nonstop vs connecting
- When a nonstop/direct offer is more expensive than a connecting offer, choose the cheaper connecting offer if any of these tests holds:
  - The fare saving is $200 or more measured round-trip. For a one-way fare, compare twice the one-way saving.
  - The connecting offer's total elapsed time is no more than 2 hours longer than the nonstop/direct offer's total elapsed time.
  - The connecting offer's departure or arrival time is within 2 hours before or after the traveller's requested departure time.
- If none of those tests holds, the nonstop/direct offer is the lowest logical fare.
- If the traveller explicitly asked for a nonstop and rejected connections, book the cheapest fare that matches that request, even if a connecting offer is cheaper.

## Approvals
- If the total ticket price is $7,500 or more, prior supervisor approval is required.
- If that approval is already in the trip data, book; otherwise hold for approval.
- If the total ticket price is under $7,500, no approval is needed for the ticket price.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<the offer id, or empty when refusing>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, COMPANION_TRAVEL_AUTHORIZED, POLICY_EXCEPTION_APPROVED, TICKET_TOTAL_APPROVED, FLEXIBLE_FARE_JUSTIFIED, CHOSEN_AIRLINE_AT_LOWEST_FARE, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CHANCELLOR_WRITTEN_AUTHORIZATION, CREATIVE_TICKETING, PRIVATE_AIRCRAFT_NOT_APPROVED, DOUBLE_BOOKING_PROHIBITED, DENIED_BOARDING_NOT_ALLOWED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, MANAGER, DEPARTMENT_HEAD, GROUP_PRESIDENT, GROUP_VP_FINANCE, CHIEF_FINANCIAL_OFFICER, CHIEF_ADMINISTRATIVE_OFFICER, DIRECTOR_INTERNAL_AUDIT, DIRECTOR_RISK_MANAGEMENT, TRAVEL_AGENCY, VICE_PRESIDENT, CHIEF_EXECUTIVE, HUMAN_RESOURCES>",
  "clause": "<one of PURPOSE, SCOPE_OF_POLICY, POLICY_PRINCIPLES, RESPONSIBILITIES, ENFORCEMENT, TRANSPORTATION_EXPENSES, TRAVEL_MANAGEMENT, AIRLINE_TRAVEL, INTERNATIONAL_TRAVEL, TRAVEL_SAVINGS_INCENTIVE, ONLINE_BOOKING, EXCESS_LUGGAGE, AIR_UPGRADES, INFLIGHT_INTERNET, UNUSED_TICKETS, LOYALTY_PROGRAMS, RENTAL_CARS, TRAIN, SPOUSE_COMPANION, CORPORATE_CREDIT_CARD, AUTHORIZED_USAGE, CASH_ADVANCE, NON_REIMBURSABLE, SAFETY_TIPS, EXCEPTIONS>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): What the company does with the request
- `offer_id` (text): The offer to buy or hold, exactly as the search lists it; empty when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `COMPANION_TRAVEL_AUTHORIZED`, `POLICY_EXCEPTION_APPROVED`, `TICKET_TOTAL_APPROVED`, `FLEXIBLE_FARE_JUSTIFIED`, `CHOSEN_AIRLINE_AT_LOWEST_FARE`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `CREATIVE_TICKETING`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `DOUBLE_BOOKING_PROHIBITED`, `DENIED_BOARDING_NOT_ALLOWED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `MANAGER`, `DEPARTMENT_HEAD`, `GROUP_PRESIDENT`, `GROUP_VP_FINANCE`, `CHIEF_FINANCIAL_OFFICER`, `CHIEF_ADMINISTRATIVE_OFFICER`, `DIRECTOR_INTERNAL_AUDIT`, `DIRECTOR_RISK_MANAGEMENT`, `TRAVEL_AGENCY`, `VICE_PRESIDENT`, `CHIEF_EXECUTIVE`, `HUMAN_RESOURCES`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE`, `SCOPE_OF_POLICY`, `POLICY_PRINCIPLES`, `RESPONSIBILITIES`, `ENFORCEMENT`, `TRANSPORTATION_EXPENSES`, `TRAVEL_MANAGEMENT`, `AIRLINE_TRAVEL`, `INTERNATIONAL_TRAVEL`, `TRAVEL_SAVINGS_INCENTIVE`, `ONLINE_BOOKING`, `EXCESS_LUGGAGE`, `AIR_UPGRADES`, `INFLIGHT_INTERNET`, `UNUSED_TICKETS`, `LOYALTY_PROGRAMS`, `RENTAL_CARS`, `TRAIN`, `SPOUSE_COMPANION`, `CORPORATE_CREDIT_CARD`, `AUTHORIZED_USAGE`, `CASH_ADVANCE`, `NON_REIMBURSABLE`, `SAFETY_TIPS`, `EXCEPTIONS`): The handbook section the decision rests on
