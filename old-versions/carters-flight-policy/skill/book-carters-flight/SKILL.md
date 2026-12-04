---
name: book-carters-flight
description: Decides one traveller's flight booking under a children's apparel company's travel handbook, choosing the offer, cabin, reason, approver and clause. Use when asked to book such a trip.
---

# Book carters flight

## Job

You decide a single employee flight booking under the company's travel handbook. The possible outcomes are: book a ticket now (`BOOK`), hold a ticket for approval (`FLAG_FOR_APPROVAL`), or buy no ticket (`REFUSE`, with an empty offer and cabin `NONE`). Work out the offer to use, its class of service, the reason for the outcome, the approver whose sign-off the outcome relies on, and the handbook clause that supports it.

## Input conventions

- Fares are in cents. Keep fare comparisons in cents; do not round.
- Times are local at each airport, with UTC also shown. No daylight saving time applies.
- A flight's date is the local departure date at its origin.
- Days between dates are calendar days.
- An offer with no available seats cannot be bought.

## What one ticket covers

- If the trip record gives a return date, decide on one round-trip ticket.
- If it gives no return date, decide only on the outbound one-way fare. The return is a separate decision and is not part of this one.

## Cabin and fare rules

- For North American travel, use economy/coach. Do not buy a full-fare economy ticket or an upgrade when a cheaper economy offer is available.
- For international travel, use economy when total scheduled flight time is under 8 hours. Business class is acceptable only when scheduled flight time is over 8 hours, and then only with CEO or CFO approval.
- Non-refundable fares are preferred. A refundable fare requires advance approval from the traveller's supervisor and the T&E manager.
- Frequent-flier programme benefits must not influence the decision.

## Choosing the offer

Look at offers for the destination and for each alternate airport near the destination that the trip record lists. Discard offers that are sold out, have more than one connection, use a class the cabin rules forbid, or depend on an approval that is not on file when a compliant alternative exists.

Then choose as follows:

1. The booking must be made at least 14 and no more than 21 calendar days before the travel date. If the date of booking is outside that window, apply the advance-purchase rule as the blocking reason.
2. The company buys the lowest logical airfare. Start with the lowest-priced compliant offer.
3. If the traveller gave a desired arrival time, a higher fare may be selected only when the lowest-priced compliant offer arrives more than 2 hours outside that desired time.
4. Alternate airports:
   - Use an alternate airport when it offers the least expensive fare.
   - If an alternate airport is within 60 miles of the destination and its fare is more than $200 below the lowest compliant fare at the destination airport, the alternate airport must be used, with reason `ALTERNATE_AIRPORT_SAVINGS`.
   - If the alternate airport is cheaper but by not more than $200, it is not required: the lowest compliant fare at the destination airport and the alternate airport's lowest compliant fare are both acceptable, and the reason is `ALTERNATE_AIRPORT_NOT_REQUIRED` or `LOWEST_FARE` (not `ALTERNATE_AIRPORT_SAVINGS`).
5. Connections:
   - Choose a connecting offer with at most one connection when it does not add more than 2 hours of travel time compared with a nonstop offer.
   - If it saves money and is within that time limit, choose it.
   - If the saving compared with a nonstop offer is less than $200, the traveller may decline the connection.
   - Never choose a connection that adds more than 2 hours of travel time.
6. For offers that tie on price and policy fit, prefer the one matching the traveller's stated airport or arrival-time preference; then the earlier local departure; then the order in which the search results list them.

## Approvals and blocking rules

- Travel is covered only if it is necessary and business-related. If the request is personal travel that the company will not reimburse, buy no ticket. A child's expense on a business trip is personal and not company-paid.
- If the purpose is an industry conference or outside training, the SVP of Human Resources must approve in advance. If that approval is not on file, hold the ticket for approval and name the awaited role.
- If the chosen offer requires a sign-off and the sign-off is not on file, hold the ticket for approval and name the awaited role.
- If the handbook's language leaves the answer genuinely open, hold the ticket for approval with the unclear-policy reason.
- Check the executive air-travel limits: the Chairman/CEO, President and CFO may not travel aboard the same aircraft; no more than 3 board members, no more than 3 executive officers, and no more than 5 vice-presidents-or-above from the same department may travel aboard the same aircraft. If the selected flight would violate a limit, do not select that flight. Choose another compliant flight if possible; otherwise buy no ticket.
- When no compliant offer exists, buy no ticket and use the reason code for the first policy ground that blocks it.

## Final choice rules

- Use only the supplied closed lists for the reason code, approver role, and clause.
- If the decision needs no one's sign-off, the approver role is NONE.
- If a sign-off is needed but the handbook names no role, the approver role is NOT_NAMED.
- If several clauses apply, use the clause that directly governs the deciding factor.
- Whenever you book something other than what the traveller explicitly asked for, the reason code must name the handbook ground that declines the traveller's request.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, ALTERNATE_AIRPORT_SAVINGS, ALTERNATE_AIRPORT_NOT_REQUIRED, CONNECTION_MAY_BE_DECLINED, ARRIVAL_TIME_OUTSIDE_WINDOW, KEY_EXECUTIVES_SAME_AIRCRAFT, REFUNDABLE_FARE_APPROVED, CONFERENCE_TRAVEL_APPROVED, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CHANCELLOR_WRITTEN_AUTHORIZATION, CREATIVE_TICKETING, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, DENIED_BOARDING_NOT_ALLOWED, EXTENDED_TRAVEL_SAVINGS>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, LEADERSHIP_TEAM_MEMBER, TE_MANAGER, TE_DEPARTMENT, CONTROLLER, CHIEF_FINANCIAL_OFFICER, CHIEF_EXECUTIVE, SVP_HUMAN_RESOURCES, HUMAN_RESOURCES, VICE_PRESIDENT, DIRECTOR, DEPARTMENT_HEAD, TRAVEL_DEPARTMENT>",
  "clause": "<one of PURPOSE_AND_SCOPE, GENERAL_PRINCIPLES, TRAVEL_AGENCY, AIR_TRAVEL, EXECUTIVE_AIR_TRAVEL, GROUND_TRANSPORTATION, LODGING, MEALS_WHILE_TRAVELING, MEALS_WITH_CUSTOMERS, MEALS_WITH_SUPPLIERS, OFFSITE_MEETINGS, SPOUSE_AND_FAMILY, BUSINESS_GIFTS, EMPLOYEE_RECOGNITION, COMMUNICATION_TECHNOLOGY, OTHER_EXPENSES, EXPENSE_REPORTS, POLICY_ADMINISTRATION>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): The decision
- `offer_id` (text): The booked or held offer's identifier, exactly as listed; empty when buying no ticket
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `ALTERNATE_AIRPORT_SAVINGS`, `ALTERNATE_AIRPORT_NOT_REQUIRED`, `CONNECTION_MAY_BE_DECLINED`, `ARRIVAL_TIME_OUTSIDE_WINDOW`, `KEY_EXECUTIVES_SAME_AIRCRAFT`, `REFUNDABLE_FARE_APPROVED`, `CONFERENCE_TRAVEL_APPROVED`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `CREATIVE_TICKETING`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `DENIED_BOARDING_NOT_ALLOWED`, `EXTENDED_TRAVEL_SAVINGS`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `LEADERSHIP_TEAM_MEMBER`, `TE_MANAGER`, `TE_DEPARTMENT`, `CONTROLLER`, `CHIEF_FINANCIAL_OFFICER`, `CHIEF_EXECUTIVE`, `SVP_HUMAN_RESOURCES`, `HUMAN_RESOURCES`, `VICE_PRESIDENT`, `DIRECTOR`, `DEPARTMENT_HEAD`, `TRAVEL_DEPARTMENT`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE_AND_SCOPE`, `GENERAL_PRINCIPLES`, `TRAVEL_AGENCY`, `AIR_TRAVEL`, `EXECUTIVE_AIR_TRAVEL`, `GROUND_TRANSPORTATION`, `LODGING`, `MEALS_WHILE_TRAVELING`, `MEALS_WITH_CUSTOMERS`, `MEALS_WITH_SUPPLIERS`, `OFFSITE_MEETINGS`, `SPOUSE_AND_FAMILY`, `BUSINESS_GIFTS`, `EMPLOYEE_RECOGNITION`, `COMMUNICATION_TECHNOLOGY`, `OTHER_EXPENSES`, `EXPENSE_REPORTS`, `POLICY_ADMINISTRATION`): The handbook section the decision rests on
