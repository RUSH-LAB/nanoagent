---
name: book-dndi-flight
description: 'Decides a single traveller''s flight request under a medical-research nonprofit''s travel handbook: book, refuse, or hold for approval. Use when asked what to do with a flight booking request.'
---

# Book dndi flight

## Task

You are deciding what to do about one traveller's flight request for a medical-research nonprofit. The message contains the trip record and the flight search; those are the only data needed. You may use a shell or Python for arithmetic if helpful. Make one decision: buy a ticket now, buy no ticket at all, or hold a ticket for approval.

## Ticket scope

- The decision covers one ticket only.
- If the trip record has no return date, the decision covers only the outward one-way fare; a return is a later, separate booking.
- If the trip record has a return date, the ticket is a round-trip fare and offers are compared as round trips.
- A flight's date is the local date at its departure airport. Times are local at each airport and in UTC; no daylight-saving adjustment is needed. Days between dates are calendar days.
- Fares are in euro cents; compare them as whole cents and do not round.
- The booking date is the current date in the case; use it for any timing rule.

## Air-travel rules

- Travel must be for the organisation's work. Use the stated business purpose; if the purpose is outside the organisation's scope, no ticket is bought.
- The ordinary class is economy.
- Business class is exceptional and is allowed only if:
  - a medical certificate on file obliges the traveller to travel in business class; or
  - all of these long-journey conditions hold: a single leg is nine hours or more, or a multi-leg journey has total travel time of eleven hours or more with no more than two hours of connection time; the journey resumes within twelve hours; the flights include overnight travel; and the traveller will attend important meetings with external partners on the same or following day.
- Business class always requires prior approval by the Executive Director or, by delegation, the Operations and Strategy Director.
- Where business class is permitted, at least two adequate business-class offers must be available, and the most economical route must be selected.
- A donor request, large group, or budget constraint can still forbid business class; apply such a restriction only if the case says one exists.

## Approvals

- A Travel Request form must be approved before booking. For a Member of a Body, the manager responsible approves it.
- If business class is used, its prior approval must be on file.
- If a fare triggers the air-cost or ticket-price approval, that approval must also be on file. If no fare triggers it, no such approval is needed.
- Approvals already on file are listed in the trip record and count toward the decision.
- If every approval the decision needs is on file, buy the chosen offer. If a needed approval is missing, hold the chosen offer for approval rather than buying it.
- If the handbook's wording leaves the answer open, hold the offer that best matches the request for approval rather than guessing.

## Choosing the offer

- If the allowed class is economy, choose the lowest-fare economy offer.
- If business class is allowed and approved, choose the lowest-fare business offer among at least two adequate business offers.
- If the traveller asked for business but business is not allowed, choose the lowest-fare economy offer; the reason should explain that the requested class was declined.
- If the traveller's required class is not available in any compliant offer, buy no ticket.
- If no compliant offer exists, buy no ticket.
- The class chosen must be the class of the offer chosen.

## Reason and handbook section

- Choose the listed reason that matches the controlling rule: lowest fare for a routine economy booking; medical need for a medical business booking; long-flight approval for a long-journey business booking; approval required when holding for a missing approval; unclear policy text when holding for ambiguity; no compliant offer when refusing for lack of a compliant offer; outside policy scope when refusing for a non-covered purpose.
- `approver`, in one form: for a `BOOK` or `REFUSE`, write `NONE`, because no further sign-off is needed, even when the approvals the booking relied on are on file. For a `FLAG_FOR_APPROVAL`, write the role whose sign-off is still awaited (the Executive Director for business class, the manager responsible for a Member of a Body's Travel Request), or `NOT_NAMED` when the handbook names no role.
- `clause`, in one form: every rule on the class, the route or the business-class exceptions is under the air-travel section, so write `AIR_TRAVEL` for them. Write `REQUEST_WORKFLOW` only when the decision turns on the Travel Request approval, `COSTS_ANNEX` only when it turns on a cost approval, and `OBJECTIVE_SCOPE` when the purpose is outside the organisation's work.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, HOME_TO_WORK_JOURNEY, PERSONAL_COST_PAID_BY_TRAVELER, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, TRAVEL_PACKAGE_NOT_ITEMIZED, SAME_CLASS_AS_CUSTOMER, CANDIDATE_TRIP_NOT_COVERED>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, MANAGER_RESPONSIBLE, EXECUTIVE_DIRECTOR, STRATEGY_OPERATIONS_DIRECTOR, FINANCIAL_CONTROL_HEAD, FINANCE_DIRECTOR, FINANCE_PLANNING_DIRECTOR, HR_ORGANISATIONAL_DIRECTOR, GLOBAL_EXECUTIVE_TEAM, TRAVEL_OFFICER, CHIEF_FINANCIAL_OFFICER, VICE_PRESIDENT, DEPARTMENT_HEAD>",
  "clause": "<one of OBJECTIVE_SCOPE, TRAVEL_PRINCIPLES, INSURANCE, PERSONAL_LEAVE, ARRANGING_TRAVEL, TRAVEL_EXPENSES, SUITABILITY_OF_EXPENSES, MEANS_OF_TRAVEL, AIR_TRAVEL, CLASS_AND_ROUTE, TRAVEL_CLASS, EXTRA_LEGROOM, LOYALTY_PROGRAMMES, CARBON_FOOTPRINT, RAIL_TRAVEL, ACCOMMODATION, TIME_OFF_IN_LIEU, TRAVEL_INSURANCE, REQUEST_WORKFLOW, COSTS_ANNEX>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): Whether the ticket is bought now, held for approval or not bought
- `offer_id` (text): The id of the offer bought or held, exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `HOME_TO_WORK_JOURNEY`, `PERSONAL_COST_PAID_BY_TRAVELER`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `TRAVEL_PACKAGE_NOT_ITEMIZED`, `SAME_CLASS_AS_CUSTOMER`, `CANDIDATE_TRIP_NOT_COVERED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `MANAGER_RESPONSIBLE`, `EXECUTIVE_DIRECTOR`, `STRATEGY_OPERATIONS_DIRECTOR`, `FINANCIAL_CONTROL_HEAD`, `FINANCE_DIRECTOR`, `FINANCE_PLANNING_DIRECTOR`, `HR_ORGANISATIONAL_DIRECTOR`, `GLOBAL_EXECUTIVE_TEAM`, `TRAVEL_OFFICER`, `CHIEF_FINANCIAL_OFFICER`, `VICE_PRESIDENT`, `DEPARTMENT_HEAD`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `OBJECTIVE_SCOPE`, `TRAVEL_PRINCIPLES`, `INSURANCE`, `PERSONAL_LEAVE`, `ARRANGING_TRAVEL`, `TRAVEL_EXPENSES`, `SUITABILITY_OF_EXPENSES`, `MEANS_OF_TRAVEL`, `AIR_TRAVEL`, `CLASS_AND_ROUTE`, `TRAVEL_CLASS`, `EXTRA_LEGROOM`, `LOYALTY_PROGRAMMES`, `CARBON_FOOTPRINT`, `RAIL_TRAVEL`, `ACCOMMODATION`, `TIME_OFF_IN_LIEU`, `TRAVEL_INSURANCE`, `REQUEST_WORKFLOW`, `COSTS_ANNEX`): The handbook section the decision rests on
