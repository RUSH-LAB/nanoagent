---
name: book-georgia-sao-flight
description: Chooses whether to book, hold, or decline one state employee's flight under the applicable travel policy. Use it when asked what to do with a flight request.
---

# Book georgia sao flight

## Your task

Decide what to do with one state employee's flight booking request for a state agency. The task message contains the trip record and the available flight offers; use only those facts. You may use a shell or Python to help with calculations.

Choose one action:
- Book a ticket now.
- Buy no ticket.
- Hold a ticket for approval.

The decision covers one ticket: the one-way fare out on the trip's departure date, unless the trip record gives a return date for a round-trip ticket, in which case it is one round-trip fare. Otherwise the return is booked separately and is not part of this decision.

## Fares, times, and availability

- Fares are in cents for one passenger, taxes included.
- Compare fares as whole cents; round nothing.
- Times are shown local at each airport and in UTC, with no daylight-saving adjustment.
- A flight's date is the local date at its departure airport.
- Days between dates are calendar days.
- Treat the booking date in the trip record as today.
- An offer with no available seats cannot be bought; ignore it.

## Credits from cancelled trips

- Credits from cancelled trips are state assets and must be used as soon as possible.
- A credit must be used for this traveller's next trip if the credit airline serves the destination.
- A credit is usable only for a flight departing on or before its expiry date.
- If a usable credit applies and that airline has an available offer, choose the lowest-priced available offer on that airline, even if another airline's listed fare is lower.
- If the credit airline has no available offer before the expiry date, ignore the credit.
- If multiple usable credits apply, use the one with the earliest expiry. If they expire on the same day, use the one that gives the lowest cost to the state; if still tied, use the one listed first.

## Choosing the fare

- The policy requires the lowest-priced airfare that meets the approved, most logical itinerary and is otherwise compliant.
- Take the traveller's request at face value. If the traveller asks for whatever the policy allows, book the compliant offer the policy requires.
- If the traveller asked for a specific feature, choose the lowest-priced available offer with that feature if one exists and the policy allows it.
- If no offer has the feature, or the policy does not allow it, choose the lowest-priced compliant offer and use the reason code that explains why the requested feature was declined.
- The default cabin is economy. Choose a higher cabin only when the case facts show a policy exception that permits it.
- If no available, compliant offer exists, buy no ticket.

## Holds and refusals

- Book now when a compliant offer exists and no further sign-off is needed.
- Buy no ticket when the trip is outside the policy's scope, is personal rather than state business, is not for someone the policy covers, or no compliant offer can be bought.
- Hold for approval when the correct purchase needs a sign-off that is not already on file, or when the policy wording leaves the decision open.
- A sign-off already on file can be sufficient; having one does not itself require a hold.

## Tie-breaking

If offers tie on the applicable fare after applying the credit rules:
1. Prefer the one that best matches the traveller's stated preferences.
2. Prefer a nonstop itinerary.
3. Prefer the shorter total travel time.
4. Prefer the earlier departure.
5. Prefer the offer listed first in the task message.

## Decision details

- Use the selected offer's identifier exactly as listed, with the cabin shown for that offer.
- When holding, keep the selected offer's identifier and cabin.
- When refusing, select no offer and no cabin.
- Choose the reason code, approver role, and policy clause from the closed lists below.
- The reason code names the rule that decided the choice: `LOWEST_FARE` when the lowest-priced compliant offer is booked and nothing else changed the choice, `AIRLINE_CREDIT_MUST_BE_USED` when a usable credit decided the airline, and the matching specific code when a traveller's requested feature or a policy exception decided it.
- The clause is the handbook section the decision rests on: `LOWEST_LOGICAL_AIRFARE` for the lowest-fare rule, `EXCHANGES` for the rule on using credits from cancelled or unused tickets.
- If the decision relies on a sign-off, use the role the policy names. If no role is named, use the "not named" option.
- If the decision relies on no one's sign-off, use the "none" option, even if a sign-off for something else is already on file.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<the selected offer's identifier, or empty text when refusing>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, HIGHER_CLASS_APPROVED, ABOVE_BUSINESS_PROHIBITED, CONNECTION_SAVINGS_REQUIRED, CONNECTION_NOT_REQUIRED, LOWER_FARE_NEAR_PREFERRED_TIME, REFUNDABLE_DIFFERENCE_WITHIN_LIMIT, AIRLINE_CREDIT_MUST_BE_USED, FLY_AMERICA_US_CARRIER_REQUIRED, COMBINED_TRIP_NO_ADDED_COST, COMBINED_TRIP_ADDED_COST, CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL, COMMUTING_NOT_REIMBURSABLE, LATE_BOOKING_EXPLAINED, PRIVATE_AIRCRAFT_NOT_APPROVED, NEXT_OF_KIN_TRAVEL, OPEN_SKIES_AGREEMENT, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, CREATIVE_TICKETING, SAME_CLASS_AS_CUSTOMER, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CANDIDATE_TRIP_NOT_COVERED>",
  "approver": "<one of NONE, NOT_NAMED, IMMEDIATE_SUPERVISOR, AGENCY_HEAD, HIGHER_LEVEL_AUTHORITY, PLANNING_BUDGET_OFFICE, STATE_ACCOUNTING_OFFICE, CHIEF_FINANCIAL_OFFICER, TRAVEL_MANAGEMENT_COMPANY, RISK_MANAGEMENT, VICE_PRESIDENT, DEPARTMENT_CHAIR>",
  "clause": "<one of INTRODUCTION, COMPLIANCE, GENERAL_PROVISIONS, ALL_TRAVEL_EXPENSES, APPROVAL_AUTHORIZATION, AGENCY_HEAD_APPROVAL, AIR_TRAVEL, AIR_BOOKING, LOWEST_LOGICAL_AIRFARE, CLASS_OF_TICKET, INTERNATIONAL_TRAVEL, ADVANCE_BOOKING, CONNECTING_FLIGHTS, CANCELLATIONS, EXCHANGES, BAGGAGE_CHARGES, OTHER_AIR_EXPENSES, PRIVATE_AIRCRAFT, MISCELLANEOUS_EXPENSES, PERSONAL_EXPENSES, COMBINING_PERSONAL_TRAVEL, MEDICAL_CONDITIONS, POLICY_EXCEPTIONS, INTERNATIONAL_APPENDIX, DEFINITIONS, AIRLINES_APPENDIX>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): Book now, buy no ticket, or hold for approval
- `offer_id` (text): The selected offer's identifier exactly as listed; empty text ("") when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `HIGHER_CLASS_APPROVED`, `ABOVE_BUSINESS_PROHIBITED`, `CONNECTION_SAVINGS_REQUIRED`, `CONNECTION_NOT_REQUIRED`, `LOWER_FARE_NEAR_PREFERRED_TIME`, `REFUNDABLE_DIFFERENCE_WITHIN_LIMIT`, `AIRLINE_CREDIT_MUST_BE_USED`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `COMBINED_TRIP_NO_ADDED_COST`, `COMBINED_TRIP_ADDED_COST`, `CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL`, `COMMUTING_NOT_REIMBURSABLE`, `LATE_BOOKING_EXPLAINED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `NEXT_OF_KIN_TRAVEL`, `OPEN_SKIES_AGREEMENT`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `CREATIVE_TICKETING`, `SAME_CLASS_AS_CUSTOMER`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CANDIDATE_TRIP_NOT_COVERED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `IMMEDIATE_SUPERVISOR`, `AGENCY_HEAD`, `HIGHER_LEVEL_AUTHORITY`, `PLANNING_BUDGET_OFFICE`, `STATE_ACCOUNTING_OFFICE`, `CHIEF_FINANCIAL_OFFICER`, `TRAVEL_MANAGEMENT_COMPANY`, `RISK_MANAGEMENT`, `VICE_PRESIDENT`, `DEPARTMENT_CHAIR`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `COMPLIANCE`, `GENERAL_PROVISIONS`, `ALL_TRAVEL_EXPENSES`, `APPROVAL_AUTHORIZATION`, `AGENCY_HEAD_APPROVAL`, `AIR_TRAVEL`, `AIR_BOOKING`, `LOWEST_LOGICAL_AIRFARE`, `CLASS_OF_TICKET`, `INTERNATIONAL_TRAVEL`, `ADVANCE_BOOKING`, `CONNECTING_FLIGHTS`, `CANCELLATIONS`, `EXCHANGES`, `BAGGAGE_CHARGES`, `OTHER_AIR_EXPENSES`, `PRIVATE_AIRCRAFT`, `MISCELLANEOUS_EXPENSES`, `PERSONAL_EXPENSES`, `COMBINING_PERSONAL_TRAVEL`, `MEDICAL_CONDITIONS`, `POLICY_EXCEPTIONS`, `INTERNATIONAL_APPENDIX`, `DEFINITIONS`, `AIRLINES_APPENDIX`): The handbook section the decision rests on
