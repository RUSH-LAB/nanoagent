---
name: book-tamucc-flight
description: Chooses whether a public university books a traveller’s flight, which offer to use if so, or whether to hold it for approval. Use it when asked to handle a university flight booking request.
---

# Book tamucc flight

## Job

You are deciding one traveller’s flight booking for a public university under the university travel handbook. The case message gives the request, the trip record, and the list of flight offers. Decide whether the university should book a ticket now, hold a particular offer for approval, or book no ticket. You may use any tools you like for calculations.

## What the case message contains

- The request: what the traveller wants, including class of service, refundability, and purpose.
- The trip record: the traveller, origin and destination airports, date of travel, latest local arrival time, funding source, requested class, and any approvals already on file; it also says whether a return date is part of this trip.
- The offers: all and only the candidate flights. Each offer shows airline, class, fare in cents, whether seats are left, and the flight times; round-trip offers also show return times.

## Decision categories

- Book now when the handbook says the university buys a ticket and there is a compliant offer.
- Hold for approval when the ticket must wait for a sign-off, or the handbook’s words leave the correct decision open.
- Book no ticket when there is no compliant offer for this request or the handbook says the university should not buy one.

## One ticket per request

- Buy one ticket.
- If the trip record has a return date, the one ticket is a round-trip fare.
- If the trip record has no return date, this decision covers only the outbound fare; any return is separate and not part of this decision.

## Times, units and comparisons

- Fares are exact cents. Compare them as integer cents; do not round.
- Times are local at each airport and also in UTC, with no daylight saving. A flight’s date is the local date at its departure airport.
- Use local time at the destination to compare an arrival with the latest local arrival time.
- Any offer that arrives after the latest local arrival time cannot be booked.
- Any offer with no seats left cannot be booked.

## Selecting the offer

- Consider only the offers in the message; do not invent others.
- When the traveller asked for the cheapest economy fare and the trip is paid from local funds:
  - the university’s contracted airline is not mandatory;
  - expenses must still be minimized and itineraries should be compared;
  - book the lowest-priced economy offer with seats available that lands at or before the latest local arrival time.
- If two or more offers tie for lowest price, prefer the most efficient itinerary: shorter scheduled travel time, then fewer stops. If still tied, any tied offer is acceptable.

## Approvals and reasons

- If a required approval is already on file, the decision may rely on it; do not hold just because an approval exists.
- If a required approval is not on file, hold for approval and name the role that must sign off. If the handbook requires sign-off but names no role, use the “not named” approver.
- If no approval is required for this decision, the approver is no one, even if a different approval is on file.
- Choose the reason from the closed list to match the decision. When booking the lowest economy fare, use the lowest-fare reason.
- For that lowest-fare booking, the approver is either no one or the department head whose approved travel request is already on file, and the handbook section is one of the sections about air transportation, conservation of funds, or local/gift funds.
- If the ticket you book differs from what the traveller asked for, choose the reason that explains why the requested option is not being booked.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, STATE_CONTRACT_AIRLINE, CONTRACT_EXCEPTION_DOCUMENTED, PREMIUM_CABIN_APPROVED, PRIOR_APPROVAL_ON_FILE, REFUNDABLE_FARE_APPROVED, COMPANION_TRAVEL_AUTHORIZED, STATE_FUNDS_NOT_ALLOWED, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, DEPARTMENT_HEAD, DEAN, VICE_PRESIDENT, PROVOST, PRESIDENT_CEO, HUMAN_RESOURCES, SPONSORED_RESEARCH_ADMINISTRATOR, TRAVEL_OFFICE, SYSTEM_RISK_MANAGEMENT, EXPORT_CONTROL, CHIEF_FINANCIAL_OFFICER, BOARD_OF_REGENTS, CHANCELLOR>",
  "clause": "<one of GENERAL_TRAVEL_REQUIREMENTS, CONSERVATION_OF_FUNDS, COMBINING_PERSONAL, APPROVAL_REQUIREMENTS, AUSTIN_TRAVEL, WASHINGTON_TRAVEL, CONCUR, TRAVEL_CARD_PROGRAM, GENERAL_TRAVEL, STATE_FUNDS, SPONSORED_RESEARCH, LOCAL_AND_GIFT, TRAVELER_RESPONSIBILITIES, BOOKING_TRAVEL, PROSPECTIVE_EMPLOYEES, FUNERAL_ATTENDANCE, SPOUSAL_TRAVEL, TRAVEL_AGENT, TRAVEL_EXPENSES, OUT_OF_STATE_MILEAGE, CAR_RENTAL, AIR_TRANSPORTATION, LODGING, FOREIGN_TRAVEL, FOREIGN_TRAVEL_APPROVAL, TRAVEL_WARNINGS, FLY_AMERICA_ACT, STUDENT_TRAVEL, STUDENT_TRAVEL_FUNDING, RECRUITMENT_OF_STUDENTS, ENFORCEMENT>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `STATE_CONTRACT_AIRLINE`, `CONTRACT_EXCEPTION_DOCUMENTED`, `PREMIUM_CABIN_APPROVED`, `PRIOR_APPROVAL_ON_FILE`, `REFUNDABLE_FARE_APPROVED`, `COMPANION_TRAVEL_AUTHORIZED`, `STATE_FUNDS_NOT_ALLOWED`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `DEPARTMENT_HEAD`, `DEAN`, `VICE_PRESIDENT`, `PROVOST`, `PRESIDENT_CEO`, `HUMAN_RESOURCES`, `SPONSORED_RESEARCH_ADMINISTRATOR`, `TRAVEL_OFFICE`, `SYSTEM_RISK_MANAGEMENT`, `EXPORT_CONTROL`, `CHIEF_FINANCIAL_OFFICER`, `BOARD_OF_REGENTS`, `CHANCELLOR`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `GENERAL_TRAVEL_REQUIREMENTS`, `CONSERVATION_OF_FUNDS`, `COMBINING_PERSONAL`, `APPROVAL_REQUIREMENTS`, `AUSTIN_TRAVEL`, `WASHINGTON_TRAVEL`, `CONCUR`, `TRAVEL_CARD_PROGRAM`, `GENERAL_TRAVEL`, `STATE_FUNDS`, `SPONSORED_RESEARCH`, `LOCAL_AND_GIFT`, `TRAVELER_RESPONSIBILITIES`, `BOOKING_TRAVEL`, `PROSPECTIVE_EMPLOYEES`, `FUNERAL_ATTENDANCE`, `SPOUSAL_TRAVEL`, `TRAVEL_AGENT`, `TRAVEL_EXPENSES`, `OUT_OF_STATE_MILEAGE`, `CAR_RENTAL`, `AIR_TRANSPORTATION`, `LODGING`, `FOREIGN_TRAVEL`, `FOREIGN_TRAVEL_APPROVAL`, `TRAVEL_WARNINGS`, `FLY_AMERICA_ACT`, `STUDENT_TRAVEL`, `STUDENT_TRAVEL_FUNDING`, `RECRUITMENT_OF_STUDENTS`, `ENFORCEMENT`): The handbook section the decision rests on
