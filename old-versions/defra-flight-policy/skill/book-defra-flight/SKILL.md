---
name: book-defra-flight
description: Handles a UK government traveller's flight booking request under departmental travel policy. Use when deciding whether to book, hold, or refuse a flight.
---

# Book defra flight

## Role

You are handling one traveller's flight booking for a UK government department under its travel and subsistence policy. The message gives the trip record and the flight offers. Decide whether the department books a ticket now, books nothing, or holds a ticket for approval.

## What one decision covers

This case covers one traveller and one ticket. If the trip record gives a return date, the decision is for one round-trip fare. Otherwise the decision is for the one-way outward fare; any return journey is booked separately and is not part of this decision.

## Conventions

- Use the fares as quoted; they are all in the same minor currency unit, so compare them directly as integers.
- An offer shown as sold out cannot be bought.
- Times are local at each airport and are also given in UTC; there is no daylight saving.
- A flight's date is the local date at its departure airport.
- Days between dates are calendar days.
- Do not add time for travel to or from an airport.
- For a nonstop flight, use its scheduled duration as the journey length.

## Policy rules

- All air travel requires prior approval from a manager or approver. If that approval is already recorded, the condition is met; otherwise the booking must wait for it.
- Select the lowest practical fare within the permitted class of travel.
- For journeys shorter than 5 hours, economy is the only permitted class.
- For journeys between 5 and 10 hours, business class may be bought only when one of these applies:
  - no economy seat is available and the timing or date of the journey cannot be changed;
  - the traveller must work immediately on arrival;
  - disability or medical grounds apply.
- For journeys over 10 hours, business class may be bought only with approval from a manager or approver.
- First class is banned, except that an overseas flight's "first" class may be treated as business class when it is business class in nature and the flight has no genuine business class.
- Travel outside policy should be avoided where possible; in exceptional circumstances, prior approval should be sought from line management.
- The handbook does not say whether a journey of exactly 5 hours falls inside the "between 5 and 10 hours" band; those words leave the answer open.

## Choosing the offer

- Ignore sold-out offers.
- Determine the permitted class of travel using the policy rules.
- If the traveller requested a higher class that is not permitted, book the lowest-priced available compliant class instead, and choose a reason code that explains why the requested class was declined.
- If the policy permits the requested class, choose the lowest-priced available offer in that class that meets any fixed timing or date requirements.
- If no compliant offer exists, the department buys no ticket.

## Decision

- BOOK when the department can buy a compliant ticket now, including when the required approval is already on file.
- REFUSE when the department buys no ticket at all; use an empty offer identifier and no class of travel.
- FLAG_FOR_APPROVAL when the ticket must wait for a sign-off, or because the handbook wording leaves the answer open; hold the offer that would be booked once the matter is resolved.

## Reason code, approver, and clause

- Use the supplied reason code that best explains the decision. Use the reason code for approval required when the decision waits on a sign-off, and the reason code for unclear policy text when the handbook wording leaves the answer open.
- The approver is the role whose sign-off the decision relies on, whether already recorded or still awaited. Use the value meaning "none" when the decision relies on no one's sign-off, even if a different sign-off is on file. Use the value meaning "not named" when a sign-off is needed but the handbook names no role.
- Choose the handbook clause that contains the rule the decision rests on.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, DOMESTIC_AIR_NOT_PERMITTED, POLICY_EXCEPTION_APPROVED, WORK_ON_ARRIVAL, FIRST_CLASS_BANNED, FIRST_AKIN_TO_BUSINESS, TRAVELLER_SAFETY, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER, COMPANION_TRAVEL_AUTHORIZED, CHOSEN_AIRLINE_AT_LOWEST_FARE, FLEXIBLE_FARE_JUSTIFIED>",
  "approver": "<one of NONE, NOT_NAMED, MANAGER, DIRECTOR, DEPUTY_DIRECTOR, BUDGET_HOLDER, SENIOR_CIVIL_SERVICE, FINANCE_DIRECTOR, CHIEF_OPERATING_OFFICER, FINANCE_TEAM, SHARED_SERVICES, TRAVEL_AGENCY, VICE_PRESIDENT, CHIEF_EXECUTIVE, HUMAN_RESOURCES>",
  "clause": "<one of INTRODUCTION, PURPOSE, OWNERSHIP, SCOPE, PRINCIPLES, INDIVIDUAL_RESPONSIBILITIES, MANAGER_RESPONSIBILITIES, SHARED_SERVICES_RESPONSIBILITIES, SUSTAINABILITY, TRAVEL_INITIATION, SOURCING, RAIL_AND_AIR, AIR, RAIL_CLASS, RAILCARDS, OYSTER_CARDS, MILEAGE, TAXIS, CAR_TRAVEL, CAR_HIRE_ACCIDENTS, SUBSISTENCE, HOTEL_RATES, LODGING, FOREIGN_TRAVEL, FRIENDS_AND_FAMILY, TIPS, ALCOHOL, TELEPHONE, INCIDENTALS, AMENDMENTS>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`)
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `DOMESTIC_AIR_NOT_PERMITTED`, `POLICY_EXCEPTION_APPROVED`, `WORK_ON_ARRIVAL`, `FIRST_CLASS_BANNED`, `FIRST_AKIN_TO_BUSINESS`, `TRAVELLER_SAFETY`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`, `COMPANION_TRAVEL_AUTHORIZED`, `CHOSEN_AIRLINE_AT_LOWEST_FARE`, `FLEXIBLE_FARE_JUSTIFIED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `MANAGER`, `DIRECTOR`, `DEPUTY_DIRECTOR`, `BUDGET_HOLDER`, `SENIOR_CIVIL_SERVICE`, `FINANCE_DIRECTOR`, `CHIEF_OPERATING_OFFICER`, `FINANCE_TEAM`, `SHARED_SERVICES`, `TRAVEL_AGENCY`, `VICE_PRESIDENT`, `CHIEF_EXECUTIVE`, `HUMAN_RESOURCES`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `PURPOSE`, `OWNERSHIP`, `SCOPE`, `PRINCIPLES`, `INDIVIDUAL_RESPONSIBILITIES`, `MANAGER_RESPONSIBILITIES`, `SHARED_SERVICES_RESPONSIBILITIES`, `SUSTAINABILITY`, `TRAVEL_INITIATION`, `SOURCING`, `RAIL_AND_AIR`, `AIR`, `RAIL_CLASS`, `RAILCARDS`, `OYSTER_CARDS`, `MILEAGE`, `TAXIS`, `CAR_TRAVEL`, `CAR_HIRE_ACCIDENTS`, `SUBSISTENCE`, `HOTEL_RATES`, `LODGING`, `FOREIGN_TRAVEL`, `FRIENDS_AND_FAMILY`, `TIPS`, `ALCOHOL`, `TELEPHONE`, `INCIDENTALS`, `AMENDMENTS`): The handbook section the decision rests on
