---
name: book-iucn-flight
description: Chooses whether to book, refuse, or hold one conservation-union traveller's flight, applying the travel handbook. Use it when given a single flight-booking request with trip and offers.
---

# Book iucn flight

## Task

You are deciding a single flight-booking request for one traveller of an international conservation union. The message contains the trip record and the available flight offers. Work out the decision from that data; you may use a shell, Python, or other calculation tool if useful.

## Ticket scope

- One ticket is decided here. If the trip record gives a return date, the ticket is one round-trip fare. Otherwise the ticket is the one-way outbound fare, and the return is a separate booking not part of this decision.
- Times are shown local at each airport and in UTC; no daylight-saving adjustment is used. A flight's date is the local date at the airport it leaves. Differences between dates are calendar days.

## Travel class

- The default class is economy.
- Premium economy is allowed only when the ticket's total scheduled flying time is strictly more than 480 minutes. Add all scheduled flying minutes on the ticket; exclude ground and layover time.
- Business class is allowed only when at least one of these is true:
  * Human Resources holds a valid specialist's medical certificate requiring business class, renewed within the last six months;
  * exceptional reasons exist and business class was authorised before booking by the correct director: a Global Director for headquarters staff, a Regional Director for regional staff, and the Director General for travel by Regional or Global Directors;
  * another entity is paying for the ticket and it would be inappropriate to refuse business class, such as when accompanying a VIP who travels business class. A donor's willingness to fund business class is not enough.
- First class is never permitted.
- If the class the traveller asked for is not allowed, book the lowest allowed class if a compliant offer exists; otherwise refuse. When you book a different class from the one requested, choose the reason that explains why the requested class is declined.

## Rail preference

- If rail travel time in a direction covered by this ticket is strictly under four hours, the traveller should take the train instead of flying. In that case refuse the air ticket for that ticket.

## Authorisation and sign-offs

- The traveller's line manager must have approved the Travel Authorization before the trip and before any commitment. If that approval is not already on file, hold an offer for approval and name the line manager as the needed sign-off role.
- If any other handbook-required sign-off is not on file, hold for approval and name that role.
- If the handbook's wording leaves the correct decision open, hold for approval.

## Choosing among offers

- An offer that is sold out cannot be bought.
- Fares are in Swiss centimes; treat them as exact integer cents and compare them without rounding.
- Prefer the most direct route unless an alternative route gives significant financial gains. When the traveller asks for the nonstop and a connection is cheaper, measure the saving as the nonstop's fare minus the cheapest connection's fare, as a share of the nonstop's fare:
  * a saving of 10% or less is not significant: book the cheapest nonstop (reason `MOST_DIRECT_ROUTE` or `ALTERNATE_ROUTE_WITHIN_MARGIN`, section `AIR_TRAVEL`);
  * a saving of 40% or more is significant: book the cheapest connection (reason `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `COST_SAVINGS` or `LOWEST_FARE`; section `AIR_TRAVEL`, `BOOKING` or `COST_EFFECTIVENESS`);
  * a saving in between is a choice the handbook leaves unclear: hold for approval (reason `UNCLEAR_POLICY_TEXT` or `APPROVAL_REQUIRED`, sign-off role `LINE_MANAGER` or `NOT_NAMED`, section `AIR_TRAVEL` or `AUTHORIZATION`).
- An economy booking at the lowest fare, with no route or flexibility wish, gives reason `LOWEST_FARE` and section `AIR_TRAVEL`, `BOOKING`, `CLASS_OF_TRAVEL` or `COST_EFFECTIVENESS`.
- Secure the best possible fare, consider the traveller's work and travel commitments, make good use of time, prefer a changeable ticket without significant extra cost when dates are likely to change, and consider health and safety.
- Compare all proposals supplied; do not assume the first offer is the best.
- These factors are not in order of importance, and the handbook leaves the choice to the traveller's and manager's discretion. If the message shows their choice, follow it. Otherwise use the lowest fare for a compliant route; if the policy genuinely leaves the choice open, hold for approval.
- If two compliant offers have the same lowest fare and same route, prefer the one with the shorter total travel time; if they are still tied, choose the first one listed in the message.
- Air tickets should be booked at least two weeks before departure unless exceptional circumstances are given. "Two weeks" means 14 calendar days between the date on which the trip was booked (treated as today in this world) and the date the flight leaves. If the booking is made fewer than 14 calendar days before departure and no exceptional circumstance is shown, refuse the ticket.

## Decision

- Book now when a compliant offer exists, all required sign-offs are on file, and no policy wording leaves the choice open.
- Refuse when no ticket may be bought under the handbook: no compliant offer exists, the requested class is not permitted, rail is preferred, the booking is too late with no exception, or every offer is sold out or otherwise non-compliant.
- Hold for approval when the ticket must wait for a sign-off or when the handbook leaves the answer open. If holding, choose the best compliant offer to hold.
- A booking made with the line manager's approved Travel Authorization on file, and no other sign-off it relies on, gives the sign-off role `LINE_MANAGER` or `NONE`.
- For every decision, also choose the matching entries from the closed lists for the reason, the sign-off role, and the handbook section. For the sign-off role, use the no-sign-off option when the decision depends on no one's sign-off, even if some other authorisation is already on file; use the not-named option when a sign-off is needed but the handbook names no role.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, MOST_DIRECT_ROUTE, FLEXIBLE_FARE_NEEDED, EXCEPTIONAL_REASONS_AUTHORISED, THIRD_PARTY_PAYS_TICKET, MEDICAL_CERTIFICATE_LAPSED, DONOR_FUNDING_NOT_SUFFICIENT, FIRST_CLASS_NOT_PERMITTED, TRAVEL_RISK_NOT_MITIGATED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED>",
  "approver": "<one of NONE, NOT_NAMED, LINE_MANAGER, BUDGET_HOLDER, GLOBAL_DIRECTOR, REGIONAL_DIRECTOR, DIRECTOR_GENERAL, HUMAN_RESOURCES, CHIEF_FINANCIAL_OFFICER, FINANCE_OFFICER, VICE_PRESIDENT, TRAVEL_MANAGER, CHIEF_EXECUTIVE>",
  "clause": "<one of PURPOSE, REQUIREMENT_TO_TRAVEL, ENVIRONMENTAL_ACCOUNTABILITY, COST_EFFECTIVENESS, HEALTH_SAFETY_SECURITY, TRAVEL_INSURANCE, HEALTH_SECURITY_WARNINGS, EQUITABLE_APPLICABILITY, VARIATIONS, TRANSPORTATION, AIR_TRAVEL, CLASS_OF_TRAVEL, AIR_MILES, SURFACE_TRANSPORT, AIRPORT_LOUNGES, CARBON_OFFSETS, COMBINED_TRAVEL, PLANNING_AND_BUDGET, AUTHORIZATION, BOOKING, EXPENSE_CLAIMS>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): Book now, refuse, or hold for approval
- `offer_id` (text): The offer booked or held, exactly as listed; empty when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `MOST_DIRECT_ROUTE`, `FLEXIBLE_FARE_NEEDED`, `EXCEPTIONAL_REASONS_AUTHORISED`, `THIRD_PARTY_PAYS_TICKET`, `MEDICAL_CERTIFICATE_LAPSED`, `DONOR_FUNDING_NOT_SUFFICIENT`, `FIRST_CLASS_NOT_PERMITTED`, `TRAVEL_RISK_NOT_MITIGATED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `LINE_MANAGER`, `BUDGET_HOLDER`, `GLOBAL_DIRECTOR`, `REGIONAL_DIRECTOR`, `DIRECTOR_GENERAL`, `HUMAN_RESOURCES`, `CHIEF_FINANCIAL_OFFICER`, `FINANCE_OFFICER`, `VICE_PRESIDENT`, `TRAVEL_MANAGER`, `CHIEF_EXECUTIVE`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE`, `REQUIREMENT_TO_TRAVEL`, `ENVIRONMENTAL_ACCOUNTABILITY`, `COST_EFFECTIVENESS`, `HEALTH_SAFETY_SECURITY`, `TRAVEL_INSURANCE`, `HEALTH_SECURITY_WARNINGS`, `EQUITABLE_APPLICABILITY`, `VARIATIONS`, `TRANSPORTATION`, `AIR_TRAVEL`, `CLASS_OF_TRAVEL`, `AIR_MILES`, `SURFACE_TRANSPORT`, `AIRPORT_LOUNGES`, `CARBON_OFFSETS`, `COMBINED_TRAVEL`, `PLANNING_AND_BUDGET`, `AUTHORIZATION`, `BOOKING`, `EXPENSE_CLAIMS`): The handbook section the decision rests on
