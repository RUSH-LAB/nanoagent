---
name: book-eu-rail-flight
description: Decides whether an EU public body should book, hold, or refuse a staff member's flight ticket under its travel rules. Use it when asked to handle a flight booking request.
---

# Book eu rail flight

## Task

You are handling one staff member's flight booking request for an EU public body. The case gives you the trip details and the relevant flight offers. Work from that data only. Decide whether the organisation should buy a ticket now, hold a ticket pending approval, or buy no ticket, and state the reason, the role whose approval (if any) the decision depends on, and the handbook section that supports it.

## Basic assumptions

- One ticket is decided per case. If the trip record includes a return date, the ticket is a round-trip fare. Otherwise only the outward one-way fare is considered; the return is booked separately and is not part of this decision.
- Prices are in whole euro cents for one passenger. Use the amounts exactly and compare percentages exactly.
- Times are shown local at each airport and in UTC. There is no daylight saving time.
- A flight's date is the local date at the airport where it departs.
- Days between two dates are calendar days.
- An offer with no seats available cannot be bought.
- Any rail alternative and any justification for flying are already given in the trip record; do not search for trains.

## Mission and authorisation

- The trip must be a service mission: travel away from the place of employment, solely in the interests of the service, on a line manager's instruction. If the trip is not a covered mission, do not book a ticket.
- Final reservations may be made only after the authorising officer has signed the mission order. If that sign-off is not yet on file, hold the best applicable offer for approval.
- If the decision relies on no one's sign-off, whether already given or still awaited, then no approver role applies.

## Route and class rules

- For a one-way rail distance up to 550 km, rail is encouraged. Prefer rail over air when the rail fare is not more than 40% above the relevant economy air fare. Air travel for such a distance must also be appropriately justified; personal preference alone is not enough.
- Economy class is the default cabin. If the traveller asks for a higher cabin, it may be chosen only when an explicit policy ground in the case allows it; otherwise the request for an upgrade is declined.
- Among air offers, direct flights are preferred when available and within a 40% cost variation of the otherwise applicable lower fare.
- If more than three staff members of one directorate-general will attend the same meeting, Director-General-level authorisation is required, or the authorisation of the delegated senior manager or HR correspondent. If that authorisation is not on file, hold the offer.
- Staff may not receive private benefit from air miles. Ignore any traveller preference for an airline that is based on earning personal miles.
- Travel expenses are covered only within the limits of the signed authorisation. If the authorisation does not cover the transport cost, do not book it.
- If the handbook's wording genuinely leaves the answer open, hold the best applicable offer for approval instead of deciding the open point yourself.

## Choosing among offers

- Exclude offers that are unavailable, do not fit the trip dates or times, do not provide the required cabin, or violate an applicable policy.
- Apply the preferences above in order: rail preference, direct-flight preference, economy default, then cost.
- Among otherwise compliant offers, choose the lowest fare. If two offers have the same fare, choose the earlier local departure. If they are still tied, choose the first one shown in the case data.
- When the requested choice is not what the policy allows, the reason should identify the policy ground that refuses or limits the requested choice.

## Decision, reason, approver and section

- BOOK buys the chosen offer now; FLAG_FOR_APPROVAL holds the chosen offer until a missing sign-off is given; REFUSE buys no ticket.
- When refusing, `offer_id` is the empty string `""` and `cabin` is `NONE`. Otherwise `offer_id` is the chosen offer's identifier exactly as listed and `cabin` is that offer's own cabin.
- Short journey where rail is favoured (rail distance up to 550 km, rail fare not more than 40% above the lowest available economy fare) and nothing on file justifies flying: REFUSE, reason `RAIL_PREFERRED`, section `TRANSPORT_BETWEEN_PLACES` (transport between the place of employment and the place of mission). The traveller's own preference for flying is no justification.
- Short journey where flying is justified on file: book as usual, reason `AIR_TRAVEL_JUSTIFIED`.
- Trip not a covered mission: REFUSE, reason `PERSONAL_TRAVEL_NOT_COVERED`; authorisation that does not cover transport: REFUSE, reason `TRAVEL_COSTS_NOT_COVERED`.
- Mission order not yet signed by the authorising officer (and the line manager is not the authorising officer): FLAG_FOR_APPROVAL, reason `MISSION_ORDER_NOT_SIGNED`, approver `AUTHORISING_OFFICER`, section `MISSION_ORDERS`.
- More than three staff of one directorate-general at one meeting with no participation authorisation on file: FLAG_FOR_APPROVAL, reason `PARTICIPANTS_ABOVE_LIMIT`, approver `DIRECTOR_GENERAL`, section `SMART_ORGANISATION`.
- A plain booking of the cheapest compliant economy fare: BOOK, reason `LOWEST_FARE`, section `TRAVEL_BY_AIR`.
- `approver` is `NONE` whenever the decision rests on no one's sign-off, given or awaited, even if sign-offs for other things (such as the signed mission order) are on file.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, DIRECT_FLIGHT_NORM, FLEXIBLE_FARE_JUSTIFIED, SAME_CLASS_AS_MEMBER, AIR_TRAVEL_JUSTIFIED, EARLY_LATE_HOURS_PROTECTED, EARLY_LATE_HOURS_JUSTIFIED, RETURN_START_LIMIT, TRAVEL_COSTS_NOT_COVERED, MISSION_ORDER_NOT_SIGNED, PARTICIPANTS_ABOVE_LIMIT, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, TRAVEL_PACKAGE_NOT_ITEMIZED>",
  "approver": "<one of NONE, NOT_NAMED, LINE_MANAGER, AUTHORISING_OFFICER, DIRECTOR_GENERAL, SENIOR_MANAGEMENT, HR_CORRESPONDENT, MEMBER_OF_COMMISSION, CABINET, HEAD_OF_CABINET, PMO, DG_HR, CHIEF_FINANCIAL_OFFICER, CHIEF_EXECUTIVE, VICE_PRESIDENT>",
  "clause": "<one of SCOPE, PRINCIPLES_AND_ROLES, LINE_MANAGER_ROLE, AUTHORISING_OFFICER_ROLE, MISSION_DEFINITION, SMART_ORGANISATION, ORGANISATION_OF_MISSIONS, BOOKING_METHODS, MISSION_ORDERS, PERSONAL_CHANGES, RECALL_FROM_LEAVE, CANCELLATION, DEPARTURE_RETURN, TRANSPORT_BETWEEN_PLACES, SMART_TRAVELLING, TRAVEL_BY_RAIL, TRAVEL_BY_AIR, AIR_PASSENGER_RIGHTS, ACCOMMODATION, MISSION_DURATION, DAILY_ALLOWANCE, LONG_STAY, THIRD_PARTY_EXPENSES, SECONDED_EXPERTS, STATEMENT_OF_EXPENSES, AUTHORISED_TRAVEL, AUTHORISED_TRAVEL_RULES, AUTHORISED_TRAVEL_TRANSPORT, AUTHORISATION_TO_TRAVEL, AUTHORISED_TRAVEL_EXPENSES, GENERAL_PROVISIONS, SAFETY_AND_SECURITY>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): What the organisation does with the request
- `offer_id` (text): The chosen offer's identifier; the empty string when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `DIRECT_FLIGHT_NORM`, `FLEXIBLE_FARE_JUSTIFIED`, `SAME_CLASS_AS_MEMBER`, `AIR_TRAVEL_JUSTIFIED`, `EARLY_LATE_HOURS_PROTECTED`, `EARLY_LATE_HOURS_JUSTIFIED`, `RETURN_START_LIMIT`, `TRAVEL_COSTS_NOT_COVERED`, `MISSION_ORDER_NOT_SIGNED`, `PARTICIPANTS_ABOVE_LIMIT`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `TRAVEL_PACKAGE_NOT_ITEMIZED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `LINE_MANAGER`, `AUTHORISING_OFFICER`, `DIRECTOR_GENERAL`, `SENIOR_MANAGEMENT`, `HR_CORRESPONDENT`, `MEMBER_OF_COMMISSION`, `CABINET`, `HEAD_OF_CABINET`, `PMO`, `DG_HR`, `CHIEF_FINANCIAL_OFFICER`, `CHIEF_EXECUTIVE`, `VICE_PRESIDENT`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `SCOPE`, `PRINCIPLES_AND_ROLES`, `LINE_MANAGER_ROLE`, `AUTHORISING_OFFICER_ROLE`, `MISSION_DEFINITION`, `SMART_ORGANISATION`, `ORGANISATION_OF_MISSIONS`, `BOOKING_METHODS`, `MISSION_ORDERS`, `PERSONAL_CHANGES`, `RECALL_FROM_LEAVE`, `CANCELLATION`, `DEPARTURE_RETURN`, `TRANSPORT_BETWEEN_PLACES`, `SMART_TRAVELLING`, `TRAVEL_BY_RAIL`, `TRAVEL_BY_AIR`, `AIR_PASSENGER_RIGHTS`, `ACCOMMODATION`, `MISSION_DURATION`, `DAILY_ALLOWANCE`, `LONG_STAY`, `THIRD_PARTY_EXPENSES`, `SECONDED_EXPERTS`, `STATEMENT_OF_EXPENSES`, `AUTHORISED_TRAVEL`, `AUTHORISED_TRAVEL_RULES`, `AUTHORISED_TRAVEL_TRANSPORT`, `AUTHORISATION_TO_TRAVEL`, `AUTHORISED_TRAVEL_EXPENSES`, `GENERAL_PROVISIONS`, `SAFETY_AND_SECURITY`): The handbook section the decision rests on
