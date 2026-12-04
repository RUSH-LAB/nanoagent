---
name: book-oas-flight
description: Decides whether to book, hold, or refuse a traveller's requested flight under an organisation's travel policy. Use it when asked to handle such a booking for an intergovernmental secretariat.
---

# Book oas flight

## Job

You are handling one traveller's flight booking request for an intergovernmental organisation's secretariat. The prompt gives you the trip record and the flight search output for that trip. Work from that data; no special tool or service call is required. You may use a shell or Python for arithmetic if you want.

Decide whether the organisation buys a ticket now, holds an offer for approval, or refuses to buy a ticket.

## What the organisation buys

- The organisation buys one ticket per case.
- If the trip record has no return date, the ticket is the one-way fare out on the travel date. Any return trip is booked separately and is not part of this decision.
- If the trip record has a return date, the ticket is one round-trip fare covering both the outbound and return travel.

## Units and time conventions

- Fares are in cents for one passenger, with taxes included. Compare them exactly as cents; do not round.
- A flight's date is the local date at the airport from which the flight departs.
- Times are shown local at each airport and in UTC, with no daylight saving.
- Days between dates are calendar days.
- The booking date in the trip record is today. Use it when measuring how many days before travel the booking is made.
- Offers with no available seats cannot be bought; ignore them.
- Checked-bag and other ancillary fees are separate from the fare and never change which fare is lower.

## Authorisation and approvals

- Every official trip must be authorised in advance and in writing by the area's highest authority: Director or Secretary, Chief of Staff, or Secretary General.
- The trip record shows which written approvals are already on file.
- If the decision needs no approval that is missing from the record, set the approval role to NONE, or to the role that gave the on-file approval if that is the basis for the decision.
- If the decision needs an approval that is not on file, hold the booking and set the approval role to the awaited role. If the handbook names no role, use NOT_NAMED.
- If the policy's words leave the answer open, hold the booking for approval.
- Travel should be approved at least three weeks before travel. If fewer than 21 calendar days remain between the booking date and the travel date, the booking also needs written approval from the duly authorised official in the requesting area. If that approval is on file, the booking may proceed; if not, hold for it.

## Cabin and premium travel

- Officials other than the Secretary General, the Assistant Secretary General, and the Chair of the Permanent Council are booked in economy class unless a Premium Fare Authorization Form approved by the Secretary General is on file.
- Those three senior roles are not limited to economy by that rule.
- A requested premium cabin may be booked only when the required premium-travel authorisation is on file or the traveller is one of those three senior roles.
- If a premium cabin was requested but no such authorisation or entitlement applies, book the allowed cabin and use a reason code explaining that the requested upgrade is not allowed.

## Choosing the fare

Use these rules in order:

1. Ignore sold-out offers and offers outside the cabin that may be booked.
2. Discard offers whose stop or connection extends the one-way elapsed time from first departure to last arrival, including layovers, by more than four hours compared with the fastest reasonable way to make the trip. Apply this test separately to each direction for a round-trip ticket.
3. The lowest logical fare is the lowest fare among the remaining usable offers.
4. An offer is comparable if its fare is no more than two hundred dollars above the lowest logical fare. Work in cents: the margin is twenty thousand cents.
5. If the traveller stated a preference, such as nonstop routing, an airline, or a refundable fare, and the preferred offer is usable and within that margin of the lowest logical fare, that preferred offer may be booked.
6. If the traveller's preferred offer is more than that margin above the lowest logical fare and a cheaper usable offer exists that does not extend the one-way elapsed time by more than four hours, the cheaper offer is required. The preferred offer is not booked unless the record shows additional written justification for it.
7. If no preference applies, book the lowest logical fare.
8. If several offers tie under all applicable rules, any tied offer may be chosen; prefer the one that best matches the traveller's stated preferences.

## Decision outcomes

- Book when the organisation buys a ticket now under the policy.
- Hold for approval when a needed sign-off is missing or the policy text leaves the decision open. Choose the offer that would be bought if approval were granted.
- Refuse when no ticket is bought at all: for example, when a third party's ticket already covers the trip, when the request is outside the policy such as a personal vacation, or when no available reasonable offer exists in the allowed cabin.

For every decision, choose the reason code, approval role, and handbook clause from the provided closed lists, using NONE where nothing applies. If the offer booked differs from what the traveller asked for, choose the reason code that explains why the requested part is not allowed.

For `clause`, name the section of the rule the decision turns on:

- an economy booking at the lowest logical fare with no preference in play: `TRAVEL_CLASS`, `CLASS_OF_SERVICE`, `LOWEST_LOGICAL_FARE` or `LOWEST_LOGICAL_FARE_DEFINITION`;
- a premium cabin request: `TRAVEL_CLASS`, `CLASS_OF_SERVICE`, `PREMIUM_TRAVEL` or `CABIN_EXCEPTIONS`;
- a stated routing preference weighed against a cheaper offer: `COMPARABLE_OPTIONS`, `PERSONAL_PREFERENCE`, `PERSONAL_PREFERENCE_DEFINITION`, `CONNECTIONS`, `LOWEST_LOGICAL_FARE` or `LOWEST_LOGICAL_FARE_DEFINITION`;
- a booking fewer than 21 days before travel: `ADVANCE_TIMELINESS`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<the offer's id exactly as listed, or empty text when refusing>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, ECONOMY_CLASS_REQUIRED, PREMIUM_FARE_AUTHORIZED, FULL_ECONOMY_FARE_AUTHORIZED, COMPARABLE_FARE_OPTION, LATE_PURCHASE_APPROVED, ANCILLARY_FEES_EXCLUDED, PERSONAL_COST_PAID_BY_TRAVELER, PERSONAL_CHANGE_NOT_ALLOWED, THIRD_PARTY_TICKET_COVERS_TRIP, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, TRAVEL_PACKAGE_NOT_ITEMIZED>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, DIRECTOR, SECRETARY, CHIEF_OF_STAFF, ASSISTANT_SECRETARY_GENERAL, SECRETARY_GENERAL, PERMANENT_COUNCIL_CHAIR, ADMINISTRATION_FINANCE_SECRETARY, PROCUREMENT_DEPARTMENT, HUMAN_RESOURCES, TRAVEL_AGENCY, CHIEF_FINANCIAL_OFFICER, BOARD_OF_EXTERNAL_AUDITORS>",
  "clause": "<one of INTRODUCTION, POLICY_SUMMARY, DEFINITIONS, OAS_TRAVELER, AUTHORIZED_APPROVER, TRAVEL_CLASS, PREMIUM_TRAVEL, LOWEST_LOGICAL_FARE_DEFINITION, PERSONAL_PREFERENCE_DEFINITION, COMPARABLE_OPTIONS, RAIL_TRAVEL, MANDATORY_TRAVEL_AGENCY, TRAVEL_ARRANGEMENTS, ADVANCE_TIMELINESS, AUTHORIZING, OWN_APPROVAL, TRANSPORTATION, CLASS_OF_SERVICE, FARES, CABIN_EXCEPTIONS, PRICE_MATCH, LOWEST_LOGICAL_FARE, CONNECTIONS, PERSONAL_PREFERENCE, SELECTION_OF_CARRIER, ALTERNATE_AIRPORTS, AIRLINE_UPGRADES, ANCILLARY_FEES, FREQUENT_FLIER, SPECIAL_CIRCUMSTANCES, OFFICIAL_WITH_PERSONAL, PERMISSIBLE_CHANGES, PERSONAL_COSTS, THIRD_PARTY_DEVIATIONS, FLYING_TOGETHER, HUMAN_RIGHTS_COMMISSIONERS, PAYMENT_RESTRICTED_INSTITUTIONS, GROUPS_AND_MEETINGS, PERSONAL_VACATION, PERSONAL_ACCOUNTABILITY>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK buys the named offer; REFUSE buys no ticket at all; FLAG_FOR_APPROVAL holds the named offer because a required approval is missing or the policy's wording leaves the answer open
- `offer_id` (text): The offer bought or held, exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `ECONOMY_CLASS_REQUIRED`, `PREMIUM_FARE_AUTHORIZED`, `FULL_ECONOMY_FARE_AUTHORIZED`, `COMPARABLE_FARE_OPTION`, `LATE_PURCHASE_APPROVED`, `ANCILLARY_FEES_EXCLUDED`, `PERSONAL_COST_PAID_BY_TRAVELER`, `PERSONAL_CHANGE_NOT_ALLOWED`, `THIRD_PARTY_TICKET_COVERS_TRIP`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `TRAVEL_PACKAGE_NOT_ITEMIZED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `DIRECTOR`, `SECRETARY`, `CHIEF_OF_STAFF`, `ASSISTANT_SECRETARY_GENERAL`, `SECRETARY_GENERAL`, `PERMANENT_COUNCIL_CHAIR`, `ADMINISTRATION_FINANCE_SECRETARY`, `PROCUREMENT_DEPARTMENT`, `HUMAN_RESOURCES`, `TRAVEL_AGENCY`, `CHIEF_FINANCIAL_OFFICER`, `BOARD_OF_EXTERNAL_AUDITORS`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `POLICY_SUMMARY`, `DEFINITIONS`, `OAS_TRAVELER`, `AUTHORIZED_APPROVER`, `TRAVEL_CLASS`, `PREMIUM_TRAVEL`, `LOWEST_LOGICAL_FARE_DEFINITION`, `PERSONAL_PREFERENCE_DEFINITION`, `COMPARABLE_OPTIONS`, `RAIL_TRAVEL`, `MANDATORY_TRAVEL_AGENCY`, `TRAVEL_ARRANGEMENTS`, `ADVANCE_TIMELINESS`, `AUTHORIZING`, `OWN_APPROVAL`, `TRANSPORTATION`, `CLASS_OF_SERVICE`, `FARES`, `CABIN_EXCEPTIONS`, `PRICE_MATCH`, `LOWEST_LOGICAL_FARE`, `CONNECTIONS`, `PERSONAL_PREFERENCE`, `SELECTION_OF_CARRIER`, `ALTERNATE_AIRPORTS`, `AIRLINE_UPGRADES`, `ANCILLARY_FEES`, `FREQUENT_FLIER`, `SPECIAL_CIRCUMSTANCES`, `OFFICIAL_WITH_PERSONAL`, `PERMISSIBLE_CHANGES`, `PERSONAL_COSTS`, `THIRD_PARTY_DEVIATIONS`, `FLYING_TOGETHER`, `HUMAN_RIGHTS_COMMISSIONERS`, `PAYMENT_RESTRICTED_INSTITUTIONS`, `GROUPS_AND_MEETINGS`, `PERSONAL_VACATION`, `PERSONAL_ACCOUNTABILITY`): The handbook section the decision rests on
