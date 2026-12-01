---
name: book-ucf-flight
description: Processes a university traveller's flight booking request, deciding whether to book, refuse, or hold for approval under the travel manual. Use when asked to handle one flight booking for a university.
---

# Book ucf flight

## Job

You are handling a single flight booking request for a traveller at a public university. From the trip details and flight offers supplied in the message, apply the university travel manual and decide whether the university buys a ticket now, buys no ticket, or holds a ticket pending approval.

## Ticket to decide

The university buys one ticket for this request. The ticket is the one-way outbound fare unless the trip record explicitly gives a return date that is part of the same round-trip ticket; then it is one round-trip fare. Otherwise the return is booked separately and is not part of this decision.

## Fare and cabin rules

- Fares are quoted in cents; use the fare exactly as quoted.
- An offer is usable only if seats are available.
- The default is the lowest-priced non-refundable economy/coach offer.
- Business class is allowed only when at least one segment is 540 scheduled minutes or longer and full-time business activity begins within 24 hours of arrival at the destination (and, for a round-trip, return to headquarters). It also requires the approvals on file from the Cost Center Manager, the applicable worktag managers, and the appropriate Vice President.
- If business class is allowed and those approvals are on file, choose the lowest-priced business-class offer and use the long-flight-approved reason.
- If business class is not allowed, choose the lowest-priced non-refundable economy offer instead and give the reason explaining why the requested class is declined. The traveller may pay the upgrade difference personally, but the university books economy.

## Other policy

Travel must be by the most efficient and economical means. Travel must be authorised in advance by a fully approved Spend Authorization. For foreign travel, an approved Travel Approval Petition must be on file; the trip record will state whether it is.

## Times and dates

Times are local at each airport; Coordinated Universal Time may be shown, but no daylight saving applies. A flight's date is the local date at its departure airport. Segment lengths are in scheduled minutes. Days between dates are calendar days.

## Decision

- **BOOK** when the university buys the ticket now: give the chosen offer's identifier exactly as supplied, and its travel class.
- **REFUSE** when the university buys no ticket: leave the offer identifier empty and use class NONE.
- **FLAG_FOR_APPROVAL** when the ticket must wait, either because a required approval is pending or because the manual's wording leaves the answer open: give the offer to hold and its travel class.

If the lowest fare in the relevant class is tied, you may choose any of the tied offers.

## Reasoning

Pick the single most appropriate reason code from the closed list given with the case. Use the long-flight-approved reason for business class booked under the rule. Use the upgrade-not-allowed or traveller-pays-upgrade reason for economy booked despite a business request. Use the approval-required or unclear-policy reasons when holding.

Name the approving role from the closed list that this decision relies on, whether the sign-off is already on file or still awaited. Use NONE when the decision relies on no one's sign-off, and use NOT_NAMED when a sign-off is needed but the manual names no role.

Name the handbook section from the closed list that the decision rests on: airfare for ordinary economy, upgraded tickets for business-class decisions, spend authorizations when authorisation is missing, and the introduction for the general efficiency and economy rule when that is decisive.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, FIRST_CLASS_NOT_ALLOWED, TRAVEL_TIME_DEVIATION_CHEAPER, TRAVEL_TIME_DEVIATION_DEARER, EXTENDED_STAY_APPROVAL, FLY_AMERICA_US_CARRIER_REQUIRED, FLY_AMERICA_EXCEPTION, TRAVEL_NOT_AUTHORIZED, NOT_UNIVERSITY_BUSINESS, LEISURE_BOOKING_NOT_ALLOWED, NEW_TICKET_AFTER_AIRLINE_DISRUPTION, MILES_TICKET_NOT_REIMBURSABLE, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, SAME_CLASS_AS_CUSTOMER, TRAVEL_PACKAGE_NOT_ITEMIZED>",
  "approver": "<one of NONE, NOT_NAMED, COST_CENTER_MANAGER, WORKTAG_MANAGER, VICE_PRESIDENT, PROVOST, GRANT_MANAGER, FINANCE_BUSINESS_CENTER, TRAVEL_EXPERTISE_CENTER, UCF_GLOBAL, OFFICE_OF_RESEARCH, DEAN, CHIEF_FINANCIAL_OFFICER, BOARD_OF_TRUSTEES>",
  "clause": "<one of INTRODUCTION, SPEND_AUTHORIZATIONS, SPEND_AUTHORIZATION_TYPES, ONLINE_BOOKING, SOUTHWEST_BUSINESS, REIMBURSEMENT_GUIDELINES, AIRFARE, UPGRADED_TICKETS, CHANGING_TICKETS, AIRLINE_RECEIPTS, ALLOWABLE_TRAVEL_TIME, AIRLINE_DELAY, ELIGIBLE_RENTER, PERSONAL_VEHICLE, TRAIN, NON_REIMBURSABLE, FOREIGN_TRAVEL, FLY_AMERICA, FLY_AMERICA_EXCEPTIONS, DOCUMENTING_EXCEPTIONS, SPECIAL_CIRCUMSTANCES, EXTENDED_STAY, SPONSORED_AWARD, TRAVEL_EXCEPTIONS, PERSONAL_TRAVEL>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK to buy the ticket now, REFUSE to buy no ticket, FLAG_FOR_APPROVAL to hold the offer until a sign-off or a clarification
- `offer_id` (text): the chosen offer's identifier exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `FIRST_CLASS_NOT_ALLOWED`, `TRAVEL_TIME_DEVIATION_CHEAPER`, `TRAVEL_TIME_DEVIATION_DEARER`, `EXTENDED_STAY_APPROVAL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `FLY_AMERICA_EXCEPTION`, `TRAVEL_NOT_AUTHORIZED`, `NOT_UNIVERSITY_BUSINESS`, `LEISURE_BOOKING_NOT_ALLOWED`, `NEW_TICKET_AFTER_AIRLINE_DISRUPTION`, `MILES_TICKET_NOT_REIMBURSABLE`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `SAME_CLASS_AS_CUSTOMER`, `TRAVEL_PACKAGE_NOT_ITEMIZED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `COST_CENTER_MANAGER`, `WORKTAG_MANAGER`, `VICE_PRESIDENT`, `PROVOST`, `GRANT_MANAGER`, `FINANCE_BUSINESS_CENTER`, `TRAVEL_EXPERTISE_CENTER`, `UCF_GLOBAL`, `OFFICE_OF_RESEARCH`, `DEAN`, `CHIEF_FINANCIAL_OFFICER`, `BOARD_OF_TRUSTEES`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `SPEND_AUTHORIZATIONS`, `SPEND_AUTHORIZATION_TYPES`, `ONLINE_BOOKING`, `SOUTHWEST_BUSINESS`, `REIMBURSEMENT_GUIDELINES`, `AIRFARE`, `UPGRADED_TICKETS`, `CHANGING_TICKETS`, `AIRLINE_RECEIPTS`, `ALLOWABLE_TRAVEL_TIME`, `AIRLINE_DELAY`, `ELIGIBLE_RENTER`, `PERSONAL_VEHICLE`, `TRAIN`, `NON_REIMBURSABLE`, `FOREIGN_TRAVEL`, `FLY_AMERICA`, `FLY_AMERICA_EXCEPTIONS`, `DOCUMENTING_EXCEPTIONS`, `SPECIAL_CIRCUMSTANCES`, `EXTENDED_STAY`, `SPONSORED_AWARD`, `TRAVEL_EXCEPTIONS`, `PERSONAL_TRAVEL`): The handbook section the decision rests on
