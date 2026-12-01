---
name: book-alaska-flight
description: Processes a State of Alaska flight booking request, deciding between booking, refusal, or approval hold under AAM 60. Use when asked to handle a state travel flight.
---

# Book alaska flight

## Task Overview

You are given a single flight booking request for a State of Alaska department. The message contains a trip record and the available flight offers for the route and date you need. Your job is to decide whether the state should buy a ticket now, buy no ticket, or hold a ticket pending approval, and to choose the reason, the sign-off role, and the manual section that best support that decision.

## Ticket Scope

- Decide whether the booking is one-way or round-trip. Buy the one-way fare out, unless the trip record gives a return date for a round-trip ticket. If a return date is given, buy one round-trip fare. Otherwise the return is a separate booking and is not part of this decision.
- Fares are for one passenger, in whole cents.
- A flight’s date is the local date at its origin airport. Times are shown local at each airport and in UTC, with no daylight saving. Days between dates are calendar days.

## Fare Rules

- The state must buy the lowest ticket class fare on the most direct route that meets the business need.
- The state must also buy the best fare for that route; the best fare does not need to be refundable.
- An airline e-certificate issued from a reissued state ticket belongs to the state and must be used for future state travel on that airline. It reduces the state’s cost for a ticket on that airline.
- Compare offers by their effective cost after applying any such credit.
- If two offers have the same effective cost, prefer the one with fewer stops; if still tied, prefer the shorter total travel time.
- The Fly America Act's U.S.-carrier requirement applies only to federally funded or reimbursed travel, not to state-funded trips.

## Approvals

- All state travel must be approved in advance.
- Travel to the contiguous United States requires prior approval by the agency, the department’s commissioner or designee, and the Governor’s Office.
- The trip record shows which approvals are already on file.
- If all required approvals are on file and your decision relies on no further sign-off, no approver role applies.
- If a required approval is missing, or the manual’s wording leaves the answer open, the ticket must wait for approval.

## Decision

- Buy now when a compliant offer exists and all required approvals are on file.
- Buy nothing when no compliant offer exists or the request is outside the manual’s coverage.
- Hold for approval when a needed sign-off is missing or the policy text is genuinely ambiguous.

## Choosing the Supporting Codes

- Pick the reason from the closed list that most specifically explains why this decision was made.
- Pick the approver role whose sign-off this decision relies on, whether already on file or still needed. Use “none” when the decision relies on no one’s sign-off, even if other approvals are on file. Use “not named” only when a sign-off is needed but the manual names no role.
- Pick the manual section from the closed list that most directly supports the decision. Where the rules above come from:
  - the lowest ticket class fare, the best fare for the route and the state's e-certificates: AAM 60.050 Travel Purchase Policies (`PURCHASE_POLICIES`); what a ticket class is: the Ticket Class definition in AAM 60.020 (`TICKET_CLASS_DEFINITION`);
  - advance approval and the sign-offs travel needs: AAM 60.040 Travel Approvals (`TRAVEL_APPROVALS`), with its Pre-trip Approvals (`PRE_TRIP_APPROVALS`) and General Travel Approval Policies (`GENERAL_APPROVAL_POLICIES`) parts;
  - unused tickets and refunds for trips not taken: AAM 60.090 Unused Transportation and Accommodations (`UNUSED_TRANSPORTATION`).
- When buying or holding a ticket, give the chosen offer's exact offer identifier and its cabin. When buying nothing, leave the offer identifier empty ("") and use cabin NONE.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, LOWEST_CLASS_REQUIRED, LOWEST_CLASS_NOT_AVAILABLE, OTHER_CLASS_AUTHORIZED, COMPLIMENTARY_UPGRADE_ONLY, DAY_BEFORE_TRAVEL_ALLOWED, DAY_BEFORE_TRAVEL_NOT_ALLOWED, EXTRA_NIGHT_ALLOWED, EXTRA_NIGHT_NOT_ALLOWED, TRAVEL_TIME_EXCEPTION_APPROVED, PRIOR_APPROVAL_ON_FILE, TRIP_COST_WITHIN_APPROVAL, TRIP_COST_OVER_APPROVAL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CONTRACT_FARE_NOT_AVAILABLE, E_CERTIFICATE_FOR_STATE_TRAVEL, REFUNDABLE_TICKET_AGENCY_DECISION, TRIP_HOME_AUTHORIZED, TRIP_HOME_NOT_ELIGIBLE, TRAVELER_BUYS_PERSONAL_DEVIATION, LARGER_TRAVELER_SEATING, ACCESSIBILITY_ACCOMMODATION, SPOUSE_ALTERNATIVE, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, CREATIVE_TICKETING, SAME_CLASS_AS_CUSTOMER, CANDIDATE_TRIP_NOT_COVERED, LATE_BOOKING_EXPLAINED, CONNECTION_SAVINGS_REQUIRED, LOWER_FARE_NEAR_PREFERRED_TIME>",
  "approver": "<one of NONE, NOT_NAMED, AGENCY, COMMISSIONER_OR_DESIGNEE, GOVERNORS_OFFICE, SUPERVISOR, DIVISION_DIRECTOR, DEPARTMENT_OF_ADMINISTRATION, GOVERNORS_CHIEF_OF_STAFF, FINANCE_OFFICER, DIRECTOR_OF_FINANCE, DIVISION_OF_LABOR_RELATIONS, TRAVEL_COORDINATOR, VICE_PRESIDENT, CHIEF_FINANCIAL_OFFICER, MANAGING_PRINCIPAL, DEPARTMENT_CHAIR>",
  "clause": "<one of INTRODUCTION, DEFINITIONS, TICKET_CLASS_DEFINITION, E_TRAVEL, TRAVEL_MANAGEMENT_CONTRACT, TRAVEL_PURCHASE_PROCESS, FARE_INCREASES, TRAVEL_APPROVALS, PRE_TRIP_APPROVALS, GENERAL_APPROVAL_POLICIES, PURCHASE_POLICIES, PAYMENT_METHODS, TRAVELER_CONVENIENCE, UNUSED_TRANSPORTATION, AIRLINE_DELAYS, EXCESS_BAGGAGE, RENTAL_CARS, PRIVATELY_OWNED_VEHICLES, CHARTERS, HEALTH_AND_SAFETY, MEDICAL_CONDITIONS, CONTRACTS, REIMBURSEMENT, RECEIPTS, THIRD_PARTY, LODGING>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK to buy now, REFUSE to buy nothing, FLAG_FOR_APPROVAL to hold the offer for a sign-off or an unclear rule
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `LOWEST_CLASS_REQUIRED`, `LOWEST_CLASS_NOT_AVAILABLE`, `OTHER_CLASS_AUTHORIZED`, `COMPLIMENTARY_UPGRADE_ONLY`, `DAY_BEFORE_TRAVEL_ALLOWED`, `DAY_BEFORE_TRAVEL_NOT_ALLOWED`, `EXTRA_NIGHT_ALLOWED`, `EXTRA_NIGHT_NOT_ALLOWED`, `TRAVEL_TIME_EXCEPTION_APPROVED`, `PRIOR_APPROVAL_ON_FILE`, `TRIP_COST_WITHIN_APPROVAL`, `TRIP_COST_OVER_APPROVAL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CONTRACT_FARE_NOT_AVAILABLE`, `E_CERTIFICATE_FOR_STATE_TRAVEL`, `REFUNDABLE_TICKET_AGENCY_DECISION`, `TRIP_HOME_AUTHORIZED`, `TRIP_HOME_NOT_ELIGIBLE`, `TRAVELER_BUYS_PERSONAL_DEVIATION`, `LARGER_TRAVELER_SEATING`, `ACCESSIBILITY_ACCOMMODATION`, `SPOUSE_ALTERNATIVE`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `CREATIVE_TICKETING`, `SAME_CLASS_AS_CUSTOMER`, `CANDIDATE_TRIP_NOT_COVERED`, `LATE_BOOKING_EXPLAINED`, `CONNECTION_SAVINGS_REQUIRED`, `LOWER_FARE_NEAR_PREFERRED_TIME`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `AGENCY`, `COMMISSIONER_OR_DESIGNEE`, `GOVERNORS_OFFICE`, `SUPERVISOR`, `DIVISION_DIRECTOR`, `DEPARTMENT_OF_ADMINISTRATION`, `GOVERNORS_CHIEF_OF_STAFF`, `FINANCE_OFFICER`, `DIRECTOR_OF_FINANCE`, `DIVISION_OF_LABOR_RELATIONS`, `TRAVEL_COORDINATOR`, `VICE_PRESIDENT`, `CHIEF_FINANCIAL_OFFICER`, `MANAGING_PRINCIPAL`, `DEPARTMENT_CHAIR`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `DEFINITIONS`, `TICKET_CLASS_DEFINITION`, `E_TRAVEL`, `TRAVEL_MANAGEMENT_CONTRACT`, `TRAVEL_PURCHASE_PROCESS`, `FARE_INCREASES`, `TRAVEL_APPROVALS`, `PRE_TRIP_APPROVALS`, `GENERAL_APPROVAL_POLICIES`, `PURCHASE_POLICIES`, `PAYMENT_METHODS`, `TRAVELER_CONVENIENCE`, `UNUSED_TRANSPORTATION`, `AIRLINE_DELAYS`, `EXCESS_BAGGAGE`, `RENTAL_CARS`, `PRIVATELY_OWNED_VEHICLES`, `CHARTERS`, `HEALTH_AND_SAFETY`, `MEDICAL_CONDITIONS`, `CONTRACTS`, `REIMBURSEMENT`, `RECEIPTS`, `THIRD_PARTY`, `LODGING`): The handbook section the decision rests on
