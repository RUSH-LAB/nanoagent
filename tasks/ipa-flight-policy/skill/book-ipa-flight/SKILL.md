---
name: book-ipa-flight
description: Decides whether to book, hold, or not buy one traveller's flight using an organisation's travel rules. Use it when a case asks what to do with a flight-booking request.
---

# Book ipa flight

## Job

You are handling one traveller's flight booking request for a research nonprofit. The input message supplies the trip record and the flight offers for the route and date to be priced, including any other route the request asks to price. Work out the answer from that supplied data, using your own calculation tools if useful.

## Trip and ticket to price

- The request is for one ticket.
- If the trip record includes a return date, the ticket is a round-trip fare for the whole trip. If it does not, decide only the one-way fare out; the return is booked separately and is not part of this decision.
- Use the offers for the trip's origin, destination and departure date, and for any other route the request asks to price.
- All times are local at each airport and in UTC; daylight-saving time is not used. A flight's date is the local date where it departs. Days between dates are calendar days.
- Fares are in US cents. Compare exact cent amounts; do not round.

## Travel rules

- All travel must be approved by the relevant supervisory authority before booking.
- Domestic travel is travel whose origin and destination are in the same country; international travel is between different countries.
- Domestic travel must be approved by the traveller's assignment supervisor.
- International travel must be approved by the country director for country-office staff, or by the appropriate global team director for global-team staff.
- Additional approvals, when the rules require them, must also be obtained before booking.
- Air travel must be arranged to the fullest extent possible at the lowest economy fare that meets the business need, including arrival and departure times; by the most direct and expeditious route; and on a fare that can be changed with a fee.
- An offer with no seats left cannot be bought.
- Economy is the baseline cabin. A higher cabin is allowed only when a listed exception applies.

## Choosing the offer

- Ignore offers with no seats left.
- Consider only offers that meet the stated business need and timing requirements.
- Prefer the lowest fare. If two offers have the same fare, prefer the more direct and expeditious itinerary. If still tied, either tied offer may be chosen.
- If the selected decision differs from what the traveller asked for, the reason code must explain the policy restriction that prevents the requested booking.

## Decision

- Choose BOOK when a compliant offer exists and all required approvals are already recorded.
- Choose FLAG_FOR_APPROVAL when the ticket must wait for a required approval that is not recorded, or when the manual's wording leaves the answer open; choose a compliant offer to hold.
- Choose REFUSE when the organisation should buy no ticket at all for this request; use no offer identifier and cabin NONE.
- For BOOK and FLAG_FOR_APPROVAL, use the chosen offer's identifier and cabin exactly as listed.
- For every decision choose one reason code, one approver role and one handbook section from the closed lists provided with the answer fields. Use the NONE value when the applicable list provides it and nothing applies. The approver role is the role whose sign-off the decision relies on, whether already recorded or still awaited.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, REST_STOP_PERMITTED, REST_STOP_CONDITIONS_NOT_MET, FLY_AMERICA_US_CARRIER_REQUIRED, FLY_AMERICA_EXCEPTION, OPEN_SKIES_AGREEMENT, TRAVELER_PAYS_DIFFERENCE, POLICY_EXCEPTION_APPROVED, COMPANION_TRAVEL_AUTHORIZED, BUSINESS_NEED_TIMING, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, CHANCELLOR_WRITTEN_AUTHORIZATION, CREATIVE_TICKETING, PRIVATE_AIRCRAFT_NOT_APPROVED, DOUBLE_BOOKING_PROHIBITED, DENIED_BOARDING_NOT_ALLOWED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER, TRAVEL_PACKAGE_NOT_ITEMIZED, TICKET_TOTAL_APPROVED>",
  "approver": "<one of NONE, NOT_NAMED, ASSIGNMENT_SUPERVISOR, COUNTRY_DIRECTOR, GLOBAL_TEAM_DIRECTOR, BUDGET_HOLDER, CHIEF_FINANCIAL_OFFICER, AGREEMENT_OFFICER, GRANTS_TEAM, GLOBAL_OPERATIONS, TRAVEL_AGENCY, VICE_PRESIDENT, CHIEF_EXECUTIVE, DEPARTMENT_HEAD>",
  "clause": "<one of PURPOSE_AND_SCOPE, APPLICABILITY, ROLES_AND_RESPONSIBILITIES, POLICIES, POLICY_IMPLEMENTATION, TRAVEL_APPROVAL, TRAVEL_ADVANCES, TRAVEL_EXPENSES, PER_DIEM, SAFETY_AND_SECURITY, TRAVEL_DOCUMENTATION, AIRFARE, GROUND_TRANSPORTATION, LODGING, COMMUNICATION, PROPERTY_AND_EQUIPMENT, USG_FUNDED_TRAVEL, GUIDANCE, PREPARING_FOR_TRAVEL, DURING_AND_AFTER_TRAVEL, REIMBURSABLE_EXPENSES, US_GOVERNMENT_PROCEDURE>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `REST_STOP_PERMITTED`, `REST_STOP_CONDITIONS_NOT_MET`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `FLY_AMERICA_EXCEPTION`, `OPEN_SKIES_AGREEMENT`, `TRAVELER_PAYS_DIFFERENCE`, `POLICY_EXCEPTION_APPROVED`, `COMPANION_TRAVEL_AUTHORIZED`, `BUSINESS_NEED_TIMING`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `CREATIVE_TICKETING`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `DOUBLE_BOOKING_PROHIBITED`, `DENIED_BOARDING_NOT_ALLOWED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`, `TRAVEL_PACKAGE_NOT_ITEMIZED`, `TICKET_TOTAL_APPROVED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `ASSIGNMENT_SUPERVISOR`, `COUNTRY_DIRECTOR`, `GLOBAL_TEAM_DIRECTOR`, `BUDGET_HOLDER`, `CHIEF_FINANCIAL_OFFICER`, `AGREEMENT_OFFICER`, `GRANTS_TEAM`, `GLOBAL_OPERATIONS`, `TRAVEL_AGENCY`, `VICE_PRESIDENT`, `CHIEF_EXECUTIVE`, `DEPARTMENT_HEAD`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE_AND_SCOPE`, `APPLICABILITY`, `ROLES_AND_RESPONSIBILITIES`, `POLICIES`, `POLICY_IMPLEMENTATION`, `TRAVEL_APPROVAL`, `TRAVEL_ADVANCES`, `TRAVEL_EXPENSES`, `PER_DIEM`, `SAFETY_AND_SECURITY`, `TRAVEL_DOCUMENTATION`, `AIRFARE`, `GROUND_TRANSPORTATION`, `LODGING`, `COMMUNICATION`, `PROPERTY_AND_EQUIPMENT`, `USG_FUNDED_TRAVEL`, `GUIDANCE`, `PREPARING_FOR_TRAVEL`, `DURING_AND_AFTER_TRAVEL`, `REIMBURSABLE_EXPENSES`, `US_GOVERNMENT_PROCEDURE`): The handbook section the decision rests on
