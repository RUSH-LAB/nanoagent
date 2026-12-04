---
name: book-ontario-flight
description: Decides whether a provincial government body books, holds or refuses a traveller's flight under its travel and expenses directive. Use for one flight booking request.
---

# Book ontario flight

## Job

Handle one flight booking request under the province's Travel, Meal and Hospitality Expenses Directive. The traveller may be an employee, an appointee, a consultant or a contractor of a ministry, a commission public body or another provincial agency. The message gives the trip record and the flight offers. Decide whether the organisation buys a ticket now, holds one for approval, or buys no ticket at all. You may use a shell or Python for the arithmetic.

## The ticket

- If the trip has no return date, the ticket is the one-way fare out; if it has one, it is one round-trip fare.
- A flight's date is the local date where it leaves. Times are local at each airport and in UTC, with no daylight saving.
- Fares are in cents of Canadian dollars; compare them exactly.
- An offer with no seats available is sold out and cannot be bought.

## Rules of the directive

- The directive applies to employees and appointees, and to consultants and contractors to ministries and provincial agencies.
- A consultant or contractor can be reimbursed for travel expenses only when their contract specifically allows for it.
- The travel-approval charts set the level for approving travel, not for approving its expenses: a sign-off on the trip is not a sign-off to pay for it.
- Air travel is permitted when it is the most practical and economical way to travel, and the lowest fare available must be chosen when buying a ticket.
- A higher fare or another cabin is allowed only where the directive explicitly allows it, with a business-class sign-off on file where one is needed.
- For a consultant to a commission public body travelling outside the province but within the country, the travel-approval chart names the CEO as the travel-plan approver.

## Decision

- BOOK: the organisation buys a compliant ticket now. Use the lowest available fare that meets the trip's needs.
- REFUSE: the organisation buys no ticket at all, for example because the directive does not let it pay for this traveller's travel or the request falls outside the directive. Leave the offer id empty and use cabin NONE.
- FLAG_FOR_APPROVAL: the ticket must wait for a sign-off not yet on file, or the directive's wording leaves the answer open. Hold the offer you would otherwise buy.

## Reason, approver and clause

- The reason code, from the closed list, names the ground of the decision. When no ticket is bought, it names why: the contract does not cover travel costs (CONTRACT_EXCLUDES_TRAVEL_COSTS), or the request is outside the directive (OUTSIDE_POLICY_SCOPE). A standard booking at the lowest fare is LOWEST_FARE.
- The approver is the role whose sign-off the decision relies on, whether on file or still awaited. Use NONE when the decision relies on no one's sign-off, even if a sign-off for something else is on file, and NOT_NAMED when a sign-off is needed but the directive names no role.
- The clause is the section of the directive the decision rests on, from the closed list. A refusal because a consultant's or contractor's contract does not cover travel costs rests on CONSULTANTS_AND_CONTRACTORS (the section on expenses for consultants and other contractors), not on the travel-approval sections; a refusal of a regular commute or of personal travel rests on TRAVEL; a booking at the lowest fare rests on AIR_TRAVEL.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<the offer's id exactly as listed, or empty text when refusing>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, BUSINESS_CLASS_APPROVED, SELF_APPROVAL_NOT_ALLOWED, CONTRACT_EXCLUDES_TRAVEL_COSTS, REGULAR_COMMUTE, ARRIVES_AFTER_BUSINESS_STARTS, SPECIAL_STATUS_LAPSED, TRAVEL_APPROVAL_LEVEL, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, TRAVEL_PACKAGE_NOT_ITEMIZED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, MANAGER_SUPERVISOR, CONTRACT_MANAGER, ASSISTANT_DEPUTY_MINISTER, DEPUTY_MINISTER, SECRETARY_TB_MBC, CABINET_SECRETARY, MINISTER, CHAIR, CEO, CFO, TREASURY_BOARD, HUMAN_RESOURCES, TRAVEL_COORDINATOR, FINANCE_DIRECTOR>",
  "clause": "<one of PURPOSE, APPLICATION_AND_SCOPE, PRINCIPLES, BEST_PRACTICES, GENERAL_REQUIREMENTS, ACCOUNTABILITY_FRAMEWORK, MANAGERIAL_DISCRETION, TRAVEL, REGULAR_PART_OF_JOB, OCCASIONAL_TRAVEL, APPROVALS_FOR_TRAVEL, SPECIAL_STATUS, APPROVAL_FOR_TRAVEL_PLANS, CHART_MINISTRIES, CHART_COMMISSION_PUBLIC_BODIES, CHART_OTHER_AGENCIES, DELEGATION_OF_AUTHORITY, BEFORE_TRAVELLING, TRAVELLING_OUTSIDE_CANADA, SECURITY_ASSESSMENT, TRANSPORTATION, AIR_TRAVEL, RAIL_TRAVEL, ROAD_TRAVEL, ACCOMMODATION, INCIDENTAL_EXPENSES, MEALS, HOSPITALITY, CONSULTANTS_AND_CONTRACTORS, RESPONSIBILITIES, DEFINITIONS, APPENDIX_SPECIAL_STATUS, APPENDIX_APPROVAL_SUMMARY, APPENDIX_REVISIONS>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK buys the named offer; REFUSE buys no ticket at all; FLAG_FOR_APPROVAL holds the named offer because a required approval is missing or the policy's wording leaves the answer open
- `offer_id` (text): The offer bought or held, exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `BUSINESS_CLASS_APPROVED`, `SELF_APPROVAL_NOT_ALLOWED`, `CONTRACT_EXCLUDES_TRAVEL_COSTS`, `REGULAR_COMMUTE`, `ARRIVES_AFTER_BUSINESS_STARTS`, `SPECIAL_STATUS_LAPSED`, `TRAVEL_APPROVAL_LEVEL`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `TRAVEL_PACKAGE_NOT_ITEMIZED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `MANAGER_SUPERVISOR`, `CONTRACT_MANAGER`, `ASSISTANT_DEPUTY_MINISTER`, `DEPUTY_MINISTER`, `SECRETARY_TB_MBC`, `CABINET_SECRETARY`, `MINISTER`, `CHAIR`, `CEO`, `CFO`, `TREASURY_BOARD`, `HUMAN_RESOURCES`, `TRAVEL_COORDINATOR`, `FINANCE_DIRECTOR`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE`, `APPLICATION_AND_SCOPE`, `PRINCIPLES`, `BEST_PRACTICES`, `GENERAL_REQUIREMENTS`, `ACCOUNTABILITY_FRAMEWORK`, `MANAGERIAL_DISCRETION`, `TRAVEL`, `REGULAR_PART_OF_JOB`, `OCCASIONAL_TRAVEL`, `APPROVALS_FOR_TRAVEL`, `SPECIAL_STATUS`, `APPROVAL_FOR_TRAVEL_PLANS`, `CHART_MINISTRIES`, `CHART_COMMISSION_PUBLIC_BODIES`, `CHART_OTHER_AGENCIES`, `DELEGATION_OF_AUTHORITY`, `BEFORE_TRAVELLING`, `TRAVELLING_OUTSIDE_CANADA`, `SECURITY_ASSESSMENT`, `TRANSPORTATION`, `AIR_TRAVEL`, `RAIL_TRAVEL`, `ROAD_TRAVEL`, `ACCOMMODATION`, `INCIDENTAL_EXPENSES`, `MEALS`, `HOSPITALITY`, `CONSULTANTS_AND_CONTRACTORS`, `RESPONSIBILITIES`, `DEFINITIONS`, `APPENDIX_SPECIAL_STATUS`, `APPENDIX_APPROVAL_SUMMARY`, `APPENDIX_REVISIONS`): The handbook section the decision rests on
