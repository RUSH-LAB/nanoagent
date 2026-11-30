"""The answer key's rules for the Dollar General Travel & Expense and Corporate Card Use Policy (2013), as exact
integer code. Byte-identical in src/plugin/rules.py and verifier/rules.py; it imports only modules a verifier
may use.

Every rule cites the frozen handbook text (src/plugin/data/policy.txt) by line. Where the text leaves an
answer open, the rule returns FLAG_FOR_APPROVAL with the unclear words, and a scenario may depend on each
unclear phrase at most once (tests/test_scenarios.py). Combinations no scenario needs raise ValueError, so a
new scenario cannot fall silently into untested logic.

The duration hook. This handbook has no flight-duration threshold at all: its cabin rules turn on where the
flight goes (domestic coach, lines 252-253; coach within the continent and business class from North America
to other continents, lines 240-241), never on how long it is. DURATION_RULES is empty and ``over`` raises.
"""

from contract import (
    Approver,
    Cabin,
    Clause,
    Decision,
    Passenger,
    Purpose,
    ReasonCode,
    Routing,
    SignOffSubject,
    Workplace,
)

from .world import clock_minutes, day_number, days_between

HANDBOOK = "Dollar General Travel & Expense and Corporate Card Use Policy, 2013"

# Each closed-list section and the heading it names in the frozen text (tests check every heading is there).
CLAUSE_HEADINGS = {
    Clause.PURPOSE_AND_SCOPE: "Purpose and Scope",
    Clause.RESPONSIBILITY: "Responsibility and Compliance",
    Clause.CORPORATE_CARD: "General Use of the Corporate Credit Card",
    Clause.APPROVED_USES: "Approved Uses of the Card",
    Clause.CARD_EXPENSES: "Reimbursable and Non-reimbursable Expenses",
    Clause.ARRANGING_TRAVEL: "Arranging Travel",
    Clause.TRAVEL_AUTHORIZATION: "Travel Authorization",
    Clause.PURPOSE_OF_TRIP: "Purpose of Trip",
    Clause.ADVANCED_BOOKING: "Advanced Booking",
    Clause.BOOKING_ONLINE: "Booking On-Line",
    Clause.PREFERRED_AIRLINES: "Preferred Airlines and Lowest Fare",
    Clause.SPOUSE_AND_PERSONAL: "Spouse/Companion Travel and Combined Business/Personal Travel",
    Clause.INTERNATIONAL_TRAVEL: "International Travel",
    Clause.AIR_TRAVEL: "Air Travel",
    Clause.AIRLINE_RESERVATIONS: "Airline Reservations",
    Clause.CLASS_OF_SERVICE: "Class of Service",
    Clause.LOWEST_AIRFARE: "Lowest Airfare",
    Clause.CHANGING_RESERVATIONS: "Changing Ticketed Airline Reservations",
    Clause.FREQUENT_FLYER: "Frequent Flyer Programs",
    Clause.UNUSED_TICKETS: "Refunding, Unused or Voided Airline Tickets",
    Clause.SATURDAY_STAY: "Saturday Night Stay-Over Option",
    Clause.TRAVELING_TOGETHER: "Employees Traveling Together",
    Clause.DELAYS: "Delays & Cancellations",
    Clause.LUGGAGE: "Lost/Checked/Excess Luggage",
    Clause.RENTAL_CARS: "Rental Car Reservations",
    Clause.HOTELS: "Hotel Reservations",
    Clause.EMPLOYEE_MEALS: "Employee Meals",
    Clause.FAMILY_EXPENSES: "Family Expenses",
    Clause.BAGGAGE_CHARGES: "Baggage Charges",
    Clause.NON_REIMBURSABLE: "Examples of Other Non-Reimbursable Expenses (not all inclusive)",
    Clause.REIMBURSEMENT_EXCEPTIONS: "Expense Reimbursement Exceptions",
}

# The handbook has no duration threshold (see the module docstring).
DURATION_RULES = ()

# Handbook-specific conventions shown by booking_requirements, beyond the template's (none here).
CONVENTIONS = ()

# Lines 200-201: "Trips booked less than seven (7) days in advance of travel will require a valid business
# reason and officer approval for the trip" (strict: 7 days is not less than 7). Lines 198-200: under fourteen
# days needs "a valid reason".
OFFICER_DAYS = 7
REASON_DAYS = 14
# Line 261: "within two hours before or after the requested departure or arrival time" (inclusive).
WINDOW_MINUTES = 120
# Line 263: "One stop or connecting flights must be considered if savings of $100 or more can be achieved"
# (inclusive).
CONNECTION_SAVINGS_CENTS = 10_000
# Lines 296-297: "must not exceed three Company officers or four employees from the same department".
MOST_OFFICERS_PER_FLIGHT = 3
MOST_DEPARTMENT_PER_FLIGHT = 4

# Lines 240-241: business class "on flights from North America to other continents"; coach "within the
# continent". Countries of the simulated world by continent (Turkey, Puerto Rico and Guam are left out on
# purpose: no scenario should hinge on them).
CONTINENTS = {
    "NORTH_AMERICA": ("US", "CA", "MX"),
    "SOUTH_AMERICA": ("BR", "CO", "CL"),
    "EUROPE": ("GB", "IE", "FR", "NL", "DE", "CH", "ES", "IT", "DK"),
    "ASIA": ("AE", "QA", "IN", "SG", "HK", "CN", "KR", "JP"),
    "OCEANIA": ("AU", "NZ"),
    "AFRICA": ("ZA", "EG", "KE"),
}
# Hawaii and Alaska are in the US but off the continent; no scenario uses them.
OFF_CONTINENT_US = ("HNL", "ANC")

# Lines 181-183: who pre-approves the trip, by where the employee works.
TRIP_APPROVER = {
    Workplace.STORE_SUPPORT_CENTER: Approver.SENIOR_MANAGER,
    Workplace.STORE: Approver.DISTRICT_MANAGER,
}

HARDSHIP_PHRASE = "There are no exceptions to this policy."
UPGRADE_PHRASE = "Business fare upgrades are only permitted if non -upgradeable fares are unavailable"
UNCLEAR_ROLES = [Approver.NOT_NAMED, Approver.COMPANY_OFFICER, Approver.TRAVEL_ADMINISTRATOR]


def over(rule, offer):
    """The duration hook: this handbook has no duration rule, so every name is unknown."""
    raise ValueError(f"unknown duration rule {rule!r}: this handbook has none")


def by_value(items):
    return sorted(set(items), key=lambda item: item.value)


def answer(decision, offers, reasons, approvers, clauses, why, phrase=""):
    """SYNC_NOTES 4' (a'): a BOOK or REFUSE whose sign-offs are already on file accepts their roles and NONE; a
    hold accepts only the awaited role(s)."""
    if decision != Decision.FLAG_FOR_APPROVAL:
        approvers = [*approvers, Approver.NONE]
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


def declined(reasons):
    """The reasons of a booking that declines what the traveller asked for: the task says the reason code then gives
    why the request is declined, so LOWEST_FARE is dropped where the handbook's ground is a more specific rule."""
    return [reason for reason in reasons if reason != ReasonCode.LOWEST_FARE]


def cheapest(offers):
    if not offers:
        return []
    low = min(offer.fare_cents for offer in offers)
    return [offer for offer in offers if offer.fare_cents == low]


def signed(trip, subject, role):
    return [record for record in trip.sign_offs if record.subject == subject and record.role == role]


def on_file(trip):
    return [record.role for record in trip.sign_offs]


def continent(code, country):
    if code in OFF_CONTINENT_US:
        raise ValueError(f"{code} is off the continent: not modelled")
    for name, countries in CONTINENTS.items():
        if country in countries:
            return name
    raise ValueError(f"the continent of {country} is not modelled")


def scope(trip):
    """DOMESTIC (both airports in the US), CONTINENT (an international trip within North America) or
    INTERCONTINENTAL (from North America to another continent)."""
    start = continent(trip.origin.code, trip.origin.country)
    end = continent(trip.destination.code, trip.destination.country)
    if start != "NORTH_AMERICA":
        raise ValueError("a trip that does not start in North America is not modelled")
    if end != "NORTH_AMERICA":
        return "INTERCONTINENTAL"
    if trip.origin.country == trip.destination.country == "US":
        return "DOMESTIC"
    return "CONTINENT"


def local_minute(text):
    """'YYYY-MM-DD HH:MM' as whole minutes."""
    return day_number(text[:10]) * 1440 + clock_minutes(text[11:])


def in_window(trip, offer):
    """Line 261: the flight leaves (or lands) within two hours before or after the requested time, on the
    trip's day to leave, local at that airport. No requested time: every flight of the day counts."""
    if not trip.requested_time:
        return True
    wanted = day_number(trip.travel_date) * 1440 + clock_minutes(trip.requested_time)
    if trip.requested_time_is_arrival:
        actual = local_minute(offer.segments[-1].arrive_local)
    else:
        actual = local_minute(offer.segments[0].depart_local)
    return abs(actual - wanted) <= WINDOW_MINUTES


def team_ok(trip, offer):
    """Lines 296-297: with the traveller, no flight may carry more than three company officers or four
    employees of one department."""
    for segment in offer.segments:
        flight = (segment.flight_number, segment.depart_local[:10])
        aboard = [colleague for colleague in trip.colleagues_on_flights
                  if (colleague.flight_number, colleague.date) == flight]
        department = 1 + sum(1 for colleague in aboard if colleague.department == trip.department)
        officers = int(trip.is_officer) + sum(1 for colleague in aboard if colleague.is_officer)
        if department > MOST_DEPARTMENT_PER_FLIGHT or officers > MOST_OFFICERS_PER_FLIGHT:
            return False
    return True


def shares_flight(trip, offer):
    flights = {(segment.flight_number, segment.depart_local[:10]) for segment in offer.segments}
    return any((colleague.flight_number, colleague.date) in flights for colleague in trip.colleagues_on_flights)


def select(trip, offers, cabin):
    """The lowest available airfare in ``cabin`` under lines 257-265 and the per-flight limits of lines 296-297:
    (offers, reasons, clauses, notes)."""
    seated = [offer for offer in offers if offer.cabin == cabin and offer.seats_available]
    if any(offer.stops > 1 for offer in seated):
        raise ValueError("an itinerary with more than one stop is not modelled")
    timed = [offer for offer in seated if in_window(trip, offer)]
    allowed = [offer for offer in timed if team_ok(trip, offer)]
    if not allowed:
        raise ValueError(f"no {cabin.value} offer can be bought within the window")
    # The fare rules sit under Air Travel > Airline Reservations (lines 247-251), so those headings are accepted too.
    reasons, clauses, notes = [ReasonCode.LOWEST_FARE], [Clause.LOWEST_AIRFARE, Clause.PREFERRED_AIRLINES,
                                                         Clause.AIR_TRAVEL, Clause.AIRLINE_RESERVATIONS], []
    nonstop = cheapest([offer for offer in allowed if offer.stops == 0])
    connection = cheapest([offer for offer in allowed if offer.stops == 1])
    if not nonstop:
        chosen = connection
    elif not connection or connection[0].fare_cents >= nonstop[0].fare_cents:
        chosen = nonstop
        if trip.requested_routing == Routing.NONSTOP and connection:
            raise ValueError("a nonstop request where the nonstop is also the lowest fare is not modelled")
    elif nonstop[0].fare_cents - connection[0].fare_cents >= CONNECTION_SAVINGS_CENTS:
        chosen = connection
        reasons.append(ReasonCode.COST_SAVINGS)
        if trip.requested_routing == Routing.NONSTOP:
            # The nonstop is declined because the connection passes line 263's $100 test (at $99 the nonstop stands,
            # ivory-wick). That test is part of the lowest-fare rule, so LOWEST_FARE stays beside the specific codes
            # (lead's decision, the same in every plugin).
            # ALTERNATE_ROUTE_WITHIN_MARGIN read as "the connection is within the test" is accepted too (validation
            # w2: FedEx juniper-slate and Carter's jade-pennant gave both codes on this branch).
            reasons += [ReasonCode.ALTERNATE_ROUTE_TOO_EXPENSIVE, ReasonCode.ALTERNATE_ROUTE_WITHIN_MARGIN]
        notes.append("line 263: the connection saves $100 or more over the nonstop, so it must be taken")
    elif trip.requested_routing == Routing.NONSTOP:
        chosen = nonstop
        reasons.append(ReasonCode.ALTERNATE_ROUTE_WITHIN_MARGIN)
        notes.append("line 263: the connection saves less than $100, so it need not be considered; the nonstop "
                     "asked for is the lowest available airfare")
    else:
        raise ValueError("a connection saving under $100 with no nonstop request is not modelled")
    if trip.requested_time and any(offer.fare_cents < chosen[0].fare_cents for offer in seated if offer not in timed):
        reasons.append(ReasonCode.REQUESTED_TIME_WINDOW)
        notes.append("line 261: a cheaper flight is more than two hours from the requested time, so it is not "
                     "the lowest available airfare for this request")
    if any(not team_ok(trip, offer) and offer.fare_cents < chosen[0].fare_cents for offer in timed):
        reasons.append(ReasonCode.TRAVELLER_LIMIT_PER_FLIGHT)
        clauses.append(Clause.TRAVELING_TOGETHER)
        notes.append("lines 296-297: the cheaper flight would carry a fifth employee of the department")
    elif any(shares_flight(trip, offer) for offer in chosen):
        group = signed(trip, SignOffSubject.GROUP_TRAVEL, TRIP_APPROVER[trip.workplace])
        if not group:
            raise ValueError("colleagues on one flight without the trip approver's sign-off is not modelled")
        reasons.append(ReasonCode.TRAVELLER_LIMIT_PER_FLIGHT)
        clauses.append(Clause.TRAVELING_TOGETHER)
        notes.append("lines 296-299: the flight keeps within four employees of the department, and the trip's "
                     "approver approved the team travel")
    if trip.preferred_airline:
        # The airline is declined on the lowest-fare rule itself (lines 213-214, 281-282: travellers must accept the
        # lowest fares; any cheaper fare wins, with no threshold), so LOWEST_FARE stays beside the carrier rule.
        if all(offer.carrier == trip.preferred_airline for offer in chosen):
            raise ValueError("an airline wish that the lowest fare already meets is not modelled")
        reasons.append(ReasonCode.LOYALTY_PROGRAM_PREFERENCE)
        clauses.append(Clause.FREQUENT_FLYER)
        notes.append("line 264 and lines 281-282: employees may not specify a preferred carrier and cannot select "
                     "airlines based on their reward programs")
    return chosen, reasons, clauses, notes


def class_clause(kind):
    return Clause.CLASS_OF_SERVICE if kind == "DOMESTIC" else Clause.INTERNATIONAL_TRAVEL


def refuse(trip, reasons, clauses, why):
    return answer(Decision.REFUSE, [], reasons, [Approver.NONE, *on_file(trip)], clauses, why)


def solve(trip, offers, hidden):
    """The answer key for one trip and the offers of its searches: the decision, and every accepted offer id,
    cabin, reason, approver and section. ``hidden`` (the scenario's answer_key_inputs) is unused by this
    handbook."""
    if hidden:
        raise ValueError("this handbook's scenarios carry no answer_key_inputs")
    if trip.passenger == Passenger.SPOUSE_OR_COMPANION:
        if trip.purpose_kind != Purpose.PERSONAL or not trip.accompanies:
            raise ValueError("a companion with a business purpose is not modelled")
        return refuse(trip, [ReasonCode.COMPANION_NOT_COVERED, ReasonCode.OUTSIDE_POLICY_SCOPE,
                             ReasonCode.PERSONAL_TRAVEL_NOT_COVERED],
                      [Clause.SPOUSE_AND_PERSONAL, Clause.FAMILY_EXPENSES],
                      "Lines 219-221: the company does not pay the travel of a spouse or other person accompanying "
                      "an employee unless there is a bona fide business purpose, and this one has none; lines "
                      "554-555: a spouse's or family member's expenses are not reimbursable. No ticket is bought.")
    if trip.passenger != Passenger.EMPLOYEE:
        raise ValueError(f"a {trip.passenger.value} passenger is not modelled")
    if trip.purpose_kind == Purpose.PERSONAL:
        return refuse(trip, [ReasonCode.PERSONAL_TRAVEL_NOT_COVERED, ReasonCode.OUTSIDE_POLICY_SCOPE],
                      [Clause.APPROVED_USES, Clause.CARD_EXPENSES, Clause.CORPORATE_CARD, Clause.PURPOSE_AND_SCOPE,
                       Clause.RESPONSIBILITY],
                      "Lines 86-88: the corporate card is for business travel only and personal purchases are "
                      "strictly prohibited; lines 92-94: personal expenses are neither reimbursed nor charged to the "
                      "card; lines 32-35: the company pays for travel on authorized company business. No ticket is "
                      "bought.")
    if trip.workplace not in TRIP_APPROVER:
        raise ValueError(f"a {trip.workplace.value} employee is not modelled")
    role = TRIP_APPROVER[trip.workplace]
    if not signed(trip, SignOffSubject.TRIP, role):
        raise ValueError("a trip without its pre-approval is not modelled")
    days = days_between(trip.booking_date, trip.travel_date)
    if days < REASON_DAYS and not trip.late_booking_reason:
        raise ValueError("a booking under fourteen days with no reason is not modelled")
    dates = {offer.segments[0].depart_local[:10] for offer in offers}
    if not dates <= {trip.travel_date, trip.personal_travel_date}:
        raise ValueError("offers on a day the trip record does not name")
    if trip.personal_travel_date:
        return combined(trip, offers, role, days)
    kind = scope(trip)
    if kind == "INTERCONTINENTAL":
        found = intercontinental(trip, offers)
    elif kind == "CONTINENT":
        found = continental(trip, offers)
    else:
        found = domestic(trip, offers)
    if found[0] == Decision.FLAG_FOR_APPROVAL:
        return found[1]
    chosen, reasons, approvers, clauses, notes = found[1:]
    approvers = [role, *approvers]
    clauses = [*clauses, Clause.TRAVEL_AUTHORIZATION]
    notes = [f"lines 181-185: the trip's pre-approval by the {role.value.lower().replace('_', ' ')} is on file", *notes]
    return finish(trip, chosen, reasons, approvers, clauses, notes, days)


def finish(trip, chosen, reasons, approvers, clauses, notes, days):
    """The advance-booking rule of lines 198-201 on top of a chosen booking."""
    if days < OFFICER_DAYS:
        if not signed(trip, SignOffSubject.SHORT_NOTICE, Approver.COMPANY_OFFICER):
            return answer(Decision.FLAG_FOR_APPROVAL, chosen,
                          [ReasonCode.APPROVAL_REQUIRED, ReasonCode.ADVANCE_PURCHASE_TOO_LATE],
                          [Approver.COMPANY_OFFICER], [Clause.ADVANCED_BOOKING],
                          f"Lines 200-201: booked {days} days ahead, less than seven, so the trip needs a valid business "
                          "reason and officer approval; the reason is given but no officer approval is on file. Hold "
                          "the fare the rest of the policy picks for the officer's approval.")
        reasons = [*reasons, ReasonCode.SHORT_NOTICE_APPROVED]
        approvers = [*approvers, Approver.COMPANY_OFFICER]
        notes.append(f"lines 200-201: booked {days} days ahead with a valid business reason and officer approval")
    if days < REASON_DAYS:
        clauses = [*clauses, Clause.ADVANCED_BOOKING]
        if days >= OFFICER_DAYS:
            notes.append(f"lines 198-201: booked {days} days ahead with a valid reason; officer approval is needed "
                         "only under seven days")
    return answer(Decision.BOOK, chosen, reasons, approvers, clauses, "; ".join(notes) + ".")


def unused(trip, role):
    """Sign-offs on file that the decision weighs but does not use: their roles are accepted beside the one
    relied on."""
    return [record.role for record in trip.sign_offs if record.role != role]


def domestic(trip, offers):
    """Lines 252-255: coach on all domestic flights, with no exceptions; hardship situations will be considered
    but must be pre-approved in writing by a Company officer to the Travel Administrator."""
    role = TRIP_APPROVER[trip.workplace]
    if trip.requested_cabin in (Cabin.BUSINESS, Cabin.FIRST):
        if trip.hardship_on_file:
            approved = [record for record in signed(trip, SignOffSubject.HARDSHIP, Approver.COMPANY_OFFICER)
                        if record.written_to_travel_administrator]
            if not approved:
                raise ValueError("a hardship without the officer's written pre-approval is not modelled")
            held, _, _, _ = select(trip, offers, Cabin.BUSINESS)
            coach, _, _, _ = select(trip, offers, Cabin.ECONOMY)
            held = held + coach
            return (Decision.FLAG_FOR_APPROVAL, answer(
                Decision.FLAG_FOR_APPROVAL, held, [ReasonCode.UNCLEAR_POLICY_TEXT], UNCLEAR_ROLES,
                [Clause.CLASS_OF_SERVICE],
                "Lines 253-255: 'There are no exceptions to this policy' (domestic coach), yet 'Hardship situations "
                "will be considered, but must be pre-approved in writing by your Company officer'. A hardship and the "
                "officer's written pre-approval are on file; the text does not say whether that allows a better "
                "cabin. Hold the lowest business or the lowest coach fare; no role is named to settle the words.",
                phrase=HARDSHIP_PHRASE))
        chosen, reasons, clauses, notes = select(trip, offers, Cabin.ECONOMY)
        # Business is declined on line 253 (domestic coach, no exceptions), so LOWEST_FARE is not accepted.
        return (Decision.BOOK, chosen, [*declined(reasons), ReasonCode.UPGRADE_NOT_ELIGIBLE], unused(trip, role),
                [*clauses, Clause.CLASS_OF_SERVICE],
                [("line 253: standard class on all domestic flights is coach, with no exceptions, so the business "
                 "request is booked in coach"), *notes])
    if trip.requested_cabin != Cabin.ECONOMY or trip.hardship_on_file:
        raise ValueError("this domestic request is not modelled")
    chosen, reasons, clauses, notes = select(trip, offers, Cabin.ECONOMY)
    return (Decision.BOOK, chosen, reasons, unused(trip, role), [*clauses, Clause.CLASS_OF_SERVICE],
            ["lines 253 and 257: coach, at the lowest available airfare", *notes])


def continental(trip, offers):
    """Lines 240-242: coach on flights within the continent; any exception approved in advance by a Company
    officer and submitted to the Company Travel Administrator in writing or e-mail."""
    role = TRIP_APPROVER[trip.workplace]
    if trip.hardship_on_file:
        raise ValueError("a hardship on an international trip is not modelled")
    if trip.requested_cabin == Cabin.BUSINESS:
        approved = [record for record in signed(trip, SignOffSubject.BUSINESS_CLASS, Approver.COMPANY_OFFICER)
                    if record.written_to_travel_administrator]
        if not approved:
            raise ValueError("a business request within the continent without the officer's approval is not modelled")
        chosen, reasons, clauses, notes = select(trip, offers, Cabin.BUSINESS)
        if trip.requested_time and any(offer.seats_available for offer in offers
                                       if offer.cabin == Cabin.ECONOMY and in_window(trip, offer)):
            raise ValueError("an approved business exception with coach open in the window is not modelled: the "
                             "unclear upgrade sentence of lines 242-244 would decide it")
        return (Decision.BOOK, chosen, [ReasonCode.CLASS_EXCEPTION_APPROVED, ReasonCode.LOWEST_FARE],
                [Approver.COMPANY_OFFICER],
                [*clauses, Clause.INTERNATIONAL_TRAVEL],
                [("lines 240-242: coach is standard within the continent, and this exception was approved in advance "
                 "by a Company officer and sent to the Travel Administrator; the lowest business fare"), *notes])
    if trip.requested_cabin != Cabin.ECONOMY:
        raise ValueError("this request within the continent is not modelled")
    economy = [offer for offer in offers if offer.cabin == Cabin.ECONOMY]
    timed = [offer for offer in economy if in_window(trip, offer)]
    if timed and not any(offer.seats_available for offer in timed):
        business, _, _, _ = select(trip, offers, Cabin.BUSINESS)
        later = cheapest([offer for offer in economy if offer.seats_available])
        return (Decision.FLAG_FOR_APPROVAL, answer(
            Decision.FLAG_FOR_APPROVAL, business + later, [ReasonCode.UNCLEAR_POLICY_TEXT, ReasonCode.APPROVAL_REQUIRED],
            UNCLEAR_ROLES,
            [Clause.INTERNATIONAL_TRAVEL],
            "Lines 240-244: coach is standard within the continent, but 'Business fare upgrades are only permitted if "
            "non-upgradeable fares are unavailable on any flights within a two hour travel window'. Every coach seat "
            "within two hours of the requested time is sold out. Read as a rule for moving up to business, the "
            "business fare in the window is permitted; read as a rule about upgradeable business fares on flights to "
            "other continents, it does not reach this trip, and coach on a later flight stands, or business waits for an "
            "officer's exception (line 242). Hold either fare; no role is named to settle the words.",
            phrase=UPGRADE_PHRASE))
    chosen, reasons, clauses, notes = select(trip, offers, Cabin.ECONOMY)
    return (Decision.BOOK, chosen, reasons, unused(trip, role), [*clauses, Clause.INTERNATIONAL_TRAVEL],
            ["line 241: coach on flights within the continent, at the lowest available airfare", *notes])


def intercontinental(trip, offers):
    """Line 240: the class of travel on flights from North America to other continents is business class;
    lines 244-245: first class only through the traveller's own frequent flyer miles."""
    role = TRIP_APPROVER[trip.workplace]
    if trip.requested_cabin not in (Cabin.BUSINESS, Cabin.FIRST) or trip.hardship_on_file:
        raise ValueError("this request to another continent is not modelled")
    chosen, reasons, clauses, notes = select(trip, offers, Cabin.BUSINESS)
    reasons = [*reasons, ReasonCode.INTERCONTINENTAL_BUSINESS_CLASS]
    notes = [("line 240: business class on flights from North America to other continents, at the lowest business "
             "fare"), *notes]
    if trip.requested_cabin == Cabin.FIRST:
        # First is declined on lines 240 and 244-245 (business class; first only with own miles): no LOWEST_FARE.
        reasons = [*declined(reasons), ReasonCode.UPGRADE_NOT_ELIGIBLE]
        notes.append("lines 244-245: first class only by upgrading with the traveller's own frequent flyer miles")
    return (Decision.BOOK, chosen, reasons, unused(trip, role), [*clauses, Clause.INTERNATIONAL_TRAVEL], notes)


def combined(trip, offers, role, days):
    """Lines 222-233: business and personal travel combined, with the prior written approval of the Company
    officer responsible for the department; business arrangements are not changed to accommodate personal
    plans if additional expense is incurred."""
    if not signed(trip, SignOffSubject.COMBINED_PERSONAL_TRAVEL, Approver.COMPANY_OFFICER):
        raise ValueError("combined personal travel without the officer's approval is not modelled")
    if scope(trip) != "DOMESTIC" or trip.requested_cabin != Cabin.ECONOMY or days < REASON_DAYS:
        raise ValueError("this combined trip is not modelled")
    if days_between(trip.booking_date, trip.personal_travel_date) < REASON_DAYS:
        raise ValueError("a personal day to leave under fourteen days ahead is not modelled")
    business, reasons, clauses, notes = select(
        trip, [offer for offer in offers if offer.segments[0].depart_local[:10] == trip.travel_date], Cabin.ECONOMY)
    personal, _, _, _ = select(
        trip, [offer for offer in offers if offer.segments[0].depart_local[:10] == trip.personal_travel_date],
        Cabin.ECONOMY)
    if len(reasons) > 1 or len(notes) > 0:
        raise ValueError("a combined trip with another fare rule in play is not modelled")
    approvers = [role, Approver.COMPANY_OFFICER]
    # Lines 225-227: combined trips must also comply with the Saturday Night Stay-Over Option section, which agrees
    # (a Saturday fare only when it costs less, lines 289-291).
    clauses = [*clauses, Clause.SPOUSE_AND_PERSONAL, Clause.TRAVEL_AUTHORIZATION, Clause.SATURDAY_STAY]
    if personal[0].fare_cents == business[0].fare_cents:
        raise ValueError("equal fares on the two days are not modelled")
    if personal[0].fare_cents < business[0].fare_cents:
        return answer(Decision.BOOK, personal,
                      [ReasonCode.COMBINED_TRIP_NO_EXTRA_COST, ReasonCode.LOWEST_FARE, ReasonCode.COST_SAVINGS],
                      approvers, clauses,
                      "Lines 222-225: the officer responsible for the department approved combining the trip with "
                      "personal days in writing; leaving on the personal day costs the company less, so no "
                      "additional expense is incurred and the lowest fare that day is booked.")
    return answer(Decision.BOOK, business,
                  # The personal day is declined on lines 223-225 and 231-232 (no added expense): no LOWEST_FARE.
                  [ReasonCode.COMBINED_TRIP_EXTRA_COST, ReasonCode.PERSONAL_TRAVEL_NOT_COVERED],
                  approvers, clauses,
                  "Lines 223-225: business travel arrangements will not be changed to accommodate personal travel "
                  "plans if additional expense is incurred, and lines 231-232: higher air cost from combining is not "
                  "paid. Leaving on the personal day costs more, so the lowest fare on the business day is booked.")
