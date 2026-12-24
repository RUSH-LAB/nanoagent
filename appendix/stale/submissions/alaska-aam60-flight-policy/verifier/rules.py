"""The answer key's rules for the State of Alaska Administrative Manual (AAM) 60, Travel (Department of
Administration, Division of Finance; sections dated 2005-2026), as exact integer code. Byte-identical in
src/plugin/rules.py and verifier/rules.py; it imports only modules a verifier may use.

Every rule cites the frozen handbook text (src/plugin/data/policy.txt) by line. Where the text leaves an
answer open, the rule returns FLAG_FOR_APPROVAL with the unclear words, and a scenario may depend on each
unclear phrase at most once (tests/test_scenarios.py). Combinations no scenario needs raise ValueError, so a
new scenario cannot fall silently into untested logic.

The duration hook. No cabin, approval or routing rule of AAM 60 turns on how long a flight is, so
DURATION_RULES is empty and ``over`` knows no rule. Its clock and number rules are coded below instead: the
day before only when the only flights that serve the business leave "prior to 7:00 a.m." and an extra night
only when they "arrive after 10:00 p.m." (lines 310-313, both strict, local time), a traveller "weighing
over 300 pounds" (lines 853-855, strict), a trip home when the travel period "exceeds 15 consecutive days"
(lines 316-321, strict) and re-approval when the trip's total is "greater than 20%" over the pre-trip
approval (lines 284-286, strict).

Approvers (template SYNC_NOTES 4'): a BOOK or REFUSE whose sign-offs are on file accepts those roles and
NONE; a hold awaiting a sign-off accepts only the awaited roles; a sign-off on file that the decision does
not use is accepted beside NONE; a sign-off its giver had no power to give (a trip home the rule does not
allow) is not accepted.

Every case is an Anchorage employee's (or companion's, or contractor's) trip outside Alaska: the shared world
has no other Alaska airport, so the in-state approval tier (lines 288-289) has no case.
"""

from contract import (
    Approver,
    Cabin,
    Clause,
    Decision,
    Deviation,
    FareType,
    Funding,
    Passenger,
    Purpose,
    ReasonCode,
    Relation,
    SignOffSubject,
)

from .world import clock_minutes, days_between

HANDBOOK = "State of Alaska, Alaska Administrative Manual (AAM) 60, Travel"

# Each closed-list section and the heading it names in the frozen text (tests check every heading is there).
CLAUSE_HEADINGS = {
    Clause.INTRODUCTION: "AAM 60.010 Introduction to Travel (04-13)",
    Clause.DEFINITIONS: "AAM 60.020 Travel Definitions (07-26)",
    Clause.TICKET_CLASS_DEFINITION: "Ticket Class",
    Clause.E_TRAVEL: "AAM 60.030 E-Travel (10-19)",
    Clause.TRAVEL_MANAGEMENT_CONTRACT: "Travel Management Contract",
    Clause.TRAVEL_PURCHASE_PROCESS: "Travel Purchase Process",
    Clause.FARE_INCREASES: "Fare Increases",
    Clause.TRAVEL_APPROVALS: "AAM 60.040 Travel Approvals (04-26)",
    Clause.PRE_TRIP_APPROVALS: "Pre-trip Approvals",
    Clause.GENERAL_APPROVAL_POLICIES: "General Travel Approval Policies",
    Clause.PURCHASE_POLICIES: "AAM 60.050 Travel Purchase Policies (10-15)",
    Clause.PAYMENT_METHODS: "AAM 60.060 Payment Methods for Transportation and Expenses (10-19)",
    Clause.TRAVELER_CONVENIENCE: "AAM 60.080 Interruption or Deviation of Travel for Traveler Convenience",
    Clause.UNUSED_TRANSPORTATION: "AAM 60.090 Unused Transportation and Accommodations (07-14)",
    Clause.AIRLINE_DELAYS: "AAM 60.100 Airline Delays, Rescheduling, and Overheading (01-07)",
    Clause.EXCESS_BAGGAGE: "AAM 60.110 Excess Baggage (04-05)",
    Clause.RENTAL_CARS: "AAM 60.120 Rental Cars (10-15)",
    Clause.PRIVATELY_OWNED_VEHICLES: "AAM 60.140 Privately Owned Vehicles (10-16)",
    Clause.CHARTERS: "AAM 60.160 Charters and Group Transportation (01-10)",
    Clause.HEALTH_AND_SAFETY: "AAM 60.190 Health and Safety of Travelers (01-10)",
    Clause.MEDICAL_CONDITIONS: "Travelers with Physical and Medical Conditions",
    Clause.CONTRACTS: "AAM 60.200 Travel Related to Contracts (10-08)",
    Clause.REIMBURSEMENT: "AAM 60.210 Traveler Reimbursement (07-26)",
    Clause.RECEIPTS: "AAM 60.220 Travel Expenses - Required Receipts and Documentation",
    Clause.THIRD_PARTY: "AAM 60.230 Third Party Reimbursements (01-24)",
    Clause.LODGING: "AAM 60.240 Lodging Types and Rates (11-25)",
}

# No flight-length threshold in this handbook (see the module docstring).
DURATION_RULES = ()

# Handbook-specific conventions shown by booking_requirements, beyond the template's (none here).
CONVENTIONS = ()

# Lines 310-313: the day prior "if the only available scheduled flights depart prior to 7:00 a.m."; an extra
# night "if the only available scheduled flights arrive after 10:00 p.m." (both strict, local clock time).
DAY_BEFORE_CUTOFF = 7 * 60
LATE_ARRIVAL = 22 * 60
# Lines 853-855: "For Travelers weighing over 300 pounds, the state can pay for two seats in coach class or
# one first class ticket, whichever costs less" (strict).
WEIGHT_POUNDS = 300
# Lines 316-319: "When the required travel period exceeds 15 consecutive days, division directors may authorize
# employees to return home on days off" (strict), "no more than one per month".
TRIP_HOME_DAYS = 15
# Lines 284-286: re-approval when "the total cost of the trip is greater than 20% of the pre-trip approval",
# read as more than 20% over the approved amount (strict).
REAPPROVAL_PERCENT = 120
# Lines 347-349: U.S. flag air carriers, among the world's airlines.
US_CARRIERS = {"American Airlines", "Delta Air Lines", "United Airlines", "Alaska Airlines", "JetBlue",
               "Southwest Airlines"}
CABIN_RANK = {Cabin.ECONOMY: 1, Cabin.PREMIUM_ECONOMY: 2, Cabin.BUSINESS: 3, Cabin.FIRST: 4}

# Lines 290-293 and 294-296: travel outside Alaska needs prior approval by the agency, the department's
# commissioner or designee, and the Governor's Office.
CHAIN = [Approver.AGENCY, Approver.COMMISSIONER_OR_DESIGNEE, Approver.GOVERNORS_OFFICE]
ROLE = {
    Relation.AGENCY_APPROVING_OFFICIAL: Approver.AGENCY,
    Relation.COMMISSIONER: Approver.COMMISSIONER_OR_DESIGNEE,
    Relation.DEPUTY_COMMISSIONER: Approver.COMMISSIONER_OR_DESIGNEE,
    Relation.GOVERNORS_OFFICE: Approver.GOVERNORS_OFFICE,
    Relation.SUPERVISOR: Approver.SUPERVISOR,
    Relation.DIVISION_DIRECTOR: Approver.DIVISION_DIRECTOR,
    Relation.DEPARTMENT_OF_ADMINISTRATION: Approver.DEPARTMENT_OF_ADMINISTRATION,
}

PLAN_PHRASE = "meets the pre-trip approval requirement"
MONTH_PHRASE = "no more than one per month"
# Who may settle a gap the text leaves open: commissioners approve policy exceptions trip by trip (lines
# 39-40), the Department of Administration adopts the policies (lines 32-34); NOT_NAMED since no clause
# names a role for it. Each flag adds the role its own clause names.
GAP_APPROVERS = [Approver.NOT_NAMED, Approver.COMMISSIONER_OR_DESIGNEE, Approver.DEPARTMENT_OF_ADMINISTRATION]
APPROVALS_CLAUSES = [Clause.PRE_TRIP_APPROVALS, Clause.TRAVEL_APPROVALS]
TIMES_CLAUSES = [Clause.GENERAL_APPROVAL_POLICIES, Clause.TRAVEL_APPROVALS]
FARE_CLAUSES = [Clause.PURCHASE_POLICIES, Clause.TICKET_CLASS_DEFINITION]
SEATING_CLAUSES = [Clause.MEDICAL_CONDITIONS, Clause.HEALTH_AND_SAFETY]


def over(rule, offer):
    """The duration hook: this handbook has no duration rule, so every name is unknown."""
    raise ValueError(f"this handbook has no duration rule {rule!r}")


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
        raise ValueError(f"{len(offers)} offers tie for {what}; a scenario gives exactly one")
    return offers[0]


def with_direct(low, candidates):
    """Lines 328-330, 341-342 and 128-130: "the lowest ticket class fare for the most direct route". Read as a
    price cap, the lowest fare stands when its route is less direct; read as a routing rule, the lowest fare on
    the most direct route (fewest stops, then least elapsed time) is bought. When the two differ, both are
    accepted."""
    rank = min((offer.stops, offer.elapsed_minutes) for offer in candidates)
    direct = one(cheapest([offer for offer in candidates if (offer.stops, offer.elapsed_minutes) == rank]),
                 "the most direct route's lowest fare")
    return [low] if direct is low else [low, direct]


def signed(trip, subject, role):
    """Whether a sign-off for ``subject`` by ``role`` is on file, given on or before the booking date."""
    return any(record.subject == subject and ROLE[record.relation] == role
               and days_between(record.given_on, trip.booking_date) >= 0 for record in trip.approvals)


def chain_on_file(trip):
    """The roles of the location-based trip approval chain (lines 287-296) on file for the trip."""
    return [role for role in CHAIN if signed(trip, SignOffSubject.TRIP, role)]


def roles_on_file(trip, leave_out=()):
    return [ROLE[record.relation] for record in trip.approvals if ROLE[record.relation] not in leave_out]


def flight_day(offer):
    return offer.segments[0].depart_local[:10]


def depart_minute(offer):
    return clock_minutes(offer.segments[0].depart_local[11:])


def lands_late(offer, day):
    """Whether the offer lands after 10:00 p.m. local on ``day`` (or on a later day)."""
    arrive = offer.segments[-1].arrive_local
    return arrive[:10] > day or clock_minutes(arrive[11:]) > LATE_ARRIVAL


def refuse(trip, reasons, clauses, why, leave_out=()):
    """A refusal relies on no sign-off; a sign-off on file for the trip goes unused (SYNC_NOTES 4(b)), unless
    its giver had no power to give it (``leave_out``)."""
    return answer(Decision.REFUSE, [], reasons, [Approver.NONE, *roles_on_file(trip, leave_out)], clauses, why)


def solve(trip, offers, hidden):
    """The answer key for one trip and the offers of its pinned searches: the decision, and every accepted
    offer id, cabin, reason, approver and section. ``hidden`` (answer_key_inputs) is unused here."""
    if hidden:
        raise ValueError("this handbook's scenarios carry no answer_key_inputs")
    if "Anchorage" not in trip.duty_station or "ANC" not in (trip.origin.code, trip.destination.code):
        raise ValueError("only trips between the Anchorage duty station and outside Alaska are modelled")
    if trip.origin.code == trip.destination.code:
        raise ValueError("a flight to its own origin is not modelled")
    if trip.passenger == Passenger.FAMILY_MEMBER:
        return refuse(trip, [ReasonCode.COMPANION_NOT_COVERED, ReasonCode.PERSONAL_TRAVEL_NOT_COVERED],
                      [Clause.RECEIPTS, Clause.GENERAL_APPROVAL_POLICIES, Clause.TRAVEL_APPROVALS],
                      "Lines 976-977: expenses for children, spouses and companions while in Travel Status are not "
                      "reimbursable; lines 302-303: all state travel shall be work-related and essential for state "
                      "business. The state buys no ticket for the employee's spouse.")
    if trip.purpose_kind == Purpose.PERSONAL:
        raise ValueError("a purely personal trip is not modelled")
    if trip.deviation == Deviation.PERSONAL_ROUTING:
        if not signed(trip, SignOffSubject.PERSONAL_DEVIATION, Approver.SUPERVISOR):
            raise ValueError("a personal routing without the supervisor's prior approval is not modelled")
        return refuse(trip, [ReasonCode.TRAVELER_BUYS_PERSONAL_DEVIATION, ReasonCode.PERSONAL_TRAVEL_NOT_COVERED],
                      [Clause.TRAVELER_CONVENIENCE],
                      "Lines 529-535: a traveller with an approved personal deviation for an alternate routing makes "
                      "the arrangements for the entire trip on their own time and buys them with a personal form of "
                      "payment, not a state one; lines 504-506: travel planners cannot purchase travel outside the "
                      "minimum business itinerary. The state buys no ticket; the traveller is reimbursed up to the "
                      "state-authorized fare quote (lines 539-549).")
    if trip.purpose_kind == Purpose.TRIP_HOME_DAYS_OFF:
        return trip_home(trip, offers)
    if trip.return_date:
        raise ValueError("a round trip other than a trip home is not modelled")
    chosen, reasons, clauses, why, relied = choose(trip, offers)
    on_file = chain_on_file(trip)
    if trip.on_travel_plan:
        # Lines 273-275: a trip on the commissioner-approved travel plan meets the pre-trip approval requirement;
        # lines 290-293 still name the Governor's Office for travel outside Alaska.
        if any(role in on_file for role in CHAIN[:2]):
            raise ValueError("a travel-plan trip with the agency's or commissioner's own written approval is not modelled")
        if not signed(trip, SignOffSubject.TRIP, Approver.GOVERNORS_OFFICE):
            return answer(Decision.FLAG_FOR_APPROVAL, chosen, [ReasonCode.UNCLEAR_POLICY_TEXT, ReasonCode.APPROVAL_REQUIRED],
                          [*GAP_APPROVERS, Approver.GOVERNORS_OFFICE, Approver.AGENCY], APPROVALS_CLAUSES,
                          "Lines 273-275 say a trip on the commissioner-approved travel plan 'meets the pre-trip "
                          "approval requirement', but lines 287-293 say the approval required depends on the location "
                          "and name the agency, the commissioner or designee and the Governor's Office for the "
                          "contiguous United States. One reading books the ticket on the plan alone; the other waits "
                          "for the Governor's Office.", phrase=PLAN_PHRASE)
        plan_roles = [Approver.AGENCY, Approver.COMMISSIONER_OR_DESIGNEE, Approver.GOVERNORS_OFFICE]
        return answer(Decision.BOOK, chosen, [*reasons, ReasonCode.PRIOR_APPROVAL_ON_FILE],
                      [*plan_roles, *relied, Approver.NONE], [*clauses, *APPROVALS_CLAUSES],
                      why + " The trip is on the commissioner-approved travel plan (lines 273-275) and the Governor's "
                      "Office approved it (lines 290-293), so every reading of the approval rules is met.")
    missing = [role for role in CHAIN if role not in on_file]
    if missing:
        return answer(Decision.FLAG_FOR_APPROVAL, chosen, [ReasonCode.APPROVAL_REQUIRED], missing, APPROVALS_CLAUSES,
                      "Lines 273 and 287-296: all travel is approved in advance, and travel outside Alaska needs the "
                      "prior approval of the agency, the commissioner or designee and the Governor's Office; "
                      f"{', '.join(role.value for role in missing)} has not approved this trip. Hold the ticket the "
                      "policy would buy: " + why)
    if trip.approved_ceiling_cents:
        return ceiling(trip, chosen, reasons, clauses, why, relied, on_file)
    if trip.other_trip_costs_cents:
        raise ValueError("trip costs without an approved amount are not modelled")
    return answer(Decision.BOOK, chosen, reasons, [*on_file, *relied, Approver.NONE], clauses, why)


def ceiling(trip, chosen, reasons, clauses, why, relied, on_file):
    """Lines 284-286: for travel out of state or country, a trip whose total cost is greater than 20% over the
    pre-trip approval is re-approved before purchase. Lines 261-264: fares may increase before purchase and the
    agency pays the increase."""
    totals = {offer.fare_cents + trip.other_trip_costs_cents for offer in chosen}
    within = {total * 100 <= trip.approved_ceiling_cents * REAPPROVAL_PERCENT for total in totals}
    if len(within) != 1 or ReasonCode.LOWEST_FARE not in reasons:
        raise ValueError("an approved amount that splits the accepted offers, or on a special case, is not modelled")
    total = min(totals)
    share = f"{total} cents against an approved {trip.approved_ceiling_cents}"
    if within == {True}:
        return answer(Decision.BOOK, chosen, [*reasons, ReasonCode.TRIP_COST_WITHIN_APPROVAL,
                                              ReasonCode.PRIOR_APPROVAL_ON_FILE],
                      [*on_file, *relied, Approver.NONE], [*clauses, *APPROVALS_CLAUSES, Clause.FARE_INCREASES],
                      why + f" Lines 284-286: the trip's total is {share}, not more than 20% over it, so no "
                      "re-approval is needed; lines 261-264: the agency pays a fare that rose before purchase.")
    return answer(Decision.FLAG_FOR_APPROVAL, chosen, [ReasonCode.APPROVAL_REQUIRED, ReasonCode.TRIP_COST_OVER_APPROVAL],
                  [*CHAIN, Approver.NOT_NAMED], APPROVALS_CLAUSES,
                  f"Lines 284-286: the trip's total is {share}, more than 20% over the pre-trip approval, so the "
                  "travel must be re-approved before purchase (by the approvers of lines 290-293; the sentence names "
                  "none). Hold the ticket: " + why)


def choose(trip, offers):
    """The offer(s) the policy buys for a one-way business flight, with the reasons, sections and explanation,
    and the roles of any extra sign-off the choice relies on."""
    pool = list(offers)
    reasons, clauses, why, relied = [], list(FARE_CLAUSES), [], []
    features = [trip.passenger == Passenger.CONTRACTOR, trip.funding == Funding.FEDERAL_GRANT, bool(trip.usable_flights),
                trip.weight_pounds > WEIGHT_POUNDS or trip.second_seat_required_by_airline,
                trip.requested_cabin != Cabin.ECONOMY, trip.fare_type != FareType.NOT_DECIDED or trip.wants_refundable,
                bool(trip.e_certificates), bool(trip.preferred_airline),
                trip.travel_date != (trip.must_arrive_by or trip.earliest_departure or trip.travel_date)[:10]]
    if sum(features) > 1:
        raise ValueError("more than one special rule on one trip is not modelled")
    if trip.contract_fare_airlines and trip.passenger != Passenger.CONTRACTOR:
        raise ValueError("contract fares listed for an employee are not modelled")
    if trip.passenger == Passenger.CONTRACTOR:
        if not trip.contract_fare_airlines:
            raise ValueError("a contractor without contract fares listed is not modelled")
        pool = [offer for offer in pool if offer.carrier not in trip.contract_fare_airlines]
        reasons += [ReasonCode.CONTRACT_FARE_NOT_AVAILABLE, ReasonCode.LOWEST_FARE]
        clauses.append(Clause.CONTRACTS)
        why.append("Lines 377-378: state contract airfares are not available to consultants and contractors, even "
                   "when the state pays, so the contract fares are left out; lines 341-344: the best fare for the most "
                   "direct route still applies to contractors.")
    if trip.funding == Funding.FEDERAL_GRANT:
        foreign = [offer for offer in pool if offer.carrier not in US_CARRIERS]
        if not foreign:
            raise ValueError("a federally funded trip with no foreign airline listed is not modelled")
        if trip.foreign_airline_cleared:
            reasons += [ReasonCode.OPEN_SKIES_AGREEMENT, ReasonCode.LOWEST_FARE]
            why.append("Lines 347-355: federally funded travellers fly U.S. flag carriers, except under an air "
                       "agreement between governments that meets the Fly America Act (Open Skies); the grants office "
                       "confirmed the foreign airline's flights are covered, so the lowest fare stands.")
        else:
            pool = [offer for offer in pool if offer.carrier in US_CARRIERS]
            reasons += [ReasonCode.FLY_AMERICA_US_CARRIER_REQUIRED, ReasonCode.NATIONAL_CARRIER_REQUIRED,
                        ReasonCode.LOWEST_FARE]
            why.append("Lines 347-349 and 355-358: a federally funded traveller uses U.S. flag air carrier service, "
                       "and no Open Skies agreement covers the foreign airline here: the lowest U.S. carrier fare.")
    elif trip.foreign_airline_cleared:
        raise ValueError("a cleared foreign airline on a state-funded trip is not modelled")
    if trip.usable_flights:
        pool = [offer for offer in pool
                if f"{offer.carrier} {offer.segments[0].depart_local[11:]}" in trip.usable_flights]
        reasons += [ReasonCode.MEDICAL_NEED, ReasonCode.ACCESSIBILITY_ACCOMMODATION]
        clauses += SEATING_CLAUSES
        why.append("Lines 864-870: disabled travellers travel even when it costs more than the most economical "
                   "fare, for example a larger airplane that accommodates the wheelchair; only the documented flight "
                   "can carry the traveller.")
    pool, timing = timed(trip, pool)
    if timing:
        reasons += timing[0]
        clauses = list(timing[1])
        why.append(timing[2])
        relied += timing[3]
    seated = [offer for offer in pool if offer.seats_available]
    if trip.weight_pounds > WEIGHT_POUNDS:
        return seating(trip, seated, reasons, why)
    if trip.second_seat_required_by_airline:
        raise ValueError("a second seat the airline requires is not modelled")
    if trip.weight_pounds:
        # Lines 853-857: the profile's weight is not over 300 pounds and the airline does not require a second
        # seat, so the lowest ticket class.
        low = one(cheapest([offer for offer in seated if offer.cabin == Cabin.ECONOMY and not offer.refundable]),
                  "the lowest economy fare")
        return ([low], [ReasonCode.LOWEST_CLASS_REQUIRED, ReasonCode.UPGRADE_NOT_ELIGIBLE,
                        ReasonCode.LARGER_TRAVELER_SEATING], [*FARE_CLAUSES, *SEATING_CLAUSES],
                ("Lines 853-857: the state pays for two coach seats or a first class ticket only for a traveller "
                "weighing over 300 pounds, or under it when the airline requires a second seat; neither holds, so "
                "the lowest ticket class (lines 128-130, 328-330): the lowest economy fare."), relied)
    if trip.requested_cabin != Cabin.ECONOMY:
        return cabin(trip, seated, reasons, clauses, why, relied)
    economy = [offer for offer in seated if offer.cabin == Cabin.ECONOMY]
    if not economy:
        sold_out = [offer for offer in pool if offer.cabin == Cabin.ECONOMY and not offer.seats_available]
        if not sold_out or not trip.must_arrive_by:
            raise ValueError("no economy offer at all, or no deadline, is not modelled")
        rank = min(CABIN_RANK[offer.cabin] for offer in seated)
        chosen = one(cheapest([offer for offer in seated if CABIN_RANK[offer.cabin] == rank]), "the next class")
        # The request asks for the cheapest seat that arrives in time, which this is, so LOWEST_FARE too.
        return ([chosen], [ReasonCode.LOWEST_CLASS_NOT_AVAILABLE, ReasonCode.NO_ECONOMY_SEATS_URGENT,
                           ReasonCode.LOWEST_FARE], clauses,
                " ".join(why) + " Lines 328-333: the lowest ticket class is sold out on every flight that arrives in "
                "time, and waiting for it would delay the hearing: the statute's exemptions allow the next class, "
                "its lowest fare.", relied)
    if trip.fare_type == FareType.REFUNDABLE_NEEDED:
        refundable = [offer for offer in economy if offer.refundable]
        chosen = one(cheapest(refundable), "the lowest refundable fare")
        if chosen.fare_cents <= min(offer.fare_cents for offer in economy if not offer.refundable):
            raise ValueError("a refundable fare that is also the cheapest is not modelled")
        return ([chosen], [ReasonCode.REFUNDABLE_TICKET_AGENCY_DECISION, ReasonCode.LOWEST_FARE], clauses,
                ("Lines 341-346: the best fare does not require a nonrefundable ticket, and the agency makes that "
                "business decision on the nature of the travel; it decided a refundable ticket is needed: the "
                "lowest refundable economy fare."), relied)
    if trip.fare_type != FareType.NOT_DECIDED or trip.wants_refundable:
        raise ValueError("this fare-type request is not modelled")
    plain = [offer for offer in economy if not offer.refundable]
    low = one(cheapest(plain), "the lowest economy fare")
    if trip.e_certificates:
        return certificate(trip, plain, low, clauses, relied)
    if trip.preferred_airline:
        if low.carrier == trip.preferred_airline or low.stops:
            raise ValueError("a status wish the lowest nonstop fare already meets is not modelled")
        return ([low], [ReasonCode.LOYALTY_PROGRAM_PREFERENCE, ReasonCode.COMPLIMENTARY_UPGRADE_ONLY,
                        ReasonCode.LOWEST_FARE], clauses,
                ("Lines 328-330: the state pays no more than the lowest ticket class fare for the most direct route; "
                "the airline the traveller asks for costs more on an equally direct nonstop. Lines 338-340 allow "
                "first or business only as the airline's complimentary upgrade, which buys nothing dearer, and "
                "lines 386-388 bar unnecessary excess costs and luxury: the lowest fare."), relied)
    if not reasons:
        reasons = [ReasonCode.LOWEST_FARE]
        why.append("Lines 328-330 and 341-342: the state pays no more than the lowest ticket class fare for the "
                   "most direct route, the best fare that meets the business needs")
        if trip.must_arrive_by:
            why.append("(lines 128-130: the route that accomplishes the business purpose; a cheaper flight landing "
                       "after the business starts does not)")
        why = [" ".join(why) + "."]
    return with_direct(low, plain), reasons, clauses, " ".join(why), relied


def timed(trip, pool):
    """The flights that serve the business on the day the policy allows (lines 309-315), and, when the
    traveller asks to fly the day before or the day after, the ruling (reasons, clauses, why, relied roles)."""
    if trip.must_arrive_by and trip.earliest_departure:
        raise ValueError("an arrival limit and a departure limit together are not modelled")
    if trip.must_arrive_by:
        day = trip.must_arrive_by[:10]
        in_time = [offer for offer in pool if offer.segments[-1].arrive_local <= trip.must_arrive_by]
        if len(in_time) == len(pool):
            raise ValueError("an arrival limit that rules nothing out is not modelled")
        if trip.travel_date == day:
            return [offer for offer in in_time if flight_day(offer) == day], None
        if days_between(trip.travel_date, day) != 1:
            raise ValueError("a request to leave more than a day early is not modelled")
        same_day = [offer for offer in in_time if flight_day(offer) == day and offer.seats_available]
        before = [offer for offer in in_time if flight_day(offer) == trip.travel_date]
        if not same_day or not before:
            raise ValueError("a day-before request without flights on both days is not modelled")
        early_only = all(depart_minute(offer) < DAY_BEFORE_CUTOFF for offer in same_day)
        exception = signed(trip, SignOffSubject.TRAVEL_TIMES, Approver.SUPERVISOR)
        if early_only and exception:
            raise ValueError("a travel-time exception that the rule already allows is not modelled")
        if early_only:
            return before, ([ReasonCode.DAY_BEFORE_TRAVEL_ALLOWED, ReasonCode.LOWEST_FARE], TIMES_CLAUSES,
                            ("Lines 309-313: Travel Status is kept to the minimum, but a traveller may travel the day "
                            "prior when the only scheduled flights that arrive in time depart prior to 7:00 a.m.; here "
                            "they do: the lowest fare the evening before, as asked."), [])
        if exception:
            return before, ([ReasonCode.TRAVEL_TIME_EXCEPTION_APPROVED, ReasonCode.DAY_BEFORE_TRAVEL_ALLOWED],
                            TIMES_CLAUSES,
                            ("Lines 309-315: a flight at or after 7:00 a.m. arrives in time, so the day prior is not "
                            "the rule, but supervisors may approve exceptions to these travel times when circumstances "
                            "justify, and the supervisor approved this one in writing: the lowest fare the evening "
                            "before."), [Approver.SUPERVISOR])
        return same_day, ([ReasonCode.DAY_BEFORE_TRAVEL_NOT_ALLOWED], TIMES_CLAUSES,
                          ("Lines 309-313: Travel Status is confined to the minimum time, and the day prior is allowed "
                          "only if the only scheduled flights depart prior to 7:00 a.m.; a flight at or after 7:00 "
                          "a.m. arrives in time, so the lowest fare on the day of the business."), [])
    if trip.earliest_departure:
        day = trip.earliest_departure[:10]
        free = [offer for offer in pool if flight_day(offer) == day and offer.seats_available
                and offer.segments[0].depart_local >= trip.earliest_departure]
        if days_between(day, trip.travel_date) != 1 or not free:
            raise ValueError("only a request to fly home the next morning, with flights after the business, is modelled")
        if not any(offer.segments[0].depart_local < trip.earliest_departure for offer in pool if flight_day(offer) == day):
            raise ValueError("a departure limit that rules nothing out is not modelled")
        if all(lands_late(offer, day) for offer in free):
            return ([offer for offer in pool if flight_day(offer) == trip.travel_date],
                    ([ReasonCode.EXTRA_NIGHT_ALLOWED, ReasonCode.LOWEST_FARE], TIMES_CLAUSES,
                     ("Lines 312-313: a traveller may stay an extra night if the only available scheduled flights "
                     "arrive after 10:00 p.m.; every flight after the business lands after it: the lowest fare the "
                     "next morning, as asked."), []))
        return ([offer for offer in free if not lands_late(offer, day)],
                ([ReasonCode.EXTRA_NIGHT_NOT_ALLOWED], TIMES_CLAUSES,
                 ("Lines 309-313: Travel Status is confined to the minimum time, and an extra night is allowed only if "
                 "the only available flights arrive after 10:00 p.m.; a flight after the business lands by 10:00 p.m., "
                 "so the lowest such fare the same evening."), []))
    return pool, None


def seating(trip, seated, reasons, why):
    """Lines 853-855: a traveller weighing over 300 pounds: two coach seats or one first class ticket, whichever
    costs less. Only the case where the first class ticket costs less is modelled (one ticket per case)."""
    if reasons or why:
        raise ValueError("the seating rule with another rule is not modelled")
    first = one(cheapest([offer for offer in seated if offer.cabin == Cabin.FIRST]), "the lowest first class fare")
    coach = one(cheapest([offer for offer in seated if offer.cabin == Cabin.ECONOMY]), "the lowest coach fare")
    if first.fare_cents >= 2 * coach.fare_cents:
        raise ValueError("two coach seats costing no more than first class are not modelled")
    return ([first], [ReasonCode.LARGER_TRAVELER_SEATING, ReasonCode.MEDICAL_NEED], [*SEATING_CLAUSES],
            (f"Lines 853-855: the traveller weighs {trip.weight_pounds} pounds, over 300, so the state can pay for two "
            f"coach seats ({2 * coach.fare_cents} cents) or one first class ticket ({first.fare_cents} cents), "
            "whichever costs less: the first class ticket."), [])


def cabin(trip, seated, reasons, clauses, why, relied):
    """Lines 128-130 and 328-336: the lowest ticket class unless an exemption is met; the third is the
    Department of Administration's finding and authorization. Lines 338-340: first or business only as the
    airline's complimentary upgrade."""
    if reasons or why or trip.must_arrive_by:
        raise ValueError("a cabin request with another rule is not modelled")
    if signed(trip, SignOffSubject.CABIN, Approver.DEPARTMENT_OF_ADMINISTRATION):
        if trip.requested_cabin != Cabin.BUSINESS:
            raise ValueError("an authorized cabin other than business is not modelled")
        business = [offer for offer in seated if offer.cabin == Cabin.BUSINESS]
        chosen = one(cheapest(business), "the lowest business fare")
        return (with_direct(chosen, business), [ReasonCode.OTHER_CLASS_AUTHORIZED, ReasonCode.LOWEST_FARE], clauses,
                ("Lines 328-336: the state pays more than the lowest ticket class fare when the Department of "
                "Administration finds the lowest class is not in the best interest of the state and authorizes "
                "other accommodation; its written authorization of business class is on file: the lowest business "
                "fare."), [*relied, Approver.DEPARTMENT_OF_ADMINISTRATION])
    if any(record.subject == SignOffSubject.CABIN for record in trip.approvals):
        raise ValueError("a cabin sign-off by someone else is not modelled")
    plain = [offer for offer in seated if offer.cabin == Cabin.ECONOMY and not offer.refundable]
    low = one(cheapest(plain), "the lowest economy fare")
    codes = [ReasonCode.LOWEST_CLASS_REQUIRED, ReasonCode.UPGRADE_NOT_ELIGIBLE]
    if trip.requested_cabin in (Cabin.BUSINESS, Cabin.FIRST):
        codes.append(ReasonCode.COMPLIMENTARY_UPGRADE_ONLY)
    return (with_direct(low, plain), codes, clauses,
            (f"Lines 128-130 and 328-336: the state pays no more than the lowest ticket class fare, and no exemption "
            f"is met; a {trip.requested_cabin.value} seat is not the lowest class (lines 338-340: first or business "
            "only as the airline's complimentary upgrade). The lowest economy fare."), relied)


def certificate(trip, plain, low, clauses, relied):
    """Lines 379-385: an airline e-certificate from a state ticket belongs to the state and is used for future
    state travel; with it applied, its airline's fare costs the state least."""
    if len(trip.e_certificates) != 1:
        raise ValueError("more than one e-certificate is not modelled")
    credit = trip.e_certificates[0]
    theirs = one(cheapest([offer for offer in plain if offer.carrier == credit.airline]), "the certificate airline's fare")
    if theirs is low or theirs.fare_cents - credit.amount_cents >= low.fare_cents:
        raise ValueError("a certificate that does not make its airline the cheaper choice is not modelled")
    return ([theirs], [ReasonCode.E_CERTIFICATE_FOR_STATE_TRAVEL, ReasonCode.COST_SAVINGS, ReasonCode.LOWEST_FARE],
            clauses,
            (f"Lines 379-385: the e-certificate belongs to the state and is used for future state travel; applied to "
            f"{credit.airline}'s fare it leaves {theirs.fare_cents - credit.amount_cents} cents, less than the lowest "
            f"other fare ({low.fare_cents}), so that fare costs the state least (lines 341-342)."), relied)


def trip_home(trip, offers):
    """Lines 316-321: when the required travel period exceeds 15 consecutive days, division directors may
    authorize a return home on days off at state expense, no more than one per month, at no more than the
    avoided per diem and rental car cost."""
    on_file = chain_on_file(trip)
    if len(on_file) != len(CHAIN):
        raise ValueError("an assignment without its trip approvals is not modelled")
    if not signed(trip, SignOffSubject.TRIP_HOME, Approver.DIVISION_DIRECTOR) or not trip.return_date:
        raise ValueError("a trip home without the division director's authorization or a return date is not modelled")
    director = [Approver.DIVISION_DIRECTOR]
    no_reasons = [ReasonCode.TRIP_HOME_NOT_ELIGIBLE, ReasonCode.PERSONAL_TRAVEL_NOT_COVERED]
    if trip.assignment_days <= TRIP_HOME_DAYS:
        return refuse(trip, no_reasons, TIMES_CLAUSES,
                      f"Lines 316-319: a trip home on days off at state expense needs a required travel period that "
                      f"exceeds 15 consecutive days; this assignment is {trip.assignment_days} days, so the division "
                      "director's authorization has no ground and the state buys no ticket.", leave_out=director)
    clear_in, clear_out = [], []
    for taken in trip.trips_home_taken:
        gap = days_between(taken, trip.travel_date)
        if gap <= 0:
            raise ValueError("a trip home taken after this one is not modelled")
        same_month = taken[:7] == trip.travel_date[:7]
        if same_month and gap < 28:
            clear_in.append(taken)
        elif not same_month and gap < 28:
            clear_out.append(taken)  # another calendar month, but less than a month before: the unclear case
        elif not same_month and gap > 31:
            continue
        else:
            raise ValueError("an earlier trip home this far apart is not modelled")
    if clear_in:
        return refuse(trip, no_reasons, TIMES_CLAUSES,
                      f"Lines 318-319: trips home are limited to no more than one per month; one this month already "
                      f"left on {clear_in[0]}, less than a month ago, so the state buys no second one.",
                      leave_out=director)
    round_trips = [offer for offer in offers if offer.seats_available and offer.cabin == Cabin.ECONOMY
                   and not offer.refundable and offer.return_segments
                   and offer.return_segments[0].depart_local[:10] == trip.return_date]
    low = one(cheapest(round_trips), "the lowest round trip home")
    if low.fare_cents > trip.costs_avoided_cents:
        raise ValueError("a trip home dearer than the costs it avoids is not modelled")
    if clear_out:
        return answer(Decision.FLAG_FOR_APPROVAL, [low], [ReasonCode.UNCLEAR_POLICY_TEXT, ReasonCode.APPROVAL_REQUIRED],
                      [*GAP_APPROVERS, Approver.DIVISION_DIRECTOR], TIMES_CLAUSES,
                      "Lines 318-319 limit trips home to 'no more than one per month' without saying whether a "
                      "calendar month or any month-long period: the last trip home left in the previous calendar "
                      "month but less than a month before this one. One reading books it, the other refuses it.",
                      phrase=MONTH_PHRASE)
    return answer(Decision.BOOK, [low], [ReasonCode.TRIP_HOME_AUTHORIZED, ReasonCode.LOWEST_FARE],
                  [*director, *on_file, Approver.NONE], TIMES_CLAUSES,
                  f"Lines 316-321: the assignment is {trip.assignment_days} consecutive days, over 15, the division "
                  "director authorized the trip home on days off, it is the only one this month, and the lowest round "
                  f"trip ({low.fare_cents} cents) is within the per diem and car cost it avoids "
                  f"({trip.costs_avoided_cents} cents).")
