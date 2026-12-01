---
name: book-enisa-flight
description: Decides whether to book, hold for approval, or refuse a flight for an EU agency staff member, using mission travel rules. Use for any single flight booking decision.
---

# Book enisa flight

You decide one flight booking for a staff member of an EU agency under its guide to missions and authorised travel: buy a ticket now (`BOOK`), hold one for approval (`FLAG_FOR_APPROVAL`), or buy none (`REFUSE`). The trip record, the traveller's request, the sign-offs already on file and the flight offers you are given are the only data. Fares are in euro cents; compare them as whole numbers. Times are local at each airport, with UTC given too; a flight's date is the local date at the airport it leaves. An offer with no seats available cannot be bought. The decision covers exactly one ticket: when the return is booked separately, decide only the outward flight.

## The guide's rules on air travel for a mission

- Air travel is automatically authorised when the rail journey out and back would total at least 800 km; for shorter distances only when it is cost-efficient.
- Air travel is booked in economy class, including non-refundable tickets, at the lowest available rates, taking into account the times of meetings and the special features of the mission.
- Flexible (refundable) economy fares are bought only when there is an appreciable risk that the mission will be cancelled or amended; a firm mission gets the lowest fare even if it cannot be exchanged or refunded.
- Business class is allowed when the outward or return journey includes a segment of at least four hours (240 scheduled minutes) of continuous flying. A layover breaks the flying, so connecting segments do not add up.
- Direct flights are normally preferred. However, the authorising officer for commitments may refuse to authorise a direct flight if it would represent a manifestly unreasonable expense, considering optimum cost efficiency, sound financial management and duty of care. The guide does not define "manifestly unreasonable expense".

## Choosing between a nonstop and a connection

When the traveller asks for a nonstop and a connecting flight is cheaper, compare the lowest nonstop economy fare with the lowest connecting economy fare:

1. If the authorising officer has already refused the nonstop, book the lowest connecting fare.
2. Otherwise, if the nonstop costs at most 1.5 times the connecting fare, it is plainly no manifestly unreasonable expense: book the lowest nonstop fare (`DIRECT_FLIGHT_PREFERRED`, clause `AIR_TRAVEL`).
3. Otherwise, if the nonstop costs three times the connecting fare or more and no decision by the authorising officer is on file, the guide's words leave the answer open.

## When the guide's words leave the answer open

Where the guide's words leave the answer open, the ticket is held for approval rather than bought or refused. Write it in this one form:

- `decision`: `FLAG_FOR_APPROVAL`.
- `offer_id` and `cabin`: the offer the traveller's preference points to, which for a nonstop question is the lowest-fare nonstop, and its cabin.
- `reason_code`: `UNCLEAR_POLICY_TEXT` (use `APPROVAL_REQUIRED` only when the rule is clear and simply needs a named sign-off that is not yet on file).
- `approver`: the role the guide names as the one who may decide the open question (for a nonstop's expense, `AUTHORISING_OFFICER`); `NOT_NAMED` only when the guide names no role.
- `clause`: the section that holds the open words; the air-travel rules above are `AIR_TRAVEL`.

## Approver on a booking or refusal

Every mission rests on the mission order signed by the line manager and the authorising officer for commitments. For a `BOOK` or `REFUSE` that needs no further sign-off, write `NONE`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<the offer's id, or empty text when refusing>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, AIR_AUTHORISED_RAIL_DISTANCE, AIR_COST_EFFICIENT, AIR_NOT_AUTHORISED, BUSINESS_SEGMENT_QUALIFIES, FLEXIBLE_FARE_CHANGE_RISK, FLEXIBLE_FARE_NOT_JUSTIFIED, DIRECT_FLIGHT_PREFERRED, DIRECT_FLIGHT_REFUSED, MEETING_TIMES, TRAVEL_HOURS_PROTECTED, TRAVEL_HOURS_DECISION, ACCOMPANYING_MEMBER_CLASS, LEAVE_PLACE_DEPARTURE, PERSONAL_CHANGE_AUTHORISED, TRANSPORT_PAID_BY_ORGANISER, DOUBLE_BOOKING_PROHIBITED, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, CHANCELLOR_WRITTEN_AUTHORIZATION, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, AIRLINE_CREDIT_MUST_BE_USED, CONNECTION_SAVINGS_REQUIRED>",
  "approver": "<one of NONE, NOT_NAMED, LINE_MANAGER, AUTHORISING_OFFICER, PMO, MISSIONS_OFFICER, DG_HR, MEDICAL_SERVICE, EXECUTIVE_DIRECTOR, HEAD_OF_DELEGATION, TRAVEL_AGENCY>",
  "clause": "<one of SCOPE, ROLES, MISSION_DEFINITION, BOOKING_METHODS, MISSION_ORDERS, MISSION_ORDER_RULES, PERSONAL_CHANGES, DATE_CHANGES, LEAVE_INTERRUPTED, TRANSPORT_RULES, DEPARTURE_RETURN, TRANSPORT_TO_MISSION, RAIL_TRAVEL, AIR_TRAVEL, ACCOMMODATION, MISSION_DURATION, ORGANISER_EXPENSES, AUTHORISED_TRAVEL, AUTHORISED_TRAVEL_GENERAL, EXTERNAL_EVENTS, AUTHORISED_TRAVEL_TRANSPORT, TRAVEL_AUTHORISATION_REQUEST, SECURITY>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): Whether the ticket is bought now, held for approval or not bought
- `offer_id` (text): The id of the offer bought or held, exactly as given; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `AIR_AUTHORISED_RAIL_DISTANCE`, `AIR_COST_EFFICIENT`, `AIR_NOT_AUTHORISED`, `BUSINESS_SEGMENT_QUALIFIES`, `FLEXIBLE_FARE_CHANGE_RISK`, `FLEXIBLE_FARE_NOT_JUSTIFIED`, `DIRECT_FLIGHT_PREFERRED`, `DIRECT_FLIGHT_REFUSED`, `MEETING_TIMES`, `TRAVEL_HOURS_PROTECTED`, `TRAVEL_HOURS_DECISION`, `ACCOMPANYING_MEMBER_CLASS`, `LEAVE_PLACE_DEPARTURE`, `PERSONAL_CHANGE_AUTHORISED`, `TRANSPORT_PAID_BY_ORGANISER`, `DOUBLE_BOOKING_PROHIBITED`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `AIRLINE_CREDIT_MUST_BE_USED`, `CONNECTION_SAVINGS_REQUIRED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `LINE_MANAGER`, `AUTHORISING_OFFICER`, `PMO`, `MISSIONS_OFFICER`, `DG_HR`, `MEDICAL_SERVICE`, `EXECUTIVE_DIRECTOR`, `HEAD_OF_DELEGATION`, `TRAVEL_AGENCY`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `SCOPE`, `ROLES`, `MISSION_DEFINITION`, `BOOKING_METHODS`, `MISSION_ORDERS`, `MISSION_ORDER_RULES`, `PERSONAL_CHANGES`, `DATE_CHANGES`, `LEAVE_INTERRUPTED`, `TRANSPORT_RULES`, `DEPARTURE_RETURN`, `TRANSPORT_TO_MISSION`, `RAIL_TRAVEL`, `AIR_TRAVEL`, `ACCOMMODATION`, `MISSION_DURATION`, `ORGANISER_EXPENSES`, `AUTHORISED_TRAVEL`, `AUTHORISED_TRAVEL_GENERAL`, `EXTERNAL_EVENTS`, `AUTHORISED_TRAVEL_TRANSPORT`, `TRAVEL_AUTHORISATION_REQUEST`, `SECURITY`): The handbook section the decision rests on
