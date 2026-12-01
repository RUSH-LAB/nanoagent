---
name: book-idi-flight
description: Handles one traveller's flight booking under an organisation's travel handbook, deciding whether to book, refuse, or hold for approval. Use it when asked what to do for a flight request.
---

# Book idi flight

## Your task
Handle one traveller's flight booking request for an intergovernmental development organisation. The message contains the request, the trip record, and the available flight offers. Apply the organisation's travel handbook and decide whether to buy a ticket now, buy no ticket, or hold a ticket for approval. You may use a shell or Python for calculations.

## What the decision covers
The decision covers one ticket only. If the trip record gives a return date, that ticket is a round-trip fare. If it does not, the decision covers only the outward one-way fare; the return, if any, is booked separately and is not part of this decision.

## Conventions
- Times are shown local at each airport and in UTC, with no daylight saving.
- A flight's date is the local date at the airport where it departs.
- Days between dates are calendar days.
- Fares are in cents of Norwegian kroner for one passenger.
- An offer whose seats are unavailable is sold out and cannot be bought.

## Air travel policy
- Choose the most direct and economical route.
- Economy class is the default.
- An above-economy class may be authorised only when the traveller requested it, a signed exemption is on file, and the flight qualifies for the exemption.
- A flight qualifies for an above-economy exemption only if one leg lasts more than six hours or the total journey lasts more than nine hours, and the itinerary includes overnight flying during the policy's overnight window.
- The per-leg condition uses the scheduled duration of the single leg; the total-journey condition uses the time from first departure to last arrival, and when that time is nine hours or less it is not more than nine hours.
- If the flight does not meet these conditions, an exemption signed subject to the flight qualifying does not apply, and the traveller flies economy.

## Making the decision
- Buy a ticket now when the policy allows it: choose an available offer that satisfies the policy and use that offer's identifier and its travel class.
- Buy no ticket when the organisation buys no ticket: use no offer identifier and the travel class NONE.
- Hold for approval when a sign-off is needed or the handbook leaves the answer open: choose an available offer to hold and use that offer's identifier and its travel class.
- If the travel class you choose differs from what the traveller asked for, choose a reason code that explains why their request was not followed.
- If a requested above-economy class is declined because the flight does not qualify, use reason code UPGRADE_NOT_ELIGIBLE or LONG_FLIGHT_CONDITION_NOT_MET and handbook section COMMERCIAL_AIR or COMMERCIAL_TRANSPORTATION. The approver may be NONE even if approvals are on file.
- Every decision must include the required reason, approver, and section values from their supplied lists. The approver is the role whose sign-off the decision relies on, whether already on file or still awaited. If it relies on no one's sign-off, use NONE, even if a sign-off for something else is on file. If a sign-off is needed but the handbook names no role, use NOT_NAMED.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, CABIN_EXEMPTION_AUTHORIZED, COURSE_TRAVEL_ECONOMY, VACATION_SEGMENT_ECONOMY, NEXT_OF_KIN_TRAVEL, DIRECT_ECONOMICAL_ROUTE, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER, TICKET_TOTAL_APPROVED, CHOSEN_AIRLINE_AT_LOWEST_FARE, TRAVEL_PACKAGE_NOT_ITEMIZED>",
  "approver": "<one of NONE, NOT_NAMED, ASSISTANT_DIRECTOR_GENERAL, DEPUTY_DIRECTOR_GENERAL, DIRECTOR_GENERAL, BOARD_CHAIR, TRAVEL_AGENCY, CHIEF_FINANCIAL_OFFICER, HUMAN_RESOURCES, VICE_PRESIDENT, SUPERVISOR>",
  "clause": "<one of VERSION_DETAILS, INTRODUCTION, AREA_OF_APPLICATION, ROLES_RESPONSIBILITIES, GUIDING_PRINCIPLES, DEFINITIONS, GENERAL_CONDITIONS, PRE_AUTHORISATION, TRANSPORT_AUTHORISATION, COMMERCIAL_TRANSPORTATION, COMMERCIAL_AIR, PRIVATE_CAR, TRAIN_BUS, ACCOMMODATION_MEALS, PERSONAL_TRAVEL_VACATION, SPECIAL_SITUATIONS, ILLNESS_ACCIDENT, TRAVEL_CLAIM, TIME_COMPENSATION>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `CABIN_EXEMPTION_AUTHORIZED`, `COURSE_TRAVEL_ECONOMY`, `VACATION_SEGMENT_ECONOMY`, `NEXT_OF_KIN_TRAVEL`, `DIRECT_ECONOMICAL_ROUTE`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`, `TICKET_TOTAL_APPROVED`, `CHOSEN_AIRLINE_AT_LOWEST_FARE`, `TRAVEL_PACKAGE_NOT_ITEMIZED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `ASSISTANT_DIRECTOR_GENERAL`, `DEPUTY_DIRECTOR_GENERAL`, `DIRECTOR_GENERAL`, `BOARD_CHAIR`, `TRAVEL_AGENCY`, `CHIEF_FINANCIAL_OFFICER`, `HUMAN_RESOURCES`, `VICE_PRESIDENT`, `SUPERVISOR`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `VERSION_DETAILS`, `INTRODUCTION`, `AREA_OF_APPLICATION`, `ROLES_RESPONSIBILITIES`, `GUIDING_PRINCIPLES`, `DEFINITIONS`, `GENERAL_CONDITIONS`, `PRE_AUTHORISATION`, `TRANSPORT_AUTHORISATION`, `COMMERCIAL_TRANSPORTATION`, `COMMERCIAL_AIR`, `PRIVATE_CAR`, `TRAIN_BUS`, `ACCOMMODATION_MEALS`, `PERSONAL_TRAVEL_VACATION`, `SPECIAL_SITUATIONS`, `ILLNESS_ACCIDENT`, `TRAVEL_CLAIM`, `TIME_COMPENSATION`): The handbook section the decision rests on
