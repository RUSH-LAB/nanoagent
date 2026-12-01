---
name: book-thornton-tomasetti-flight
description: Handles one traveller’s flight booking decision under an engineering firm’s travel policy. Use when asked whether to book, refuse, or flag a flight for approval.
---

# Book thornton tomasetti flight

## Job

You are deciding how to handle one traveller’s flight booking request for an engineering firm. The message gives the trip record and the flight offers in plain English; those are the only case data. Work the answer out yourself, using your own tools as you wish.

This is a single-ticket decision. If the trip record has a return date, the ticket is a round-trip fare and covers both directions. If there is no return date, the ticket is only the outbound one-way fare; the return is separate and not part of this decision. The booking is made today.

## Fares, times, and ordering

Fares are in cents. Compare fares exactly; do not round intermediate results. An offer with no seats available is sold out and cannot be booked or held.

Times are local at each airport and are also given in UTC, with no daylight saving. A flight’s date is its local departure date. A flight is overnight when its local departure date and local arrival date are different. Differences between dates are calendar days.

Use scheduled flying time, not total elapsed time, for the duration thresholds.

When choosing among compliant offers, take the cheapest compliant offer. If offers are tied for cheapest and the traveller asked for a cabin the policy allows, prefer that cabin; otherwise any tied offer may be chosen. The order of the offers in the message is not meaningful.

## Refusals

Buy no ticket when the traveller or the trip is personal travel, companion or family travel, or is otherwise outside what the policy reimburses. Also buy no ticket when no compliant offer exists.

For a refusal, choose the matching reason and the matching handbook section: personal travel, companion not covered, outside policy scope, or no compliant offer.

## Route rule

Book the lowest logical airfare unless the traveller asked for an alternate connection or a direct route that does not exceed one hundred twenty-five percent or one hundred dollars of the lowest airfare. The handbook does not say whether one test or both must pass, so test the cheapest requested alternate against both: at most one hundred twenty-five percent of the lowest airfare, and at most one hundred dollars above it.

- If it passes both tests, book it.
- If it fails both tests, book the lowest logical airfare instead and use the reason explaining that the alternate was too expensive.
- If it passes exactly one test, the handbook's words leave the answer open: hold the alternate as unclear policy text.
- If the traveller did not ask for a route, book the lowest logical airfare.

## Class of service

The default is the lowest available economy fare. Premium economy or a similar cabin is allowed only for a flight with scheduled time strictly more than six hours or an overnight flight, and only when the extra cost over economy is judged nominal, either in dollars or as a percentage of the economy fare.

Business or a similar cabin is allowed when any one of these conditions is met:

- the client reimburses the trip’s cost;
- the business fare is no more than ten percent above the lowest priced fare;
- disability or special needs are pre-approved by the supervisor;
- the upgrade saves the company money overall by avoiding subsistence costs, overtime, or lost productive time while waiting for economy;
- economy is sold out, the trip is urgent and cannot be postponed, and the supervisor has pre-approved the upgrade;
- the traveller pays the extra cost personally;
- the Managing Principal, or the Vice President when the trip is a project cost, has approved the upgrade, the extra cost is not judged excessive, the scheduled time is strictly more than eight hours, and either the trip is for a client meeting where seat location is needed for maximum rest or the traveller has a comparably long flight within the past thirty days;
- a Managing Principal has allowed a senior-management employee to upgrade at the Managing Principal’s discretion.

Any one condition is enough. “Comparably long” means the earlier flight was of the same general length; a short domestic flight does not count. Exactly eight hours is not “more than eight hours”, and exactly six hours is not “more than six hours.” First class is not allowed.

If the cabin the traveller asked for is allowed by these rules, book that cabin. If the traveller did not ask for a cabin, book the cheapest compliant cabin. If the traveller asked for a cabin the policy does not allow, book the cheapest compliant cabin and use the reason that explains why the request was declined.

## Approvals and unclear rules

Some exceptions require a sign-off. The roles are:

- supervisor, for the special-needs approval and for the sold-out, urgent approval;
- Managing Principal, for the long-flight business approval;
- Vice President instead of Managing Principal for that long-flight approval when the trip is a project cost;
- Managing Principal, for the senior-management discretionary upgrade.

If a required sign-off is not already on file, the decision is to wait: hold the offer the traveller wants and use the approval-required reason with the awaited role. If the required sign-off is already on file, book without waiting, and the approver is the role of that sign-off. If a sign-off is required but the policy names no role, use no named approver.

If the handbook’s words leave the answer genuinely open, wait: hold the offer the traveller wants and use the unclear-policy-text reason with no named approver. When the decision rests on no one’s sign-off, use no approver, even if a sign-off for something else is on file.

## Choosing the final answer

First check for a refusal. Then check whether a required sign-off is missing or the policy text is open; if so, decide to wait. Otherwise book the cheapest compliant offer. A compliant offer has seats available, is on an allowed route, and is in the cabin the traveller asked for if that cabin is allowed, or else is in the cheapest cabin the policy allows.

When you book something other than what the traveller asked for, choose the reason that explains why the request was declined. Choose the reason, approver role, and handbook section from the closed lists you are given, using the section the decision rests on: the class-of-service section for cabin decisions, the route section for routing decisions, and the personal-travel or not-reimbursable section for refusals.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, MANAGING_PRINCIPAL, VICE_PRESIDENT, OFFICE_DIRECTOR, PRACTICE_LEADER, DEPARTMENT_HEAD, PRINCIPAL, CONTROLLER, CHIEF_FINANCIAL_OFFICER, TRAVEL_MANAGER, CHIEF_EXECUTIVE>",
  "clause": "<one of SCOPE, RESPONSIBILITIES, ARRANGEMENTS, AIR_CLASS, AIR_ROUTE, STANDBY, FREQUENT_FLYER, CANCELLATIONS, LODGING, RENTAL_CAR, RAIL, MEALS, CREDIT_CARD, PERSONAL_TRAVEL, WORKING_LATE, EXPENSE_REPORTS, NOT_REIMBURSABLE>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): Buy the ticket now, buy none, or hold it for a sign-off or an unclear rule
- `offer_id` (text): The offer booked or held, exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `MANAGING_PRINCIPAL`, `VICE_PRESIDENT`, `OFFICE_DIRECTOR`, `PRACTICE_LEADER`, `DEPARTMENT_HEAD`, `PRINCIPAL`, `CONTROLLER`, `CHIEF_FINANCIAL_OFFICER`, `TRAVEL_MANAGER`, `CHIEF_EXECUTIVE`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `SCOPE`, `RESPONSIBILITIES`, `ARRANGEMENTS`, `AIR_CLASS`, `AIR_ROUTE`, `STANDBY`, `FREQUENT_FLYER`, `CANCELLATIONS`, `LODGING`, `RENTAL_CAR`, `RAIL`, `MEALS`, `CREDIT_CARD`, `PERSONAL_TRAVEL`, `WORKING_LATE`, `EXPENSE_REPORTS`, `NOT_REIMBURSABLE`): The handbook section the decision rests on
