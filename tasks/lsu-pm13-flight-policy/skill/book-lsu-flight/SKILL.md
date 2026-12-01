---
name: book-lsu-flight
description: Decides whether a public university system can book one traveller's flight, and which offer to buy, hold, or refuse. Use it for a single flight-booking request.
---

# Book university flight

## Task

You are deciding one flight booking request for a public university system. The message contains the trip record and the flight offers. From those, choose one decision: buy a ticket now, hold a ticket for approval, or buy no ticket. Then choose the offer to which the decision applies and the policy fields from the closed lists supplied with the answer.

Use only the data in the message. You may use any calculation tools you have.

## Scope of the ticket

- This request covers exactly one ticket.
- If the trip record gives no return date, the ticket is the one-way fare out on the day the traveller leaves. Any return flight is a separate booking and is not part of this decision.
- If the trip record gives a return date, the ticket is the round-trip fare shown by the offer that includes both the outward and return flights.

## Time and date conventions

- Times are local at the airport they refer to; UTC is also shown. There is no daylight-saving adjustment.
- A flight's date is the local date at the airport where it departs.
- Days between dates are calendar days.

## Does an offer accomplish the trip?

- The trip record gives the latest time the traveller can land at the destination airport.
- An offer that arrives after that time does not accomplish the purpose of the trip and cannot be selected.
- For a round-trip offer, check the outward arrival time against that latest time.

## Fare and cabin

- Fares are in cents. Compare them exactly and do not round.
- The university pays no more than the lowest logical economy fare: the cheapest available economy offer that accomplishes the trip and does not impose undue inconvenience.
- Choose the most cost-effective offer that accomplishes the purpose of the travel.
- If a traveller asks for a higher cabin, the traveller pays the difference above the lowest logical economy fare unless a listed exception allows otherwise.
- Do not assume the offer list is sorted by fare or preference.

## Tie-breaking

- If two offers are otherwise equally compliant and have the same fare, choose the one with the shorter total travel time.
- If still tied, choose the one with fewer stops.
- If still tied, choose the one that appears first in the offer list.

## Approvals

- If the destination is outside the domestic areas covered by the university's regulations (the 50 states, the federal district, Puerto Rico, the Virgin Islands, American Samoa, Guam, and Saipan), the trip is international and requires approval before departure.
- The required approvals are the international-travel approval and the trip authorization. If both are signed and on file in the trip record, they do not block booking.
- If a required approval is missing, do not buy now; hold the best otherwise-compliant offer for approval.
- If the regulations' words leave the answer open, hold the best otherwise-compliant offer for approval.

## Decision

- Use REFUSE when no offer can accomplish the trip or no compliant offer exists.
- Use FLAG_FOR_APPROVAL when a required approval is missing or the policy text is unclear.
- Use BOOK when a compliant offer exists, required approvals are on file, and the policy is clear.

## Policy fields

- Select the reason code from the closed list that most precisely explains the decision. If the selected ticket is not what the traveller asked for, the reason code should explain why the requested choice was not used.
- Booking the lowest logical economy fare, when nothing the traveller asked for is declined, gives reason `LOWEST_FARE` and section `AIR`.
- Select the approver role from the closed list. Use the "none" value when the decision relies on no one's sign-off, even if some other sign-off is on file. Use the "not named" value when a sign-off is needed but the handbook names no role.
- Select the handbook section from the closed list that the decision rests on. Use the "none" value where nothing applies.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, AGENCY_EXEMPTION_NOT_MET, PERSONAL_DESTINATION_NOT_COVERED, CANDIDATE_TRIP_NOT_COVERED, DOMESTIC_TRAVEL_COACH, NEXT_OF_KIN_TRAVEL, CREATIVE_TICKETING, SAME_CLASS_AS_CUSTOMER, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, OPEN_SKIES_AGREEMENT, FLY_AMERICA_US_CARRIER_REQUIRED, DENIED_BOARDING_NOT_ALLOWED>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR_OR_FISCAL_AUTHORITY, DEPARTMENT_HEAD, DEAN, CAMPUS_HEAD, PRESIDENT_OR_DESIGNEE, ENTITY_HEAD_DESIGNEE, GLOBAL_TRAVEL_DIRECTOR, PROVOST, VICE_PROVOST, CHANCELLOR, EXECUTIVE_VICE_CHANCELLOR_ADMINISTRATION, ACCOUNTING_SERVICES_CONTROLLER, RESEARCH_COMPLIANCE_DIRECTOR, HIGH_RISK_PANEL, RISK_MANAGEMENT_OFFICE, BOOKING_AGENCY>",
  "clause": "<one of APPLICATION, DEFINITIONS, CONTRACT_TRAVEL_SERVICES, RECOGNIZED_PURPOSES, AUTHORIZATION, PERSONAL_CREDITS, REIMBURSEMENT_REQUESTS, OFFICIAL_DOMICILE, TRANSPORTATION_METHODS, AIR, TRAIN, MOTOR_VEHICLE, LODGING_AND_MEALS, EXTENDED_STAY, OTHER_EXPENSES, AIRLINE_LUGGAGE, INTERNATIONAL_TRAVEL, VISITORS, SPECIAL_MEALS, APPENDIX_A, APPENDIX_B>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): Buy now, buy nothing, or hold an offer for a sign-off
- `offer_id` (text): The offer the decision applies to, exactly as the search shows it; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `AGENCY_EXEMPTION_NOT_MET`, `PERSONAL_DESTINATION_NOT_COVERED`, `CANDIDATE_TRIP_NOT_COVERED`, `DOMESTIC_TRAVEL_COACH`, `NEXT_OF_KIN_TRAVEL`, `CREATIVE_TICKETING`, `SAME_CLASS_AS_CUSTOMER`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `OPEN_SKIES_AGREEMENT`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `DENIED_BOARDING_NOT_ALLOWED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR_OR_FISCAL_AUTHORITY`, `DEPARTMENT_HEAD`, `DEAN`, `CAMPUS_HEAD`, `PRESIDENT_OR_DESIGNEE`, `ENTITY_HEAD_DESIGNEE`, `GLOBAL_TRAVEL_DIRECTOR`, `PROVOST`, `VICE_PROVOST`, `CHANCELLOR`, `EXECUTIVE_VICE_CHANCELLOR_ADMINISTRATION`, `ACCOUNTING_SERVICES_CONTROLLER`, `RESEARCH_COMPLIANCE_DIRECTOR`, `HIGH_RISK_PANEL`, `RISK_MANAGEMENT_OFFICE`, `BOOKING_AGENCY`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `APPLICATION`, `DEFINITIONS`, `CONTRACT_TRAVEL_SERVICES`, `RECOGNIZED_PURPOSES`, `AUTHORIZATION`, `PERSONAL_CREDITS`, `REIMBURSEMENT_REQUESTS`, `OFFICIAL_DOMICILE`, `TRANSPORTATION_METHODS`, `AIR`, `TRAIN`, `MOTOR_VEHICLE`, `LODGING_AND_MEALS`, `EXTENDED_STAY`, `OTHER_EXPENSES`, `AIRLINE_LUGGAGE`, `INTERNATIONAL_TRAVEL`, `VISITORS`, `SPECIAL_MEALS`, `APPENDIX_A`, `APPENDIX_B`): The handbook section the decision rests on
