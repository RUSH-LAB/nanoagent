---
name: book-goodman-flight
description: 'Decides one corporate flight booking under a travel policy: book, refuse or hold for approval, with the offer, cabin, reason code, approver and policy section.'
---

# Book goodman flight

- This skill handles a single flight booking request for a corporate traveller.  
- Given the trip details and a list of flight offers, you must decide whether the company books a ticket now, refuses to book any ticket, or holds a ticket pending approval.  
- You also must select the specific offer (if any), the cabin class, the reason code, the approver role (if relevant), and the policy clause that justifies the decision.

## Input Data

- The message contains a trip record: origin and destination airports, travel date, whether a return date exists, the traveller's requested departure time, requested cabin preference, purpose of travel, estimated trip cost, and any approvals already filed for this trip.  
- It also contains a list of flight offers. Each offer gives: the selling carrier or operator, the fare amount, the cabin class, whether seats are available, the departure and arrival times (local and UTC), the number of stops, the total flying time, and whether it is a one‑way or round‑trip fare.

## Determine the Ticket Type

- If the trip record includes a return date, the booking is for one round‑trip ticket. Otherwise, it is a one‑way ticket.  
- The decision applies only to that ticket. If a return date is not given, the return leg is not part of this decision and is handled separately later.

## Apply the Travel Policy Rules

### Lowest Logical Airfare

- The policy requires the lowest logical airfare: the cheapest offer that meets all of the following conditions:
  - The offer is available (has seats).
  - The departure time falls within a defined window around the requested departure time. The window allows a fixed number of minutes earlier and the same number of minutes later; a difference exactly at that boundary counts as inside.
  - The itinerary has no more than one stop. Non‑stop and one‑stop itineraries are treated the same.
- If more than one offer satisfies these conditions, select the one with the lowest fare.
- If no offer satisfies all conditions, then there is no compliant itinerary.

### Cabin Rules

- For domestic travel (within the United States, including Alaska and Hawaii), coach/economy class is always required.  
- For international travel, business class is permitted only on flight segments whose non‑stop flying time from origin to first destination exceeds a specified duration threshold (the policy’s long‑haul limit).  
- The traveller’s requested cabin is a preference, not a requirement. If the policy allows a lower cabin, you book the lower cabin even if the traveller asked for a higher one.  
- If the policy requires coach and the traveller asked for coach, that is fine.  
- If the traveller asked for coach but the policy allows a higher cabin, you still book coach unless the policy explicitly allows a higher cabin (it does not for domestic trips).

### Authorization and Approvals

- The policy requires approval for all travel before booking.  
- The approval table in the policy specifies the role (e.g., Manager, Director, Vice President, etc.) required for the estimated trip cost.  
- If the appropriate role’s signed approval is already on file (given in the trip record), then approval is satisfied.  
- If the required approval is not on file, the booking must be flagged for approval.  
- If the policy text leaves the decision open (ambiguous), flag the booking with an unclear‑policy reason.

## Make the Decision

- **BOOK** – Use this when a compliant offer exists (meets time window, stop limit, cabin rule, and availability) and the required approval is already on file. Book the cheapest compliant offer.  
- **FLAG_FOR_APPROVAL** – Use this when a compliant offer exists but the required approval is not on file, or when the policy wording is ambiguous and you must wait for a decision. Hold the cheapest compliant offer.  
- **REFUSE** – Use this when no compliant offer exists at all, or when the request falls outside the policy’s coverage (e.g., personal travel, companion not eligible). No ticket should be bought.

## Choose the Reason Code

- The reason code explains why the traveller’s exact request was not fulfilled or why the decision is what it is.  
- If you are booking a compliant offer simply because it is cheaper than the traveller’s preferred but non‑compliant option, use the reason code for “lowest logical airfare”.  
- If you decline a specific aspect of the request (e.g., requested cabin not allowed, requested time outside the window, too many stops), use the reason code that names that policy ground.  
- If you flag for approval due to a missing sign‑off, use the reason code for “approval required”. If the policy is unclear, use the reason code for “unclear policy text”.  
- If you refuse because no compliant offer exists, use the reason code for “no compliant offer” or another specific reason if applicable.

## Select the Approver Role

- If the decision relies on a sign‑off from the approval table, name that role.  
- Even if the sign‑off is already on file, you still name that role because the decision depends on it.  
- If no approval is needed (for example, when refusing), use “NONE”.  
- If an approval is needed but the policy does not name a specific role, use “NOT_NAMED”.

## Select the Handbook Section

- Identify the section of the travel policy that directly supports the decision. Pick it by what settled the outcome:
  - Booking a compliant offer chosen as the lowest logical airfare (approval on file) rests on the lowest-logical-airfare section, `LOWEST_LOGICAL_AIRFARE`.
  - A hold for a missing sign-off rests on the approval table, `TRAVEL_AUTHORIZATIONS`.
  - A requested cabin that is declined rests on the air-travel cabin rules (`AIR_REQUIREMENTS` or `AIR_TRAVEL`).
- Common sections:
  - The fare‑selection rules come from the “lowest logical airfare” section.
  - The cabin restrictions come from the “air travel” or “air requirements” sections.
  - The approval table comes from the “travel authorizations” section.
  - If the refusal is due to scope exclusions, use the section that defines coverage.

## Output

- Provide the decision (`BOOK`, `REFUSE`, or `FLAG_FOR_APPROVAL`), the offer identifier (if booking or flagging) and its cabin, the reason code, the approver role, and the policy clause. Use “NONE” where no value applies.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, DOMESTIC_COACH_REQUIRED, OUTSIDE_REQUESTED_TIME_WINDOW, TOO_MANY_STOPS, LATE_REQUEST_APPROVED, EXECUTIVE_UPGRADE_APPROVED, FIRST_CLASS_APPROVED, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, MANAGER, PROJECT_MANAGER, DIRECTOR, VICE_PRESIDENT, DIVISION_GENERAL_MANAGER, SENIOR_VICE_PRESIDENT, EXECUTIVE_VP, PRESIDENT_COO, CHIEF_EXECUTIVE, CHIEF_FINANCIAL_OFFICER, CONTROLLER, TRAVEL_DEPARTMENT, HUMAN_RESOURCES>",
  "clause": "<one of INTRODUCTION, GENERAL_PHILOSOPHY, SCOPE, DEFINITIONS, POLICY_GUIDELINES, EMPLOYEE_RESPONSIBILITY, POLICY_ENFORCEMENT, TRAVEL_AUTHORIZATIONS, PER_DIEM, TRAVEL_ARRANGEMENTS, TRAVEL_RESERVATIONS, AIR_TRAVEL, AIR_REQUIREMENTS, ADVANCE_PLANNING, AIR_UPGRADES, LOWEST_LOGICAL_AIRFARE, FREQUENT_FLYER, PRIVATE_AIRCRAFT, DENIED_BOARDING, CANCELLATIONS, EXCESS_BAGGAGE, LODGING, EXECUTIVE_TRAVEL, MEALS, NON_EMPLOYEE_TRAVEL, GROUP_MEETINGS>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `DOMESTIC_COACH_REQUIRED`, `OUTSIDE_REQUESTED_TIME_WINDOW`, `TOO_MANY_STOPS`, `LATE_REQUEST_APPROVED`, `EXECUTIVE_UPGRADE_APPROVED`, `FIRST_CLASS_APPROVED`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `MANAGER`, `PROJECT_MANAGER`, `DIRECTOR`, `VICE_PRESIDENT`, `DIVISION_GENERAL_MANAGER`, `SENIOR_VICE_PRESIDENT`, `EXECUTIVE_VP`, `PRESIDENT_COO`, `CHIEF_EXECUTIVE`, `CHIEF_FINANCIAL_OFFICER`, `CONTROLLER`, `TRAVEL_DEPARTMENT`, `HUMAN_RESOURCES`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `GENERAL_PHILOSOPHY`, `SCOPE`, `DEFINITIONS`, `POLICY_GUIDELINES`, `EMPLOYEE_RESPONSIBILITY`, `POLICY_ENFORCEMENT`, `TRAVEL_AUTHORIZATIONS`, `PER_DIEM`, `TRAVEL_ARRANGEMENTS`, `TRAVEL_RESERVATIONS`, `AIR_TRAVEL`, `AIR_REQUIREMENTS`, `ADVANCE_PLANNING`, `AIR_UPGRADES`, `LOWEST_LOGICAL_AIRFARE`, `FREQUENT_FLYER`, `PRIVATE_AIRCRAFT`, `DENIED_BOARDING`, `CANCELLATIONS`, `EXCESS_BAGGAGE`, `LODGING`, `EXECUTIVE_TRAVEL`, `MEALS`, `NON_EMPLOYEE_TRAVEL`, `GROUP_MEETINGS`): The handbook section the decision rests on
