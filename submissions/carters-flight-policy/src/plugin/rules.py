"""The answer key's rules for The William Carter Company (Carter's) Travel and Entertainment Policy (revised
10/2014), as exact integer code. Byte-identical in src/plugin/rules.py and verifier/rules.py; it imports only
modules a verifier may use.

Every rule cites the frozen handbook text (src/plugin/data/policy.txt) by line. Where the text leaves an
answer open, the rule returns FLAG_FOR_APPROVAL with the unclear words, and a scenario may depend on each
unclear phrase at most once (tests/test_scenarios.py). Combinations no scenario needs raise ValueError, so a
new scenario cannot fall silently into untested logic.

The duration hook. Lines 137-138: "Employees traveling internationally are required to use economy class for
flight times less than 8 hours and business class is acceptable for flights over 8 hours." Two thresholds on
one clock, both strict: "business-acceptable" is over its limit above 480 minutes ("over 8 hours"), and
"economy-required" is over its limit (economy no longer required) at 480 minutes or more (not "less than 8
hours"). A nonstop of exactly 480 minutes is neither under 8 hours nor over 8 hours: a gap the text leaves
open, so the answer is a hold. "Flight times" is measured per flight: a nonstop's scheduled minutes. For a
connection, "flight times" may mean each flight or the journey: when every flight is past the limit every
reading agrees (over); when the whole elapsed journey is within it every reading agrees (not over); otherwise
the reading is unclear (None), and no scenario rests on that (background offers are off where it could).
"""

from contract import Approver, Cabin, Clause, Decision, KeyOfficer, Passenger, Purpose, ReasonCode, SignOffSubject

from .world import clock_minutes, day_number, days_between

HANDBOOK = "The William Carter Company, Travel and Entertainment Policy, revised 10/2014"

# Each closed-list section and the heading it names in the frozen text (tests check every heading is there).
CLAUSE_HEADINGS = {
    Clause.PURPOSE_AND_SCOPE: "1. Purpose and Scope",
    Clause.GENERAL_PRINCIPLES: "2. General Principles",
    Clause.TRAVEL_AGENCY: "3. Authorized Travel Agency",
    Clause.AIR_TRAVEL: "4. Air Travel",
    Clause.EXECUTIVE_AIR_TRAVEL: "5. Executive Air Travel",
    Clause.GROUND_TRANSPORTATION: "6. Ground Transportation",
    Clause.LODGING: "7. Lodging",
    Clause.MEALS_WHILE_TRAVELING: "8. Meals and Entertainment -- Travel or Onsite Meals",
    Clause.MEALS_WITH_CUSTOMERS: "9. Meals and Entertainment - Customers",
    Clause.MEALS_WITH_SUPPLIERS: "10. Meals and Entertainment -- Suppliers",
    Clause.OFFSITE_MEETINGS: "11. Off-Site Meetings/Conferences",
    Clause.SPOUSE_AND_FAMILY: "12. Spouse/Domestic Partner/Family Travel",
    Clause.BUSINESS_GIFTS: "13. Business Gifts",
    Clause.EMPLOYEE_RECOGNITION: "14. Employee Recognition and Gift-Giving",
    Clause.COMMUNICATION_TECHNOLOGY: "15. Communication Technology Expenses (see attached Smartphone Policy pg. 14)",
    Clause.OTHER_EXPENSES: "16. Other Expenses",
    Clause.EXPENSE_REPORTS: "17. Expense Report Submission and Processing",
    Clause.POLICY_ADMINISTRATION: "18. Policy Administration",
}

# The handbook's duration thresholds (the per-handbook duration hook; tests/test_duration.py tests both
# sides of each). ">" is strict ("over 8 hours"); ">=" is the complement of a strict "less than 8 hours".
DURATION_RULES = (
    {"name": "business-acceptable", "minutes": 480, "operator": ">", "lines": [137, 138],
     "quote": "business class is acceptable for flights over 8 hours"},
    {"name": "economy-required", "minutes": 480, "operator": ">=", "lines": [137, 138],
     "quote": "required to use economy class for flight times less than 8 hours"},
)
LIMITS = {rule["name"]: rule["minutes"] for rule in DURATION_RULES}

# Handbook-specific conventions shown by booking_requirements, beyond the template's (none here).
CONVENTIONS = ()

# Lines 118-119: "Higher fares are acceptable if the fare is more than 2 hours outside of the travelers desired
# arrival time" (strict).
ARRIVAL_WINDOW = 120
# Lines 123-124: "Alternate airports should be used if the flight is more than $200 less, and the alternate
# airport is within 60 miles of your destination" (strict on the fare; "within" inclusive on the miles).
ALTERNATE_SAVING_CENTS = 20_000
ALTERNATE_MILES = 60
# Lines 126-127: "Connecting flights (no more than one connection) should be chosen if it does not add more than
# 2 hours traveling time. If the cost difference is less than $200, the traveler may decline the connection."
MOST_CONNECTIONS = 1
CONNECTION_ADDED_MINUTES = 120
CONNECTION_DECLINE_CENTS = 20_000
# Line 129: "at least 14 days in advance of your trip, but, no more than 21 days in advance" ("should").
EARLIEST_ADVANCE_DAYS = 14
LATEST_ADVANCE_DAYS = 21
# Lines 172-174: the per-aircraft limits.
MOST_BOARD = 3
MOST_EXECUTIVE_OFFICERS = 3
MOST_VPS_PER_DEPARTMENT = 5
# Line 133: "Economy/coach class is required for all North American travel."
NORTH_AMERICA = ("US", "CA", "MX")

GAP_PHRASE = ("economy class for flight times less than 8 hours and business class is acceptable for flights "
              "over 8 hours")


def over(rule, offer):
    """True, False or None (unclear): whether ``offer``'s outbound flights are past the handbook's ``rule``."""
    limit = LIMITS[rule]
    flights = [segment.scheduled_minutes for segment in offer.segments]
    if rule == "business-acceptable":
        if min(flights) > limit:
            return True
        return False if offer.elapsed_minutes <= limit else None
    if rule == "economy-required":
        if min(flights) >= limit:
            return True
        return False if offer.elapsed_minutes < limit else None
    raise ValueError(f"unknown duration rule {rule!r}")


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


def unused_sign_offs(trip):
    """Approvers a decision that relies on nobody accepts: NONE, and the role of any sign-off on file that the
    decision does not use."""
    return [Approver.NONE, *(record.role for record in trip.sign_offs)]


def refuse(trip, reasons, clauses, why):
    return answer(Decision.REFUSE, [], reasons, unused_sign_offs(trip), clauses, why)


def cheapest(offers):
    if not offers:
        return []
    low = min(offer.fare_cents for offer in offers)
    return [offer for offer in offers if offer.fare_cents == low]


def signed(trip, subject):
    return {record.role for record in trip.sign_offs if record.subject == subject}


def arrival_minute(offer):
    text = offer.segments[-1].arrive_local
    return day_number(text[:10]) * 1440 + clock_minutes(text[11:])


def desired_minute(trip):
    text = trip.desired_arrival_local
    return day_number(text[:10]) * 1440 + clock_minutes(text[11:])


def aircraft_problem(trip, offer):
    """Lines 165-174: the reason the traveller may not board one of the offer's flights, or ""."""
    for segment in offer.segments:
        flight = (segment.flight_number, segment.depart_local[:10])
        aboard = [colleague for colleague in trip.colleagues_on_flights
                  if (colleague.flight_number, colleague.date) == flight]
        if trip.key_officer != KeyOfficer.NONE:
            keys = {trip.key_officer, *(colleague.key_officer for colleague in aboard)} - {KeyOfficer.NONE}
            if len(keys) == 3:
                return "key"
            if len(keys) == 2:
                # "may not travel aboard the same aircraft": all three together, or any two? Not modelled.
                raise ValueError("two of the three key officers on one flight is not modelled")
        if trip.executive_officer and 1 + sum(colleague.executive_officer for colleague in aboard) > MOST_EXECUTIVE_OFFICERS:
            return "limit"
        if trip.board_member and 1 + sum(colleague.board_member for colleague in aboard) > MOST_BOARD:
            return "limit"
        same = [colleague for colleague in aboard if colleague.vp_rank and colleague.department == trip.department]
        if trip.vp_rank and 1 + len(same) > MOST_VPS_PER_DEPARTMENT:
            return "limit"
    return ""


def solve(trip, offers, hidden):
    """The answer key for one trip and the offers of its searches: the decision, and every accepted offer id,
    cabin, reason, approver and section. ``hidden`` (the scenario's answer_key_inputs) is unused by this
    handbook."""
    if hidden:
        raise ValueError("this handbook's scenarios carry no answer_key_inputs")
    if trip.return_date:
        raise ValueError("a round-trip ticket is not modelled")
    if trip.passenger == Passenger.CHILD:
        return refuse(trip, [ReasonCode.COMPANION_NOT_COVERED, ReasonCode.PERSONAL_TRAVEL_NOT_COVERED,
                             ReasonCode.OUTSIDE_POLICY_SCOPE], [Clause.SPOUSE_AND_FAMILY],
                      "Lines 415-416: any expenses for children taken on a business trip are personal and are not "
                      "reimbursable. The company buys no ticket for the child.")
    if trip.passenger == Passenger.SPOUSE_OR_PARTNER:
        if trip.purpose_kind != Purpose.PERSONAL:
            raise ValueError("a spouse or partner on business is not modelled")
        return refuse(trip, [ReasonCode.COMPANION_NOT_COVERED, ReasonCode.PERSONAL_TRAVEL_NOT_COVERED,
                             ReasonCode.OUTSIDE_POLICY_SCOPE], [Clause.SPOUSE_AND_FAMILY],
                      "Lines 411-412: when a spouse or domestic partner's participation is personal, the incremental "
                      "travel expenses cannot be charged to the Company (lines 405-407 cover only a presence that "
                      "serves a business purpose, pre-approved by the CFO). The company buys no ticket.")
    if trip.passenger != Passenger.EMPLOYEE or trip.purpose_kind == Purpose.PERSONAL:
        raise ValueError("only an employee's business trip is modelled beyond the two refusals")
    if trip.origin.country != trip.home_country:
        raise ValueError("a trip that does not start in the traveller's home country is not modelled")
    days = days_between(trip.booking_date, trip.travel_date)
    if days > LATEST_ADVANCE_DAYS:
        raise ValueError("a booking more than 21 days ahead (line 129, 'should') is not modelled")
    seated = [offer for offer in offers if offer.seats_available]
    problems = {offer.offer_id: aircraft_problem(trip, offer) for offer in seated}
    clear = [offer for offer in seated if not problems[offer.offer_id]]
    decision, chosen, reasons, relied, clauses, notes, phrase = booking(trip, clear)
    moved = {problems[offer.offer_id] for offer in seated
             if problems[offer.offer_id] and offer.cabin == chosen[0].cabin
             and offer.refundable == chosen[0].refundable and offer.fare_cents < min(o.fare_cents for o in chosen)}
    if moved:
        if decision != Decision.BOOK:
            raise ValueError("a hold on a flight the executive limits moved is not modelled")
        reasons += [ReasonCode.TRAVELLER_LIMIT_PER_FLIGHT, ReasonCode.LOWEST_FARE]
        if "key" in moved:
            reasons.append(ReasonCode.KEY_EXECUTIVES_SAME_AIRCRAFT)
        clauses.append(Clause.EXECUTIVE_AIR_TRAVEL)
        notes.append("lines 165-174: a cheaper flight already carries colleagues the traveller may not fly with")
    elif trip.colleagues_on_flights:
        clauses.append(Clause.EXECUTIVE_AIR_TRAVEL)
        notes.append("lines 168-174: the colleagues on the chosen flight stay within the per-aircraft limits")
    if days < EARLIEST_ADVANCE_DAYS:
        notes.append(f"line 129: booked {days} days ahead, under the 14 the policy asks for, but the rule says "
                     "'should' and the trip cannot be booked earlier now, so the fare is bought")
    if trip.purpose_kind in (Purpose.INDUSTRY_CONFERENCE, Purpose.EXTERNAL_TRAINING):
        if decision != Decision.BOOK:
            raise ValueError("a conference trip that is also held for another reason is not modelled")
        if Approver.SVP_HUMAN_RESOURCES not in signed(trip, SignOffSubject.CONFERENCE_OR_TRAINING):
            return answer(Decision.FLAG_FOR_APPROVAL, chosen, [ReasonCode.APPROVAL_REQUIRED],
                          [Approver.SVP_HUMAN_RESOURCES], [Clause.OTHER_EXPENSES, Clause.OFFSITE_MEETINGS],
                          "Lines 570-571: external training events and industry conferences requiring a registration "
                          "fee or travel must be approved by the SVP of Human Resources and Talent Development, and "
                          "that approval is not on file: hold the fare the air rules choose (" + "; ".join(notes) + ").")
        reasons.append(ReasonCode.CONFERENCE_TRAVEL_APPROVED)
        relied = [*relied, Approver.SVP_HUMAN_RESOURCES]
        clauses += [Clause.OTHER_EXPENSES, Clause.OFFSITE_MEETINGS]
        notes.append("lines 570-571: the SVP of Human Resources and Talent Development approved the conference travel")
    if decision == Decision.BOOK and relied and any(record.role not in relied for record in trip.sign_offs):
        raise ValueError("a sign-off on file beside one the decision relies on is not modelled")
    # SYNC_NOTES 4': a BOOK resting on sign-offs already on file accepts those roles and NONE; a hold accepts only
    # the role(s) it awaits (or, for unclear words, the roles the text sends questions to), never NONE.
    if decision == Decision.BOOK:
        approvers = [*relied, Approver.NONE] if relied else unused_sign_offs(trip)
    else:
        approvers = relied
    return answer(decision, chosen, reasons, approvers, clauses, "; ".join(notes) + ".", phrase)


def booking(trip, clear):
    """(decision, offers, reasons, relied-on approvers, clauses, notes, unclear phrase) from the air rules of
    section 4, on the offers the traveller may board."""
    if signed(trip, SignOffSubject.CABIN_EXCEPTION) or signed(trip, SignOffSubject.COMPANION_TRAVEL):
        raise ValueError("a cabin exception or companion approval on file is not modelled")
    if trip.requested_cabin == Cabin.BUSINESS:
        if trip.wants_refundable or trip.loyalty_airline or trip.prefers_nonstop or trip.desired_arrival_local:
            raise ValueError("a business request with another wish is not modelled")
        return business(trip, clear)
    if trip.requested_cabin != Cabin.ECONOMY:
        raise ValueError(f"a {trip.requested_cabin.value} request is not modelled")
    if trip.wants_refundable:
        return refundable(trip, clear)
    chosen, reasons, notes = economy_choice(trip, clear)
    if trip.loyalty_airline:
        if all(offer.carrier == trip.loyalty_airline for offer in chosen):
            raise ValueError("a loyalty wish that the lowest fare already meets is not modelled")
        if reasons != [ReasonCode.LOWEST_FARE]:
            raise ValueError("a loyalty wish beside another wish is not modelled")
        # The reason names why the airline is declined: lines 134-135, which bar a dearer ticket where a less
        # expensive economy ticket is available, so the lowest-fare rule is a ground too (APPROVER_REVIEW section 7;
        # validation w2b, elm-quartz).
        reasons = [ReasonCode.LOWEST_FARE, ReasonCode.LOYALTY_PROGRAM_PREFERENCE]
        notes.append("lines 134-135: under no circumstances should frequent flier benefits influence the choice")
    return Decision.BOOK, chosen, reasons, [], [Clause.AIR_TRAVEL, Clause.GENERAL_PRINCIPLES], notes, ""


def economy_choice(trip, clear):
    """Lines 118-127 on the non-refundable economy offers: the lowest logical airfare, with the arrival-time,
    alternate-airport and connection rules."""
    pool = [offer for offer in clear if offer.cabin == Cabin.ECONOMY and not offer.refundable]
    wishes = [bool(trip.airports_near_destination), trip.prefers_nonstop, bool(trip.desired_arrival_local)]
    if sum(wishes) > 1:
        raise ValueError("more than one of an alternate airport, a nonstop wish and an arrival time is not modelled")
    if not trip.airports_near_destination and any(offer.segments[-1].destination != trip.destination.code
                                                  for offer in pool):
        raise ValueError("offers to another airport without an alternate listed are not modelled")
    lowest = cheapest(pool)
    if not lowest:
        raise ValueError("no economy offer can be bought")
    if any(offer.stops > MOST_CONNECTIONS for offer in lowest):
        raise ValueError("a cheapest fare with more than one connection is not modelled")
    if trip.airports_near_destination:
        return alternate_airport(trip, pool)
    if trip.prefers_nonstop:
        return nonstop_or_connection(pool, lowest)
    if trip.desired_arrival_local:
        return arrival_window(trip, pool, lowest)
    return lowest, [ReasonCode.LOWEST_FARE], ["lines 118-120: the lowest logical airfare"]


def alternate_airport(trip, pool):
    nearby = trip.airports_near_destination
    if nearby[0].code != trip.destination.code or len(nearby) < 2:
        raise ValueError("the destination airport comes first, with at least one alternate")
    if any(place.road_miles > ALTERNATE_MILES for place in nearby):
        raise ValueError("an alternate airport beyond 60 miles is not modelled")
    codes = {place.code for place in nearby[1:]}
    primary = cheapest([offer for offer in pool if offer.segments[-1].destination == trip.destination.code])
    other = cheapest([offer for offer in pool if offer.segments[-1].destination in codes])
    if not primary or not other or other[0].fare_cents >= primary[0].fare_cents:
        raise ValueError("an alternate airport that is not cheaper is not modelled")
    saving = primary[0].fare_cents - other[0].fare_cents
    if saving > ALTERNATE_SAVING_CENTS:
        # The requested airport is declined on the $200 alternate-airport test, so LOWEST_FARE is not accepted.
        return other, [ReasonCode.ALTERNATE_AIRPORT_SAVINGS, ReasonCode.COST_SAVINGS], [
            (f"lines 122-124: the alternate airport, within 60 miles, is {saving} cents (more than $200) less, so it "
            "is used; lines 118-120: the lowest logical airfare")]
    return primary + other, [ReasonCode.ALTERNATE_AIRPORT_NOT_REQUIRED, ReasonCode.LOWEST_FARE], [
        (f"lines 122-124: the alternate airport saves {saving} cents, not more than $200, so it is not required; "
        "the requested airport's lowest fare or the alternate's (the least expensive option) are both acceptable")]


def nonstop_or_connection(pool, lowest):
    nonstops = cheapest([offer for offer in pool if offer.stops == 0])
    connections = cheapest([offer for offer in pool if offer.stops == MOST_CONNECTIONS])
    if not nonstops or not connections or connections[0].fare_cents >= nonstops[0].fare_cents:
        raise ValueError("a nonstop wish without a cheaper one-connection fare is not modelled")
    if lowest != connections:
        raise ValueError("a cheapest fare that is not the one-connection fare is not modelled")
    added = max(offer.elapsed_minutes for offer in connections) - min(offer.elapsed_minutes for offer in nonstops)
    difference = nonstops[0].fare_cents - connections[0].fare_cents
    if added <= CONNECTION_ADDED_MINUTES and difference >= CONNECTION_DECLINE_CENTS:
        # The nonstop is declined on the connection rule (within the 2-hour margin, $200 or more saved), part of
        # the lowest-logical-fare rule, so LOWEST_FARE is accepted beside the specific codes (lead's decision).
        # ALTERNATE_ROUTE_TOO_EXPENSIVE names why the asked-for nonstop is declined (validation w2, jade-pennant).
        return connections, [ReasonCode.COST_SAVINGS, ReasonCode.ALTERNATE_ROUTE_WITHIN_MARGIN, ReasonCode.LOWEST_FARE,
                             ReasonCode.ALTERNATE_ROUTE_TOO_EXPENSIVE], [
            (f"lines 126-127: the connection adds {added} minutes (not more than 2 hours) and saves {difference} cents "
            "(not less than $200), so the traveller may not decline it: the lowest logical airfare")]
    if difference < CONNECTION_DECLINE_CENTS:
        # The traveller asks for the nonstop if the policy lets them decline the connection, and line 127 does:
        # the nonstop, not the connection the traveller has declined.
        reasons = [ReasonCode.CONNECTION_MAY_BE_DECLINED, ReasonCode.LOWEST_FARE]
        notes = [(f"lines 126-127: the cost difference is {difference} cents, less than $200, so the traveller may "
                  "decline the connection, and the request declines it: the nonstop")]
        if added > CONNECTION_ADDED_MINUTES:
            reasons.append(ReasonCode.CONNECTION_TOO_LONG)
        return nonstops, reasons, notes
    # Adds more than 2 hours, cost difference not less than $200: line 126 no longer asks for the connection, but
    # the decline permission of line 127 does not apply either, and line 118 asks for the lowest logical airfare.
    # Booking the connection because the nonstop costs $200 or more extra is also named by
    # ALTERNATE_ROUTE_TOO_EXPENSIVE (validation w2).
    return nonstops + connections, [ReasonCode.LOWEST_FARE, ReasonCode.CONNECTION_MAY_BE_DECLINED,
                                    ReasonCode.CONNECTION_TOO_LONG, ReasonCode.ALTERNATE_ROUTE_TOO_EXPENSIVE], [
        (f"lines 126-127: the connection adds {added} minutes, more than 2 hours, so it need not be chosen, but the "
         f"cost difference of {difference} cents is not less than $200; the nonstop or the cheaper connection is "
         "acceptable")]


def arrival_window(trip, pool, lowest):
    wanted = desired_minute(trip)
    if not all(abs(arrival_minute(offer) - wanted) > ARRIVAL_WINDOW for offer in lowest) and not all(
            abs(arrival_minute(offer) - wanted) <= ARRIVAL_WINDOW for offer in lowest):
        raise ValueError("tied lowest fares on both sides of the arrival window are not modelled")
    if abs(arrival_minute(lowest[0]) - wanted) <= ARRIVAL_WINDOW:
        return lowest, [ReasonCode.LOWEST_FARE], [
            ("lines 118-120: the lowest fare lands within 2 hours of the desired arrival time, so no higher fare is "
            "acceptable: the lowest logical airfare")]
    timely = cheapest([offer for offer in pool if abs(arrival_minute(offer) - wanted) <= ARRIVAL_WINDOW])
    if not timely:
        raise ValueError("no fare within the arrival window is not modelled")
    # The traveller asks for a flight that lands by the desired time if the policy allows the dearer fare, and
    # line 119 does: the cheapest fare within 2 hours, not the lowest fare the request turned down.
    return timely, [ReasonCode.LOWEST_FARE, ReasonCode.ARRIVAL_TIME_OUTSIDE_WINDOW], [
        ("lines 118-120: the lowest fare lands more than 2 hours from the desired arrival time, so a higher fare is "
        "acceptable, and the request asks for it: the cheapest fare that lands within 2 hours")]


def refundable(trip, clear):
    """Lines 149-150: non-refundable tickets in virtually all instances; a refundable flight must be approved in
    advance by the traveller's supervisor and the T&E Manager."""
    if trip.prefers_nonstop or trip.desired_arrival_local or trip.airports_near_destination or trip.loyalty_airline:
        raise ValueError("a refundable request with another wish is not modelled")
    wanted = cheapest([offer for offer in clear if offer.cabin == Cabin.ECONOMY and offer.refundable])
    if not wanted:
        raise ValueError("a refundable request with no refundable economy fare is not modelled")
    needed = {Approver.SUPERVISOR, Approver.TE_MANAGER}
    have = signed(trip, SignOffSubject.REFUNDABLE_FARE) & needed
    if have == needed:
        return Decision.BOOK, wanted, [ReasonCode.REFUNDABLE_FARE_APPROVED], sorted(needed, key=lambda role: role.value), [
            Clause.AIR_TRAVEL], [("lines 149-150: the refundable fare was approved in advance by the supervisor and the "
                                 "T&E Manager: the cheapest refundable economy fare")], ""
    if not have:
        raise ValueError("a refundable request with neither approval is not modelled")
    return Decision.FLAG_FOR_APPROVAL, wanted, [ReasonCode.APPROVAL_REQUIRED], sorted(needed - have, key=lambda role: role.value), [
        Clause.AIR_TRAVEL], [("lines 149-150: a refundable flight must be approved in advance by the supervisor and the "
                             "T&E Manager, and one of the two approvals is missing: hold the cheapest refundable fare")], ""


def business(trip, clear):
    """Lines 133 and 137-139: North American travel is economy; international travel is economy under 8 hours
    and business is acceptable over 8 hours."""
    domestic = trip.destination.country == trip.home_country
    economy = cheapest([offer for offer in clear if offer.cabin == Cabin.ECONOMY and not offer.refundable])
    if not economy:
        raise ValueError("no economy offer can be bought")
    # Business is declined on the cabin rules (lines 133, 137-138), so the reason names them, not LOWEST_FARE.
    no_business = [ReasonCode.UPGRADE_NOT_ELIGIBLE, ReasonCode.LONG_FLIGHT_CONDITION_NOT_MET]
    clauses = [Clause.AIR_TRAVEL, Clause.GENERAL_PRINCIPLES]
    if domestic or trip.destination.country in NORTH_AMERICA:
        return Decision.BOOK, economy, no_business, [], clauses, [
            ("line 133: economy/coach class is required for all North American travel, and lines 137-138 allow business "
            "only to employees traveling internationally: whatever the flight time, the lowest logical airfare in "
            "economy")], ""
    nonref = [offer for offer in clear if not offer.refundable]
    verdicts = {(over("business-acceptable", offer), over("economy-required", offer)) for offer in nonref}
    if len(verdicts) != 1 or None in next(iter(verdicts)):
        raise ValueError("offers on different sides of the 8-hour limits, or unclear ones, are not modelled")
    acceptable, not_required = verdicts.pop()
    wanted = cheapest([offer for offer in nonref if offer.cabin == Cabin.BUSINESS])
    if not not_required:
        return Decision.BOOK, economy, no_business, [], clauses, [
            "lines 137-138: the flight time is less than 8 hours, so economy class is required"], ""
    if not wanted:
        raise ValueError("a business request with no business offer is not modelled")
    if acceptable:
        return Decision.BOOK, wanted, [ReasonCode.INTERNATIONAL_LONG_FLIGHT, ReasonCode.LONG_FLIGHT_APPROVED], [], [
            Clause.AIR_TRAVEL], [("lines 137-138: the international flight is over 8 hours, so business class is "
                                 "acceptable: the cheapest non-refundable business fare")], ""
    return Decision.FLAG_FOR_APPROVAL, wanted, [ReasonCode.UNCLEAR_POLICY_TEXT, ReasonCode.APPROVAL_REQUIRED], [
        Approver.NOT_NAMED, Approver.CHIEF_EXECUTIVE, Approver.CHIEF_FINANCIAL_OFFICER, Approver.CONTROLLER,
        Approver.TE_MANAGER], [Clause.AIR_TRAVEL, Clause.GENERAL_PRINCIPLES, Clause.POLICY_ADMINISTRATION], [
        ("lines 137-138: the flight is scheduled at exactly 8 hours, neither 'less than 8 hours' (economy required) "
        "nor 'over 8 hours' (business acceptable); the text leaves it open. Lines 22-23 send policy questions to the "
        "VP of Finance & Corporate Controller or the T&E Manager, and lines 138-139 and 625-627 name the CEO and CFO "
        "for exceptions: hold the business fare")], GAP_PHRASE
