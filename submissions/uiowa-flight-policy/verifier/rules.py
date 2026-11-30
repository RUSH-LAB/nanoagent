"""The answer key's rules for the University of Iowa Travel Manual (updated 7/9/2019), as exact integer code.
Byte-identical in src/plugin/rules.py and verifier/rules.py; it imports only modules a verifier may use.

Every rule cites the frozen handbook text (src/plugin/data/policy.txt) by line. Where the text leaves an
answer open, the rule returns FLAG_FOR_APPROVAL with the unclear words, and a scenario may depend on each
unclear phrase at most once (tests/test_scenarios.py). Combinations no scenario needs raise ValueError, so a
new scenario cannot fall silently into untested logic.

The flight rules the manual has (lines 89-133, plus lines 77-83 outside the Airfare section):

- Lines 91-93: only coach airfare; upgrades to first, business, Economy Plus or premium seating only "if there is
  no additional cost to the University" (frequent-flier upgrades are free to it).
- Lines 95-96: first or business class charges only for documented medical reasons, contractual agreements
  (i.e., speaker), or situations approved in advance by the Travel department.
- Lines 97-98: the lowest available fare that reasonably meets the business travel needs; booking 14-21 days
  ahead is advice ("usually"), not a condition, so it never blocks a booking.
- Lines 129-133: airfare containing a personal leg (a destination other than the primary business destination)
  is not bought by the University; the employee pays and claims the business portion afterwards.
- Lines 77-79 and 82-83: no one approves their own form; out-of-state trips are approved in workflow in advance.

The duration hook. The manual has no flight-duration rule: its one time threshold ("the round trip travel time
exceeds eight hours", line 195) is about driving, and decides only whether an airfare quote is attached to a
mileage claim. So DURATION_RULES is empty and over() raises for every name.

Approvers (template rule 4', SYNC_NOTES.md). Every trip record holds the trip's workflow approval by the
traveller's superior (the shared world has no Iowa airport, so every trip is out of state, line 82). A booking
or refusal accepts NONE, that role and SUPERIOR (lines 77-79 call the workflow approver the traveller's
"superior"), plus the Travel department when its advance cabin approval is used. A hold accepts only the awaited
role(s). A cabin sign-off whose invalidity is what the case tests (a department chair's, or the traveller's own)
is never accepted for its giver.
"""

from contract import Approver, Cabin, Clause, Decision, ReasonCode, SignOffSubject

HANDBOOK = "University of Iowa Travel Manual, updated 7/9/2019"

# Each closed-list section and the heading it names in the frozen text (tests check every heading is there).
# "Payment Options" heads both the introduction's payment paragraph (line 52) and the airfare payment rules
# (line 124); AIRFARE_PAYMENT means the second.
CLAUSE_HEADINGS = {
    Clause.INTRODUCTION: "INTRODUCTION",
    Clause.PROTRAV: "PROTRAV APPLICATION",
    Clause.FORMS: "Forms",
    Clause.BEFORE_THE_TRIP: "BEFORE THE TRIP - Expenses/Processes",
    Clause.AIRFARE: "Airfare",
    Clause.CLASS_OF_SERVICE: "Allowable Class of Service",
    Clause.AIRLINE_DISCOUNTS: "Airline Discounts",
    Clause.PREFERRED_AGENCIES: "Preferred Agencies",
    Clause.AIRFARE_PAYMENT: "Payment Options",
    Clause.HOTEL_DEPOSITS: "Hotel Deposits",
    Clause.CONFERENCE_REGISTRATION: "Conference Registration",
    Clause.CASH_ADVANCES: "Cash Advances",
    Clause.DURING_THE_TRIP: "DURING THE TRIP - Allowable Expenses/Receipts Required",
    Clause.MILEAGE: "Mileage",
    Clause.LOCAL_MILEAGE: "Local Mileage, Parking, and Traffic Violations",
    Clause.RENTAL_CARS: "Rental Cars",
    Clause.HOTELS: "Hotels",
    Clause.MEAL_GUIDELINES: "Meal Guidelines",
    Clause.NON_ALLOWABLE: "Non Allowable Travel Expenses",
    Clause.PROCUREMENT_CARD: "Procurement Card",
    Clause.FOREIGN_TRAVEL: "FOREIGN TRAVEL",
    Clause.APPROVER_RESPONSIBILITY: "RESPONSIBILTY OF THE APPROVER",
    Clause.TRAVEL_OFFICE_DIRECTORY: "TRAVEL OFFICE DIRECTORY",
}

# The handbook has no flight-duration threshold (see the module docstring).
DURATION_RULES = ()

# Handbook-specific conventions shown by booking_requirements, beyond the template's (none here).
CONVENTIONS = ()

HOME_COUNTRY = "US"
# Line 101: the University's airline discount is with Delta, by the name search results show.
DISCOUNT_AIRLINE = "Delta Air Lines"

LOW_CLAUSES = [Clause.CLASS_OF_SERVICE, Clause.AIRFARE]
LOW_REASONS = [ReasonCode.LOWEST_FARE]
DECLINED_CABIN = [ReasonCode.COACH_ONLY, ReasonCode.UPGRADE_NOT_ELIGIBLE]
UNCLEAR_REASONS = [ReasonCode.UNCLEAR_POLICY_TEXT, ReasonCode.APPROVAL_REQUIRED]
CONFLICT_PHRASE = "First or business class charges are only allowed"


def over(rule, offer):
    """The duration hook: this handbook has no flight-duration rule, so every name is unknown."""
    raise ValueError(f"unknown duration rule {rule!r}: this handbook has none")


def by_value(items):
    return sorted(set(items), key=lambda item: item.value)


def answer(decision, offers, reasons, approvers, clauses, why, phrase=""):
    return {
        "decision": decision,
        "offer_ids": sorted(offer.offer_id for offer in offers),
        "cabins": by_value(offer.cabin for offer in offers) or [Cabin.NONE],
        "reason_codes": by_value(reasons),
        "approvers": by_value(approvers),
        "clauses": by_value(clauses),
        "unclear_phrase": phrase,
        "explanation": why,
    }


def cheapest(offers):
    if not offers:
        return []
    low = min(offer.fare_cents for offer in offers)
    return [offer for offer in offers if offer.fare_cents == low]


def one(offers, what):
    if len(offers) != 1:
        raise ValueError(f"{what}: {len(offers)} offers tie or none is listed; not modelled")
    return offers[0]


def on_route(trip, offers):
    return [offer for offer in offers if offer.segments[0].origin == trip.origin.code
            and offer.segments[-1].destination == trip.destination.code
            and offer.segments[0].depart_local[:10] == trip.travel_date]


def in_time(trip, offer):
    """Lines 97-98: a fare that lands after the business can be reached does not meet the business travel needs.
    Times are 'YYYY-MM-DD HH:MM', so text order is time order."""
    return not trip.must_arrive_by or offer.segments[-1].arrive_local <= trip.must_arrive_by


def in_cabin(offers, cabin):
    return [offer for offer in offers if offer.cabin == cabin]


def lowest(trip, offers, cabin, what):
    """The lowest fare in a cabin that can be bought and lands in time, and a note when a cheaper one lands late."""
    seated = [offer for offer in in_cabin(offers, cabin) if offer.seats_available]
    timely = [offer for offer in seated if in_time(trip, offer)]
    chosen = cheapest(timely)
    if not chosen:
        raise ValueError(f"no {what} fare lands in time")
    one(chosen, f"cheapest {what}")
    note = ""
    late = [offer for offer in seated if offer.fare_cents < chosen[0].fare_cents]
    if late:
        note = (f" A cheaper {what} fare lands after {trip.must_arrive_by}, too late for the business, so it does not "
                "reasonably meet the business travel needs (lines 97-98).")
    return chosen, note


def clause_set(trip, clauses):
    if trip.destination.country != HOME_COUNTRY:
        # Line 442: the basic requirements for foreign travel are those for domestic travel.
        clauses = [*clauses, Clause.FOREIGN_TRAVEL]
    return clauses


def solve(trip, offers, hidden):
    """The answer key for one trip and the offers on its searches: the decision, and every accepted offer id,
    cabin, reason, approver and section. ``hidden`` (the scenario's answer_key_inputs) is unused by this
    handbook."""
    if hidden:
        raise ValueError("this handbook's scenarios carry no answer_key_inputs")
    if trip.origin.country != HOME_COUNTRY:
        raise ValueError("a trip that does not start in the US is not modelled")
    trips = [record for record in trip.sign_offs if record.subject == SignOffSubject.TRIP]
    given = [record for record in trips if record.given]
    if len(given) != 1:
        raise ValueError("every case holds one workflow approval of the trip, given (lines 82-83)")
    workflow = given[0]
    if len(trips) > 1 and workflow.name != trip.traveller_name:
        raise ValueError("an awaited trip approval beside a valid one is not modelled")
    travel = on_route(trip, offers)
    if not travel:
        raise ValueError("the trip's own route and date must be a pinned search")
    if workflow.name == trip.traveller_name:
        return self_approved(trip, travel, workflow)
    on_file = [Approver.NONE, Approver.SUPERIOR, workflow.role]
    if trip.destination.code != trip.business_destination.code:
        return personal_leg(trip, on_file)
    if trip.requested_cabin == Cabin.BUSINESS:
        return business_request(trip, travel, on_file)
    if trip.requested_cabin == Cabin.PREMIUM_ECONOMY:
        return premium_request(trip, travel, on_file)
    if trip.requested_cabin != Cabin.ECONOMY:
        raise ValueError("a first-class request is not modelled")
    if any(record.subject == SignOffSubject.CABIN for record in trip.sign_offs):
        raise ValueError("a cabin sign-off on a coach request is not modelled")
    return coach_request(trip, travel, on_file)


def self_approved(trip, travel, workflow):
    """Lines 77-79: no one may approve their own form; even a dean needs the signature of their superior,
    usually one of the Vice-Presidents. Lines 82-83: an out-of-state trip is approved in workflow in advance.
    The trip's only approval is the traveller's own, so the ticket waits for the superior's."""
    if trip.requested_cabin != Cabin.ECONOMY or trip.destination.code != trip.business_destination.code:
        raise ValueError("a self-approved trip outside a plain coach request is not modelled")
    awaited = [record for record in trip.sign_offs if record.subject == SignOffSubject.TRIP and not record.given]
    if trip.sign_offs[1 + len(awaited):] or any(record.role != Approver.VICE_PRESIDENT for record in awaited):
        raise ValueError("a self-approved trip awaits only the Vice-President's workflow approval, if any")
    held, note = lowest(trip, travel, Cabin.ECONOMY, "coach")
    return answer(Decision.FLAG_FOR_APPROVAL, held,
                  [ReasonCode.APPROVAL_REQUIRED, ReasonCode.SELF_APPROVAL_NOT_ALLOWED],
                  [Approver.SUPERIOR, Approver.VICE_PRESIDENT], [Clause.FORMS, Clause.BEFORE_THE_TRIP],
                  f"Lines 77-79: no one may approve their own form; {workflow.name} approved this trip in workflow "
                  "themselves, and a dean must get the approval signature of their superior, usually one of the "
                  "Vice-Presidents. Lines 82-83: out-of-state trips must be approved in workflow in advance. Hold the "
                  f"lowest coach fare (lines 91, 97-98) until the superior approves.{note}")


def personal_leg(trip, on_file):
    """Lines 129-133: airfare containing a personal leg (a destination other than the primary business
    destination) may not be bought on a departmental card; the employee pays it and claims the business portion."""
    if not trip.personal_plans:
        raise ValueError("a ticket away from the business destination with no personal plan is not modelled")
    return answer(Decision.REFUSE, [], [ReasonCode.PERSONAL_LEG_SELF_PAID, ReasonCode.PERSONAL_TRAVEL_NOT_COVERED],
                  # The rule speaks of the departmental PCard, so the card's own section is accepted too.
                  on_file, [Clause.AIRFARE_PAYMENT, Clause.AIRFARE, Clause.PROCUREMENT_CARD],
                  f"Lines 129-133: the ticket goes to {trip.destination.code}, not the primary business destination "
                  f"{trip.business_destination.code}, so it contains a personal leg: the University does not buy it. "
                  "The employee pays it and claims only the business portion, priced by a preferred-vendor quote for "
                  "the business dates.")


def coach_request(trip, travel, on_file):
    chosen, note = lowest(trip, travel, Cabin.ECONOMY, "coach")
    reasons, clauses = [*LOW_REASONS], [*LOW_CLAUSES]
    notes = ["Lines 91, 97-98: coach, at the lowest available fare that reasonably meets the business travel needs."]
    if trip.upgrade_plan:
        # Lines 91-93: the traveller's own frequent-flier upgrade costs the University nothing.
        reasons += [ReasonCode.UPGRADE_AT_NO_COST, ReasonCode.TRAVELER_PAYS_UPGRADE]
        notes.append("Lines 91-93: an upgrade with the traveller's own frequent-flier points adds no cost to the "
                     "University, so the coach ticket is bought and the traveller upgrades it.")
    if trip.personal_plans:
        # Lines 129-133: personal days at the business destination are no personal leg: this ticket goes to the
        # primary business destination on the business dates.
        clauses.append(Clause.AIRFARE_PAYMENT)
        notes.append("Lines 129-133: a personal leg is a destination other than the primary business destination; "
                     "this ticket flies to the business destination for the business, so the University buys it.")
    if trip.requested_airline:
        if any(offer.carrier == trip.requested_airline for offer in chosen):
            raise ValueError("an airline wish that the lowest fare already meets is not modelled")
        # The airline is declined because a cheaper fare meets the business needs: the ground is the lowest-fare
        # rule itself, so LOWEST_FARE stays beside LOYALTY_PROGRAM_PREFERENCE.
        reasons.append(ReasonCode.LOYALTY_PROGRAM_PREFERENCE)
        if trip.requested_airline == DISCOUNT_AIRLINE:
            clauses.append(Clause.AIRLINE_DISCOUNTS)
            notes.append("Line 101: the University's Delta discount is 2-7%, which does not bring the Delta fare down "
                         "to the lowest fare.")
    return answer(Decision.BOOK, chosen, reasons, on_file, clause_set(trip, clauses), " ".join(notes) + note)


def premium_request(trip, travel, on_file):
    """Lines 91-93: Economy Plus or premium seating only if there is no additional cost to the University. The
    University's cost is the lowest coach fare that meets the business needs (lines 97-98)."""
    if trip.sign_offs[1:] or trip.medical_documentation or trip.travel_agreement or trip.requested_airline:
        raise ValueError("a premium request with grounds or an airline wish is not modelled")
    coach, note = lowest(trip, travel, Cabin.ECONOMY, "coach")
    premium, _ = lowest(trip, travel, Cabin.PREMIUM_ECONOMY, "premium")
    extra = premium[0].fare_cents - coach[0].fare_cents
    if extra <= 0:
        # The premium fare is itself the lowest available fare (a tie), so LOWEST_FARE is a fair reason too.
        return answer(Decision.BOOK, premium, [ReasonCode.UPGRADE_AT_NO_COST, ReasonCode.PREMIUM_ECONOMY_ALLOWED,
                                               ReasonCode.LOWEST_FARE],
                      on_file, LOW_CLAUSES,
                      f"Lines 91-93: the Economy Plus fare costs {premium[0].fare_cents} cents, no more than the lowest "
                      f"coach fare ({coach[0].fare_cents} cents), so it adds no cost to the University.{note}")
    return answer(Decision.BOOK, coach, [ReasonCode.UPGRADE_ADDS_COST, *DECLINED_CABIN], on_file, LOW_CLAUSES,
                  f"Lines 91-93: the Economy Plus fare is {extra} cents above the lowest coach fare, an additional cost "
                  f"to the University, so only coach is allowable; the lowest coach fare (lines 97-98).{note}")


def business_request(trip, travel, on_file):
    """Lines 95-96: business class only for documented medical reasons, a contractual agreement (a speaker), or a
    situation approved in advance by the Travel department; otherwise coach (line 91)."""
    cabin_signs = [record for record in trip.sign_offs if record.subject == SignOffSubject.CABIN]
    travel_office = [record for record in cabin_signs if record.role == Approver.TRAVEL_DEPARTMENT]
    approved = [record for record in travel_office if record.given]
    awaited = [record for record in travel_office if not record.given]
    grounds = []
    if trip.medical_documentation:
        grounds.append((ReasonCode.MEDICAL_NEED, "documented medical reasons"))
    if trip.travel_agreement:
        grounds.append((ReasonCode.CONTRACTUAL_AGREEMENT, "a contractual agreement for a speaker"))
    if approved:
        grounds.append((ReasonCode.TRAVEL_OFFICE_APPROVAL, "advance approval by the Travel department"))
    if len(grounds) > 1 or (grounds and awaited) or len(travel_office) > 1:
        raise ValueError("more than one ground for business class is not modelled")
    if any(record.given and record.role != Approver.TRAVEL_DEPARTMENT and grounds for record in cabin_signs):
        raise ValueError("a business ground beside another cabin sign-off is not modelled")
    if grounds:
        code, words = grounds[0]
        chosen, note = lowest(trip, travel, Cabin.BUSINESS, "business")
        reasons, approvers = [code], [*on_file]
        if approved:
            approvers.append(Approver.TRAVEL_DEPARTMENT)
        why = f"Lines 95-96: business class is allowed for {words}; the lowest business fare (lines 97-98)."
        if trip.requested_airline:
            if any(offer.carrier == trip.requested_airline for offer in chosen):
                raise ValueError("an airline wish that the lowest business fare already meets is not modelled")
            reasons += [ReasonCode.LOWEST_FARE, ReasonCode.LOYALTY_PROGRAM_PREFERENCE]
            why += f" The {trip.requested_airline} business fare is dearer, so the airline wish is declined."
        return answer(Decision.BOOK, chosen, reasons, approvers, clause_set(trip, LOW_CLAUSES), why + note)
    business, business_note = lowest(trip, travel, Cabin.BUSINESS, "business")
    if trip.requested_airline:
        raise ValueError("an airline wish on a business request without grounds is not modelled")
    if awaited:
        if cabin_signs != awaited:
            raise ValueError("an awaited Travel department approval beside another cabin sign-off is not modelled")
        # The awaited sign-off is the Travel department's advance approval, so its own code is a fair reason too.
        return answer(Decision.FLAG_FOR_APPROVAL, business,
                      [ReasonCode.APPROVAL_REQUIRED, ReasonCode.TRAVEL_OFFICE_APPROVAL], [Approver.TRAVEL_DEPARTMENT],
                      clause_set(trip, LOW_CLAUSES),
                      "Lines 95-96: with no documented medical reason or contract, business class needs the Travel "
                      "department's approval in advance; it has been asked for and not given, so hold the lowest "
                      f"business fare for the Travel department.{business_note}")
    coach, note = lowest(trip, travel, Cabin.ECONOMY, "coach")
    if business[0].fare_cents <= coach[0].fare_cents:
        if cabin_signs:
            raise ValueError("a business fare at no extra cost beside a cabin sign-off is not modelled")
        return answer(Decision.FLAG_FOR_APPROVAL, [*business, *coach], UNCLEAR_REASONS,
                      [Approver.NOT_NAMED, Approver.TRAVEL_DEPARTMENT], LOW_CLAUSES,
                      f"The business fare ({business[0].fare_cents} cents) is no dearer than the lowest coach fare "
                      f"({coach[0].fare_cents} cents). Lines 91-93 allow upgrades to business class 'only if there is "
                      "no additional cost to the University', which this meets; lines 95-96 say 'First or business "
                      "class charges are only allowed' for medical reasons, a contract or Travel department approval, "
                      "none of which applies. The text does not say which governs: hold the business fare or the coach "
                      "fare; the Travel department approves business class in advance (lines 95-96).",
                      phrase=CONFLICT_PHRASE)
    reasons, clauses = [*DECLINED_CABIN], [*LOW_CLAUSES]
    why = ("Lines 91, 95-96: no documented medical reason, contract or advance Travel department approval, so only "
           "coach is allowable; the lowest coach fare (lines 97-98).")
    for record in cabin_signs:
        if not record.given:
            raise ValueError("an awaited cabin sign-off from someone other than the Travel department is not modelled")
        if record.name == trip.traveller_name:
            # Lines 77-79: the traveller's own sign-off counts for nothing.
            reasons.append(ReasonCode.SELF_APPROVAL_NOT_ALLOWED)
            clauses.append(Clause.FORMS)
            why += (f" {record.name} signed off the business class themselves, and no one may approve their own form "
                    "(lines 77-79); nor is a dean the Travel department.")
        else:
            why += (f" The {record.role.value.lower().replace('_', ' ')}'s sign-off is not the Travel department's "
                    "advance approval.")
    return answer(Decision.BOOK, coach, reasons, on_file, clause_set(trip, clauses), why + note)
