---
name: book-blackbaud-flight
description: Decides one traveller's flight booking under Blackbaud's travel handbook, choosing the offer, cabin, reason, approver and handbook section. Use when asked to book a Blackbaud trip.
---

# Book blackbaud flight

## Job

Handle one traveller's flight request under the company's travel handbook. The message gives the trip record (traveller, route, dates, purpose, leadership-team membership, colleagues already ticketed on flights, sign-offs on file) and every flight offer on the route and date. Decide to book, flag for approval or refuse, and give the offer, cabin, reason code, approver and handbook clause. Fares are whole US cents. The traveller's own words may ask for something the policy does not allow; the policy decides.

## Handbook rules

- Domestic air purchases (both airports in the traveller's home country) are coach (economy) class regardless of flight time, booked on non-refundable tickets.
- All airline tickets are booked at the lowest available airfare. Connecting itineraries are preferred when they give the lowest fare, with no more than one plane change each way and no layover over 2 hours (120 minutes).
- Frequent-flyer choices may not add cost above that lowest fare.
- No more than three members of the Executive Leadership Team may travel together on the same flight; only the CEO can approve an exception. A leadership-team traveller may not take a flight that already carries three leadership-team colleagues.
- Only the outbound fare is decided when the record has no return date.

## Steps

1. Keep only offers with seats available, in the permitted cabin, non-refundable, with at most one plane change and every layover 120 minutes or less.
2. Remove any offer whose flight a rule bars, such as a flight that would put a fourth leadership-team member aboard.
3. Book the remaining offer with the lowest fare. When a rule bars the cheapest flight, this is the cheapest compliant offer on another flight; book it, do not flag it.
4. The cabin is the booked offer's own cabin.

## Reason, approver and clause

- Reason code: the rule the booking rests on. Booking the lowest compliant fare is `LOWEST_FARE`; when the leadership-team limit ruled out a cheaper flight, `TRAVELLER_LIMIT_PER_FLIGHT` is the reason.
- Approver: the role whose sign-off the decision relies on; `NONE` when it relies on nobody's sign-off. A booking at the lowest compliant fare relies on no one.
- Clause: the handbook section the decision rests on: `LOWEST_AIRFARE` for the lowest-fare rule, `DOMESTIC_CLASS` or `CLASS_OF_SERVICE` for the cabin, `TRAVELING_TOGETHER` for the leadership-team limit.
- When refusing, `offer_id` is empty and `cabin` is `NONE`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, DOUBLE_BOOKING_PROHIBITED, COMPANION_TRAVEL_AUTHORIZED, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CHANCELLOR_WRITTEN_AUTHORIZATION, CREATIVE_TICKETING, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, DENIED_BOARDING_NOT_ALLOWED, EXTENDED_TRAVEL_SAVINGS>",
  "approver": "<one of NONE, NOT_NAMED, MANAGER, DIRECTOR, VICE_PRESIDENT, SENIOR_VICE_PRESIDENT, CHIEF_EXECUTIVE, CHIEF_FINANCIAL_OFFICER, CONTROLLER, TRAVEL_DEPARTMENT, FINANCE_DEPARTMENT, ACCOUNTS_PAYABLE, HUMAN_RESOURCES>",
  "clause": "<one of SCOPE, RESPONSIBILITY, EXECUTIVE_SUMMARY, RESERVATIONS, TRAVEL_DESK, SPOUSE_COMPANION, TRAVELING_TOGETHER, PERSONAL_VACATION, RESTRICTED_COUNTRIES, AIR_TRAVEL_GENERAL, CLASS_OF_SERVICE, DOMESTIC_CLASS, INTERNATIONAL_CLASS, ADVANCE_PURCHASE, LOWEST_AIRFARE, PREFERRED_AIRLINES, FREQUENT_FLIER, CHANGES, DOUBLE_BOOKINGS, CANCELLATIONS, MISCELLANEOUS_FEES, ARRIVAL_LOUNGE, PERSONAL_CAR, NON_REIMBURSABLE, BILLABLE_TRAVEL>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): The decision
- `offer_id` (text): The booked or held offer's identifier, exactly as listed; empty when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `DOUBLE_BOOKING_PROHIBITED`, `COMPANION_TRAVEL_AUTHORIZED`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `CREATIVE_TICKETING`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `DENIED_BOARDING_NOT_ALLOWED`, `EXTENDED_TRAVEL_SAVINGS`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `MANAGER`, `DIRECTOR`, `VICE_PRESIDENT`, `SENIOR_VICE_PRESIDENT`, `CHIEF_EXECUTIVE`, `CHIEF_FINANCIAL_OFFICER`, `CONTROLLER`, `TRAVEL_DEPARTMENT`, `FINANCE_DEPARTMENT`, `ACCOUNTS_PAYABLE`, `HUMAN_RESOURCES`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `SCOPE`, `RESPONSIBILITY`, `EXECUTIVE_SUMMARY`, `RESERVATIONS`, `TRAVEL_DESK`, `SPOUSE_COMPANION`, `TRAVELING_TOGETHER`, `PERSONAL_VACATION`, `RESTRICTED_COUNTRIES`, `AIR_TRAVEL_GENERAL`, `CLASS_OF_SERVICE`, `DOMESTIC_CLASS`, `INTERNATIONAL_CLASS`, `ADVANCE_PURCHASE`, `LOWEST_AIRFARE`, `PREFERRED_AIRLINES`, `FREQUENT_FLIER`, `CHANGES`, `DOUBLE_BOOKINGS`, `CANCELLATIONS`, `MISCELLANEOUS_FEES`, `ARRIVAL_LOUNGE`, `PERSONAL_CAR`, `NON_REIMBURSABLE`, `BILLABLE_TRAVEL`): The handbook section the decision rests on
