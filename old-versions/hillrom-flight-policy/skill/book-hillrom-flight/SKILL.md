---
name: book-hillrom-flight
description: Books, refuses, or holds a medical tech company flight request; outputs decision, offer_id, cabin, reason_code, approver, clause. Use when given trip and flight options.
---

# Book hillrom flight

## Objective

We are the travel booking desk for a medical technology company. For each flight request, we are given a trip record and flight search results. We must choose one of three actions: book a ticket now, hold a ticket for approval, or buy no ticket. Every decision must follow the company travel policy and be justified by the given case details.

## Itinerary Type

- If the trip record includes a return date, we need a round-trip fare; otherwise we need a one-way outbound fare.
- Consider only offers that match that required trip type and still have seats available.
- Flight times are given in local airport time and UTC without daylight saving. A flight's date is the local departure date. Day differences between dates are calendar days.

## Cabin Entitlement

- The cabin a traveller may fly depends on their position and the scheduled length of each flight segment.
- Classify each segment as under six hours, over six hours and under ten hours, or over ten hours.
- A segment whose scheduled length is exactly six hours or exactly ten hours falls in no column, so the policy does not settle the traveller's entitlement for that segment.
- The traveller's position determines the row of the table:
  - ELT member: business class is allowed.
  - Vice President or above: economy for segments under six hours; business for segments over six hours.
  - All other employees: economy for segments under ten hours; premium economy for segments over ten hours.
- The overall allowed cabin for the trip is the most restrictive cabin permitted by any segment in the itinerary.

## International Travel

- If the trip goes between continents, written pre-travel approval is required from the traveller's ELT representative or a Regional President.
- Check whether the trip record already shows such an approval.
- If the trip is intercontinental and no approval is on file, the ticket must be held for approval.

## Fare Selection

- Among offers in the overall allowed cabin with seats available, pick the lowest fare.
- If a preferred airline is listed and its fare is no higher than the alternatives, pick the preferred airline's offer.
- If the traveller requested a higher cabin than the policy allows, decline that request and book the allowed cabin.

## Decision Rules

- Book the lowest logical fare in the allowed cabin when the request is within policy and no approval or ambiguity is pending.
- If the requested cabin is not allowed, book the allowed cabin instead.
- Hold the appropriate offer for approval when intercontinental pre-approval is needed but missing.
- Hold the appropriate offer when the policy wording leaves the allowed cabin or another requirement unclear.
- Buy no ticket when no offer is available in the allowed cabin.

## Reasons and Approvals

- When we book a different cabin from what the traveller asked for, the reason explains why the request was declined.
- When we hold a ticket for approval, the approver is the supervisor, ELT representative, Regional President, or Manager of Global Travel, depending on why approval is needed.
- An approval already on file satisfies a requirement; it does not mean another sign-off is needed.

## Reason and Section to Report

- A booking that is simply the lowest fare in the allowed cabin: reason `LOWEST_FARE`, section `LOWEST_LOGICAL_AIRFARE`.
- A requested cabin declined because the class-of-service table does not allow it for the segment's length and the traveller's position: reason `SEGMENT_CLASS_ENTITLEMENT`, section `CLASS_OF_SERVICE`.
- A hold for missing intercontinental pre-approval: reason `APPROVAL_REQUIRED`, section `INTERNATIONAL_PRE_APPROVAL`.
- A hold because the policy's words do not settle the case: reason `UNCLEAR_POLICY_TEXT`, section `RESPONSIBILITY`.
- The approver is `NONE` when the decision relies on no one's sign-off.

## Output

Provide the decision, the selected offer's identifier and cabin, the reason, the approver role if any, and the policy clause that applies.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, SEGMENT_CLASS_ENTITLEMENT, SAVINGS_BELOW_THRESHOLD, REFUNDABLE_WITHIN_MARGIN, ALTERNATE_AIRPORT_LOWER_FARE, INTERCONTINENTAL_PRE_APPROVAL, KEY_OFFICERS_TOGETHER, ELT_MEMBERS_TOGETHER, COMPANION_BUSINESS_PURPOSE_APPROVED, GAMBLING_TRIP_NOT_PERMITTED, NO_SEATS_IN_PERMITTED_CLASS, UPGRADE_NO_ADDITIONAL_COST, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, ELT_REPRESENTATIVE, REGIONAL_PRESIDENT, ELT_MEMBER, CEO, GLOBAL_TRAVEL, CORPORATE_CONTROLLER, GLOBAL_COMPLIANCE_OFFICE, FINANCE_LEADER, CFO, VICE_PRESIDENT, DEPARTMENT_HEAD, HUMAN_RESOURCES, TRAVEL_AGENCY>",
  "clause": "<one of PURPOSE, SCOPE, RESPONSIBILITY, GENERAL_INFORMATION, TRAVEL_CARD, ALTERNATIVES_TO_TRAVEL, INTERNATIONAL_PRE_APPROVAL, POLICY_VIOLATIONS, TRAVEL_AGENCIES, PREFERRED_VENDORS, ADDITIONAL_GUIDELINES, SPOUSE_COMPANION, AIR_TRAVEL, CLASS_OF_SERVICE, LOWEST_LOGICAL_AIRFARE, FREQUENT_FLYER, CHANGES_CANCELLATION, KEY_PERSONNEL, GROUND_TRANSPORTATION, PERSONAL_VEHICLE, RAIL_CLASS, LODGING, MEETING_COMPANION, MEALS, INTERNET, LUGGAGE, NON_REIMBURSABLE>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `SEGMENT_CLASS_ENTITLEMENT`, `SAVINGS_BELOW_THRESHOLD`, `REFUNDABLE_WITHIN_MARGIN`, `ALTERNATE_AIRPORT_LOWER_FARE`, `INTERCONTINENTAL_PRE_APPROVAL`, `KEY_OFFICERS_TOGETHER`, `ELT_MEMBERS_TOGETHER`, `COMPANION_BUSINESS_PURPOSE_APPROVED`, `GAMBLING_TRIP_NOT_PERMITTED`, `NO_SEATS_IN_PERMITTED_CLASS`, `UPGRADE_NO_ADDITIONAL_COST`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `ELT_REPRESENTATIVE`, `REGIONAL_PRESIDENT`, `ELT_MEMBER`, `CEO`, `GLOBAL_TRAVEL`, `CORPORATE_CONTROLLER`, `GLOBAL_COMPLIANCE_OFFICE`, `FINANCE_LEADER`, `CFO`, `VICE_PRESIDENT`, `DEPARTMENT_HEAD`, `HUMAN_RESOURCES`, `TRAVEL_AGENCY`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE`, `SCOPE`, `RESPONSIBILITY`, `GENERAL_INFORMATION`, `TRAVEL_CARD`, `ALTERNATIVES_TO_TRAVEL`, `INTERNATIONAL_PRE_APPROVAL`, `POLICY_VIOLATIONS`, `TRAVEL_AGENCIES`, `PREFERRED_VENDORS`, `ADDITIONAL_GUIDELINES`, `SPOUSE_COMPANION`, `AIR_TRAVEL`, `CLASS_OF_SERVICE`, `LOWEST_LOGICAL_AIRFARE`, `FREQUENT_FLYER`, `CHANGES_CANCELLATION`, `KEY_PERSONNEL`, `GROUND_TRANSPORTATION`, `PERSONAL_VEHICLE`, `RAIL_CLASS`, `LODGING`, `MEETING_COMPANION`, `MEALS`, `INTERNET`, `LUGGAGE`, `NON_REIMBURSABLE`): The handbook section the decision rests on
