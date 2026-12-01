---
name: book-fsd-africa-flight
description: 'Decides an FSD Africa flight booking request under its Travel and Expense Policy v4.0: book the compliant offer, refuse, or hold it for approval.'
---

# Book an FSD Africa flight

You are deciding one traveller’s flight booking request for a development finance organisation. The case’s message gives the trip record and the flight search. Apply the organisation’s Travel and Expense Policy v4.0 and make one decision: book, refuse, or hold for approval. You may use any computational tools you need.

## Coverage

This decision covers one ticket. The flight search is one-way. If the trip record gives a return date, the ticket would be one round-trip fare; otherwise the return is booked separately and is not part of this decision.

## Data conventions

- Fares are in British pence; compare pence directly.
- Times are local at each airport and in UTC, with no daylight saving. A flight’s date is the local date where it leaves.
- Days between dates are calendar days.
- An offer with no seats available cannot be bought.
- Colleagues already booked on the route and day are matched to an offer by the same carrier and local departure time.

## Trip record

The trip record states the traveller’s role and grade, whether they are an Executive Committee or Board member, origin and destination, travel date, when they must be at the destination, purpose, requested cabin, whether they asked for a refundable or changeable fare, earlier paid business flights, colleagues already booked, and approvals already on file.

## Cabin rules

- The default class is Economy.
- Use the requested cabin if it is within the permitted class; otherwise use the highest permitted class.
- If more than one permitted-class rule applies, use the most restrictive one.
- The traveller may choose a lower class than permitted.
- Count earlier paid Business flights in the trip record against the annual expected limits below.

### Maximum permitted class

- All flights within Africa: Economy.
- All consultant travel: Economy.
- Non-executive directors: Business, with an expected limit of no more than 3 Business flights per year.
- Executive directors: Business, with an expected limit of no more than 8 Business flights per year.
- Intercontinental flights of more than 7 hours for employees at grade 6 or above: Business.
- All flights to attend training: Economy, whatever the duration.
- Remote workers travelling to attend work events: Economy, whatever their country of residence.

### Long-flight rule

More than 7 hours is strict. A nonstop qualifies only when its duration exceeds 420 minutes. A connecting itinerary qualifies only when every flight on it exceeds 420 minutes. Premium Economy and Business are permitted on qualifying long flights.

### Other allowances

On flights longer than 4 hours, airport lounge access and Economy seats with extra legroom are allowable. Upgrades outside policy, lounge fees on shorter flights, and non-business travel expenses are not reimbursable.

## Selecting the offer

1. Determine the cabin to book using the cabin rules.
2. Exclude offers that are sold out or that do not arrive by the time the traveller must be at the destination.
3. Exclude offers above the permitted class.
4. Exclude any offer that would put more than three Executive Committee or Board members on the same flight, unless another reasonable flight is not possible. Add the traveller to the colleagues already booked on the same carrier and local departure time if the traveller is such a member.
5. If any remaining nonstop offer has seats and arrives by the required destination time, choose the cheapest such nonstop.
6. Otherwise choose the cheapest remaining connecting itinerary that arrives by the required destination time.
7. If no compliant ticket exists at all, refuse.

## Approvals and flags

- A fully flexible fare is permitted only in exceptional circumstances and only with advance approval from both the Director of Corporate Services and the Chief Financial Officer. If the traveller asked for such a fare and those approvals are not on file, hold the selected offer for approval.
- Travel from pillar budgets needs the pillar head’s approval. Staff and consultant trips routinely carry that approval on file; Board-director trips do not. If the decision needs an approval and it is not on file, hold the selected offer for approval.
- If the policy leaves doubt about the class, or an exception to the class limits would be needed, hold for approval rather than book.
- If no approval is needed and the selected offer is compliant, book it now.

## Decision and rationale

- Book: buy the selected offer and its cabin.
- Refuse: buy no ticket at all; use no offer and no cabin.
- Hold for approval: keep the selected offer and its cabin while an approval is awaited or the policy text leaves the answer open.
- Use the exact offer identifier and cabin from the search.
- Choose a reason code from the supplied list that names the policy ground for the decision. If the booked cabin is lower than the traveller requested, the reason code must explain why the request was declined.
- Choose an approver from the supplied list. If the decision relies on a sign-off, use the role whose sign-off it relies on, whether on file or awaited. If no sign-off is needed, use NONE even if another sign-off is on file. If a sign-off is needed but no role is named, use NOT_NAMED. If more than one role can be named, any of them is acceptable.
- Choose a clause from the supplied list that corresponds to the policy section the decision rests on. The handbook's sections map to clause values as: 3. Transportation is `TRANSPORTATION`; 3.1 Air Travel is `AIR_TRAVEL`; 6. Traveller Safety and Security is `SAFETY_AND_SECURITY`; 6.2 Group Travel is `GROUP_TRAVEL`; 2. Operating Principles and Practice is `OPERATING_PRINCIPLES`.
- Where several reason codes, approvers, or clauses fit the rule applied, any fitting value is acceptable; the decision, offer identifier, and cabin must be exact.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, DIRECT_FLIGHT_PREFERRED, FLEXIBLE_FARE_APPROVED, ECONOMY_CLASS_LIMIT, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, PILLAR_HEAD, LINE_MANAGER, DIRECTOR_CORPORATE_SERVICES, CHIEF_FINANCIAL_OFFICER, CHIEF_EXECUTIVE, BOARD_CHAIR, DIRECTOR_HR, OFFICE_ADMINISTRATOR, SUPERVISOR, VICE_PRESIDENT, TRAVEL_MANAGER>",
  "clause": "<one of POLICY_SUMMARY, DOCUMENT_CONTROL, POLICY_STATEMENT, OPERATING_PRINCIPLES, TRANSPORTATION, AIR_TRAVEL, RAIL_TRAVEL, TAXI_CAR_TRAVEL, ACCOMMODATION, ACCOMMODATION_GENERAL, MAJOR_CITIES, EXPENSES, HOTEL_COSTS, SUBSISTENCE, PHONE_CALLS, FOREIGN_CURRENCY, PASSPORT_RENEWAL, NON_REIMBURSABLE, BUSINESS_HOSPITALITY, STAFF_ENTERTAINMENT, SAFETY_AND_SECURITY, EMERGENCIES, GROUP_TRAVEL, VISAS_AND_MEDICAL, HEALTH_AND_SAFETY, CARBON_FOOTPRINT>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): The single decision
- `offer_id` (text): The exact offer identifier from the search; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `DIRECT_FLIGHT_PREFERRED`, `FLEXIBLE_FARE_APPROVED`, `ECONOMY_CLASS_LIMIT`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `PILLAR_HEAD`, `LINE_MANAGER`, `DIRECTOR_CORPORATE_SERVICES`, `CHIEF_FINANCIAL_OFFICER`, `CHIEF_EXECUTIVE`, `BOARD_CHAIR`, `DIRECTOR_HR`, `OFFICE_ADMINISTRATOR`, `SUPERVISOR`, `VICE_PRESIDENT`, `TRAVEL_MANAGER`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `POLICY_SUMMARY`, `DOCUMENT_CONTROL`, `POLICY_STATEMENT`, `OPERATING_PRINCIPLES`, `TRANSPORTATION`, `AIR_TRAVEL`, `RAIL_TRAVEL`, `TAXI_CAR_TRAVEL`, `ACCOMMODATION`, `ACCOMMODATION_GENERAL`, `MAJOR_CITIES`, `EXPENSES`, `HOTEL_COSTS`, `SUBSISTENCE`, `PHONE_CALLS`, `FOREIGN_CURRENCY`, `PASSPORT_RENEWAL`, `NON_REIMBURSABLE`, `BUSINESS_HOSPITALITY`, `STAFF_ENTERTAINMENT`, `SAFETY_AND_SECURITY`, `EMERGENCIES`, `GROUP_TRAVEL`, `VISAS_AND_MEDICAL`, `HEALTH_AND_SAFETY`, `CARBON_FOOTPRINT`): The handbook section the decision rests on
