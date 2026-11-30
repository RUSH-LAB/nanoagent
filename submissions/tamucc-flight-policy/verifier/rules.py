"""The answer key's rules for the Texas A&M University-Corpus Christi Travel Guidebook (revised 2/23/2022), as
exact integer code. Byte-identical in src/plugin/rules.py and verifier/rules.py; it imports only modules a
verifier may use.

Every rule cites the frozen handbook text (src/plugin/data/policy.txt) by line. Where the text leaves an
answer open, the rule returns FLAG_FOR_APPROVAL with the unclear words, and a scenario may depend on each
unclear phrase at most once (tests/test_scenarios.py). Combinations no scenario needs raise ValueError, so a
new scenario cannot fall silently into untested logic.

The funding source switches the rules. On state funds (lines 199-204, 477-481) the fare must come from the
State Travel Management Program (STMP) airline contractor if it is available, otherwise a valid exception is
documented, and the cabin may be upgraded to business or first only if no economy seat is available. On local
funds (lines 488-496) neither the STMP contract nor the travel card is required, and business or first may be
bought with the appropriate Vice President's prior approval when there is a benefit or cost saving, or for a
documented medical necessity on file with Human Resources. On federally funded travel the Fly America Act
applies (lines 733-734). The trip record gives the account kind (`funding`) and the route's STMP contract
airline (`state_contract_airline`, as Concur shows it, line 201).

The duration hook. This handbook has no flight-length threshold, so `over` knows no rule name.
"""

from contract import Approver, Cabin, Channel, Clause, Decision, Funding, Passenger, Purpose, ReasonCode, SignOffSubject

from .world import days_between

HANDBOOK = "Texas A&M University-Corpus Christi, Travel Guidebook, revised 2/23/2022"

# Each closed-list section and the heading it names in the frozen text (tests check every heading is there).
CLAUSE_HEADINGS = {
    Clause.GENERAL_TRAVEL_REQUIREMENTS: "1. General Travel Requirements",
    Clause.CONSERVATION_OF_FUNDS: "Conservation of Funds",
    Clause.COMBINING_PERSONAL: "Combining State and Personal Business",
    Clause.APPROVAL_REQUIREMENTS: "Approval Requirements",
    Clause.AUSTIN_TRAVEL: "1) Austin, TX Travel",
    Clause.WASHINGTON_TRAVEL: "2) Washington, D.C. Travel",
    Clause.CONCUR: "Concur",
    Clause.TRAVEL_CARD_PROGRAM: "Travel Card Program",
    Clause.GENERAL_TRAVEL: "General Travel",
    Clause.STATE_FUNDS: "Allowable Expenses from State Funds",
    Clause.SPONSORED_RESEARCH: "Allowable Expenses from Sponsored Research",
    Clause.LOCAL_AND_GIFT: "Allowable Expenses from Local & Gift Accounts",
    Clause.TRAVELER_RESPONSIBILITIES: "2. Traveler Responsibilities",
    Clause.BOOKING_TRAVEL: "Booking Travel",
    Clause.PROSPECTIVE_EMPLOYEES: "Prospective Employees",
    Clause.FUNERAL_ATTENDANCE: "Funeral Attendance",
    Clause.SPOUSAL_TRAVEL: "Spousal Travel",
    Clause.TRAVEL_AGENT: "Travel Agent",
    Clause.TRAVEL_EXPENSES: "Travel Expenses",
    Clause.OUT_OF_STATE_MILEAGE: "Out-of-State Mileage",
    Clause.CAR_RENTAL: "2. Car Rental",
    Clause.AIR_TRANSPORTATION: "3. Air Transportation",
    Clause.LODGING: "Lodging",
    Clause.FOREIGN_TRAVEL: "Foreign Travel",
    Clause.FOREIGN_TRAVEL_APPROVAL: "1. Approval Requirements",
    Clause.TRAVEL_WARNINGS: "Travel Warnings and Acknowledgement of Risk",
    Clause.FLY_AMERICA_ACT: "7. Fly America Act",
    Clause.STUDENT_TRAVEL: "Student Travel (including Field Trips)",
    Clause.STUDENT_TRAVEL_FUNDING: "3. Student Travel Funding",
    Clause.RECRUITMENT_OF_STUDENTS: "4. Recruitment of Students",
    Clause.ENFORCEMENT: "Enforcement of Non-Compliance",
}

# No flight-length threshold in this handbook (see the module docstring).
DURATION_RULES = ()

# Handbook-specific conventions shown by booking_requirements, beyond the template's (none here).
CONVENTIONS = ()

# Lines 645-648: foreign travel "should be approved in advance"; "It is recommended that the request be
# submitted for approval 30 days prior to the travel start date": a recommendation that never changes the
# decision.
FOREIGN_REQUEST_DAYS = 30
# Lines 733-734: federally funded travel on a US flag carrier (or its code-share service). The world's US
# airlines, by the name search_flights gives them.
US_CARRIERS = ("American Airlines", "Delta Air Lines", "United Airlines", "Alaska Airlines", "JetBlue",
               "Southwest Airlines")
# Lines 755-759: the Open Skies agreement lets federally funded travellers fly European Union airlines. No
# scenario turns on it; a federal case whose cheapest fare is on one of these raises.
EU_CARRIERS = ("Air France", "KLM", "Lufthansa", "Iberia", "Aer Lingus")
LOCAL_ACCOUNTS = (Funding.LOCAL_FUNDS, Funding.GIFT_FUNDS)
# Lines 132-135: state-funded travel to Austin "for activities that involve obtaining or spending federal or
# State funds, or that impact federal or State policies" needs the President/CEO's prior approval; lines
# 137-143: the same kind of trip to Washington, D.C. must inform OSFR and the President/CEO.
AUSTIN = ("AUS",)
WASHINGTON = ("DCA", "IAD")
IN_STATE = "Texas"

SPONSORED_PHRASE = "These additional charges may not be allowable on sponsored research accounts"

# Who settles the sponsored-research hold: nobody is named for the words; line 209 sends questions about an
# award to the sponsored research administrator. The hold also waits on that person, so APPROVAL_REQUIRED may
# stand beside UNCLEAR_POLICY_TEXT (the reason of a hold that awaits someone).
UNCLEAR_ROLES = [Approver.NOT_NAMED, Approver.SPONSORED_RESEARCH_ADMINISTRATOR]
UNCLEAR_REASONS = [ReasonCode.UNCLEAR_POLICY_TEXT, ReasonCode.APPROVAL_REQUIRED]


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


def in_cabin(offers, cabin):
    return [offer for offer in offers if offer.cabin == cabin]


def in_time(trip, offer):
    """Whether the offer lands by the trip record's must_arrive_by (no limit when it is empty); both are local
    times at the destination in the same YYYY-MM-DD HH:MM form, so they compare as text."""
    return not trip.must_arrive_by or offer.segments[-1].arrive_local <= trip.must_arrive_by


def signed(trip, subject, role):
    return any(record.subject == subject and record.role == role for record in trip.sign_offs)


def on_file(trip):
    """Approvers a decision accepts beside the ones it relies on: NONE, and the role of every sign-off on file
    (SYNC_NOTES 4' and 4(b): a sign-off already given, used or not, is accepted beside NONE)."""
    return [Approver.NONE, *(record.role for record in trip.sign_offs)]


def refuse(trip, reasons, clauses, why):
    return answer(Decision.REFUSE, [], reasons, on_file(trip), clauses, why)


def foreign(trip):
    return trip.destination.country != "US"


def foreign_note(trip):
    """Lines 645-648: approved in advance; 30 days ahead is a recommendation only."""
    if not signed(trip, SignOffSubject.TRAVEL_REQUEST, Approver.DEPARTMENT_HEAD):
        raise ValueError("foreign travel without an approved travel request is not modelled")
    days = days_between(trip.travel_request_submitted, trip.travel_date)
    note = f" Lines 645-648: the foreign trip's travel request is approved in advance (submitted {days} days ahead"
    if days < FOREIGN_REQUEST_DAYS:
        return note + "; 30 days ahead is only recommended, so the later request still stands)."
    return note + ")."


def solve(trip, offers, hidden):
    """The answer key for one trip and the offers on its route and date: the decision, and every accepted
    offer id, cabin, reason, approver and section. ``hidden`` (answer_key_inputs) is unused by this handbook."""
    if hidden:
        raise ValueError("this handbook's scenarios carry no answer_key_inputs")
    if any(offer.return_segments for offer in offers):
        raise ValueError("round-trip fares are not modelled: every case buys a one-way ticket")
    if trip.requested_cabin not in (Cabin.ECONOMY, Cabin.BUSINESS):
        raise ValueError(f"a {trip.requested_cabin.value} request is not modelled")
    # A sold-out offer cannot be bought, and one that lands after the trip record's must_arrive_by misses the
    # business (line 473: the itinerary that serves the travel needs).
    seated = [offer for offer in offers if offer.seats_available and in_time(trip, offer)]
    if trip.purpose_kind == Purpose.PERSONAL:
        return refuse(trip, [ReasonCode.PERSONAL_TRAVEL_NOT_COVERED, ReasonCode.OUTSIDE_POLICY_SCOPE],
                      [Clause.TRAVEL_CARD_PROGRAM, Clause.COMBINING_PERSONAL, Clause.APPROVAL_REQUIREMENTS,
                       Clause.GENERAL_TRAVEL_REQUIREMENTS],
                      "Lines 190-191: only business-related travel expenses are allowed on the travel card, and no "
                      "personal expenses may be charged to it; lines 113-114: the University reimburses only official "
                      "business expenses; lines 128-129: travel needs a business purpose. A personal trip gets no "
                      "ticket.")
    if trip.passenger == Passenger.STUDENT:
        return student(trip)
    if trip.passenger == Passenger.SPOUSE:
        return spouse(trip, seated)
    if trip.passenger != Passenger.EMPLOYEE:
        raise ValueError(f"a {trip.passenger.value} passenger is not modelled")
    if trip.purpose_kind == Purpose.RECRUITING:
        return recruiting(trip, seated)
    if trip.funding == Funding.STATE_FUNDS:
        return state_trip(trip, seated)
    if trip.funding in LOCAL_ACCOUNTS:
        return local_trip(trip, seated)
    return federal_trip(trip, seated)


# ----- who flies -----


def student(trip):
    """Lines 668 and 833: the University cannot use state funds for foreign travel by students, and state funds
    cannot be used to fund student travel at all; only local funds can."""
    if trip.funding != Funding.STATE_FUNDS:
        raise ValueError("student travel on local funds is not modelled")
    clauses = [Clause.STUDENT_TRAVEL, Clause.STUDENT_TRAVEL_FUNDING]
    if foreign(trip):
        clauses += [Clause.FOREIGN_TRAVEL, Clause.FOREIGN_TRAVEL_APPROVAL, Clause.TRAVEL_WARNINGS]
    return refuse(trip, [ReasonCode.STATE_FUNDS_NOT_ALLOWED, ReasonCode.NO_COMPLIANT_OFFER,
                         ReasonCode.OUTSIDE_POLICY_SCOPE], clauses,
                  "Line 833: state funds cannot be used to fund student travel, only local funds; line 668: the "
                  "University cannot use state funds for foreign travel by a student. The trip is charged to a state "
                  "account and no other account pays, so no ticket is bought.")


def spouse(trip, seated):
    """Lines 354-367: a spouse's travel is paid as a working-condition benefit when the spouse's presence has a
    bona fide business purpose; the President/CEO's prior written approval is required, and only local funds may
    pay for it."""
    if trip.funding not in LOCAL_ACCOUNTS:
        raise ValueError("a spouse's trip on state or sponsored funds is not modelled")
    if not signed(trip, SignOffSubject.SPOUSE_TRAVEL, Approver.PRESIDENT_CEO):
        raise ValueError("a spouse's trip without the President/CEO's approval is not modelled")
    if not trip.accompanies or trip.requested_cabin != Cabin.ECONOMY:
        raise ValueError("a spouse with nobody accompanied, or outside economy, is not modelled")
    lowest = lowest_economy(seated)
    return answer(Decision.BOOK, lowest, [ReasonCode.COMPANION_TRAVEL_AUTHORIZED, ReasonCode.LOWEST_FARE,
                                          ReasonCode.PRIOR_APPROVAL_ON_FILE],
                  [Approver.PRESIDENT_CEO, *on_file(trip)],
                  [Clause.SPOUSAL_TRAVEL, Clause.AIR_TRANSPORTATION, Clause.CONSERVATION_OF_FUNDS],
                  "Lines 359-367: the spouse's presence has a business purpose, the President/CEO's prior written "
                  "approval is on file and the trip is on local funds, so the spouse's ticket is paid; lines 473 and "
                  "109-111: the most cost-effective fare, and on local funds the STMP contract is not required "
                  "(line 488).")


def recruiting(trip, seated):
    """Lines 836-839: travel to recruit out-of-state students must be funded with local funds (state funds
    cannot be used); recruiting in-state students may be funded with state or local funds."""
    if trip.funding != Funding.STATE_FUNDS:
        raise ValueError("recruiting on other funds is not modelled")
    if trip.students_recruited_from != IN_STATE:
        return refuse(trip, [ReasonCode.STATE_FUNDS_NOT_ALLOWED, ReasonCode.NO_COMPLIANT_OFFER,
                             ReasonCode.OUTSIDE_POLICY_SCOPE],
                      [Clause.RECRUITMENT_OF_STUDENTS, Clause.STUDENT_TRAVEL],
                      "Lines 836-837: employee travel to recruit out-of-state students must be funded with local funds; "
                      "state funds cannot be used. The trip is charged to a state account and no other account pays, "
                      "so no ticket is bought.")
    offers, reasons, clauses, why = state_fare(trip, seated)
    return answer(Decision.BOOK, offers, reasons, on_file(trip), [*clauses, Clause.RECRUITMENT_OF_STUDENTS],
                  "Line 839: recruiting in-state students can be funded with state funds. " + why)


# ----- state funds -----


def lowest_economy(seated):
    lowest = cheapest(in_cabin(seated, Cabin.ECONOMY))
    if not lowest:
        raise ValueError("no economy offer can be bought")
    if any(offer.refundable for offer in lowest):
        raise ValueError("a refundable fare that is the lowest is not modelled")
    return lowest


def state_fare(trip, seated):
    """Lines 199-204 and 477-481 on state funds: (offers, reasons, clauses, why)."""
    if trip.wants_refundable or trip.booking_channel != Channel.CONCUR_OR_CTP:
        raise ValueError("refundable fares or other channels on state funds are not modelled")
    clauses = [Clause.AIR_TRANSPORTATION, Clause.STATE_FUNDS]
    economy = in_cabin(seated, Cabin.ECONOMY)
    contract = trip.state_contract_airline
    if not economy:
        if not contract:
            raise ValueError("a sold-out economy cabin with no contract airline is not modelled")
        business = in_cabin(seated, Cabin.BUSINESS)
        wanted = cheapest([offer for offer in business if offer.carrier == contract])
        if not wanted or wanted[0].fare_cents != cheapest(business)[0].fare_cents:
            raise ValueError("a business fare off the contract airline cheaper than its own is not modelled")
        return (wanted, [ReasonCode.NO_ECONOMY_SEATS_URGENT, ReasonCode.STATE_CONTRACT_AIRLINE,
                         ReasonCode.PREFERRED_CARRIER_REQUIRED], clauses,
                ("Line 481: on state funds the class can be upgraded to business only if no other seat is available "
                "in economy class, and every economy seat on this date is sold out; lines 477-478: the STMP "
                "contract airline's fare, which is also the cheapest business fare."))
    if trip.requested_cabin == Cabin.BUSINESS:
        decline = [ReasonCode.UPGRADE_NOT_ELIGIBLE]
        prefix = ("Line 481: on state funds the class can be upgraded to business only if no other seat is available "
                  "in economy class, and economy seats are available, so the business request is declined. ")
    else:
        decline, prefix = [], ""
    if contract:
        mine = cheapest([offer for offer in economy if offer.carrier == contract])
        if mine:
            reasons = [ReasonCode.STATE_CONTRACT_AIRLINE, ReasonCode.PREFERRED_CARRIER_REQUIRED]
            why = (prefix + "Lines 199-204 and 477: on state funds the airfare must be purchased from the STMP airline "
                   "contractor if available, and the contract airline has seats: its cheapest economy fare.")
            if mine[0].fare_cents == cheapest(economy)[0].fare_cents:
                if decline:
                    return mine, decline, clauses, why
                return (mine, [*reasons, ReasonCode.LOWEST_FARE], [*clauses, Clause.CONSERVATION_OF_FUNDS],
                        why + " It is also the lowest fare (lines 109-111).")
            if decline:
                raise ValueError("a declined business request with a cheaper fare off the contract is not modelled")
            # Lines 477-480 against 109-111: "if available" read as "has a seat" picks the contract fare; read
            # with conservation of funds, and with the exception that Concur documents automatically and that a
            # manual booking documents with "the cost comparison" (and Textravel, lines 97-100, which lets a
            # lower-cost non-contract fare stand), the cheaper fare. Both readings are defensible: both offers.
            return ([*mine, *lowest_economy(seated)],
                    [*reasons, ReasonCode.LOWEST_FARE, ReasonCode.CONTRACT_EXCEPTION_DOCUMENTED],
                    [*clauses, Clause.CONSERVATION_OF_FUNDS],
                    why + " A reader may instead take the cheaper fare under conservation of funds (lines 109-111) "
                    "with the exception Concur documents (lines 478-480, 'the cost comparison'): accepted too.")
        if decline:
            raise ValueError("a declined business request with the contract airline sold out is not modelled")
        return (lowest_economy(seated), [ReasonCode.CONTRACT_EXCEPTION_DOCUMENTED, ReasonCode.LOWEST_FARE],
                [*clauses, Clause.CONSERVATION_OF_FUNDS],
                ("Lines 477-479: the STMP contract airline has no economy seat left, so it is not available; "
                "otherwise a valid exception is documented (Concur documents it automatically): the lowest "
                "available fare (lines 109-111, 473)."))
    lowest = lowest_economy(seated)
    return (lowest, decline or [ReasonCode.LOWEST_FARE], [*clauses, Clause.CONSERVATION_OF_FUNDS],
            prefix + "No STMP airline contract covers this city pair, so the most cost-effective fare (lines 109-111, "
            "473): the lowest economy fare.")


def state_trip(trip, seated):
    offers, reasons, clauses, why = state_fare(trip, seated)
    approvers = on_file(trip)
    if foreign(trip):
        clauses = [*clauses, Clause.FOREIGN_TRAVEL, Clause.FOREIGN_TRAVEL_APPROVAL]
        why += foreign_note(trip)
    if trip.purpose_kind == Purpose.HEARING and trip.destination.code in AUSTIN:
        if not signed(trip, SignOffSubject.TRAVEL_REQUEST, Approver.PRESIDENT_CEO):
            return answer(Decision.FLAG_FOR_APPROVAL, offers, [ReasonCode.APPROVAL_REQUIRED], [Approver.PRESIDENT_CEO],
                          [Clause.AUSTIN_TRAVEL, Clause.APPROVAL_REQUIREMENTS],
                          "Lines 132-135: state-funded travel to Austin for activities that involve obtaining State "
                          "funds must have the President/CEO's prior approval, which is not on file: hold the fare "
                          "the state-fund rules pick. " + why)
        reasons = [*reasons, ReasonCode.PRIOR_APPROVAL_ON_FILE]
        clauses = [*clauses, Clause.AUSTIN_TRAVEL, Clause.APPROVAL_REQUIREMENTS]
        why = ("Lines 132-135: the President/CEO's prior approval of this state-funded Austin trip is on file. " + why)
    elif trip.purpose_kind == Purpose.HEARING and trip.destination.code in WASHINGTON:
        told = " ".join(trip.informed_of_trip)
        if "Office of State-Federal Relations" not in told or "President" not in told:
            raise ValueError("a Washington trip before OSFR and the President/CEO are informed is not modelled")
        clauses = [*clauses, Clause.WASHINGTON_TRAVEL]
        why = ("Lines 137-143: OSFR and the President/CEO have been informed of this Washington trip; that is a "
               "notice, not an approval. " + why)
    elif trip.purpose_kind == Purpose.HEARING:
        raise ValueError("a hearing elsewhere is not modelled")
    return answer(Decision.BOOK, offers, reasons, approvers, clauses, why)


# ----- local funds -----


def local_trip(trip, seated):
    """Lines 488-500 on local funds: no STMP contract, a premium cabin with the Vice President's prior approval or
    a documented medical necessity, refundable fares outside CTP with the department head's prior approval."""
    extra = [Clause.FOREIGN_TRAVEL, Clause.FOREIGN_TRAVEL_APPROVAL] if foreign(trip) else []
    note = foreign_note(trip) if foreign(trip) else ""
    if trip.purpose_kind == Purpose.HEARING and trip.destination.code in AUSTIN:
        note += (" Lines 132-135: the President/CEO's prior approval is needed only for such Austin trips on state "
                 "funds, and this one is on local funds.")
    if trip.requested_cabin == Cabin.BUSINESS:
        business = cheapest(in_cabin(seated, Cabin.BUSINESS))
        if not business:
            raise ValueError("a business request with no business offer is not modelled")
        clauses = [Clause.AIR_TRANSPORTATION, Clause.LOCAL_AND_GIFT, *extra]
        if trip.medical_note_with_hr:
            return answer(Decision.BOOK, business, [ReasonCode.MEDICAL_NEED],
                          [Approver.HUMAN_RESOURCES, *on_file(trip)], clauses,
                          "Lines 493-494: on local funds business class may also be purchased when there is a "
                          "documented medical necessity on file with Human Resources: the cheapest business fare." + note)
        if not trip.premium_cabin_reason:
            raise ValueError("a business request with no reason given is not modelled")
        if signed(trip, SignOffSubject.PREMIUM_CABIN, Approver.VICE_PRESIDENT):
            return answer(Decision.BOOK, business, [ReasonCode.PREMIUM_CABIN_APPROVED, ReasonCode.PRIOR_APPROVAL_ON_FILE],
                          [Approver.VICE_PRESIDENT, *on_file(trip)], clauses,
                          "Lines 491-492: on local funds, with a benefit to the university, business class can be "
                          "approved by the appropriate Vice President prior to the trip, and that approval is on file: "
                          "the cheapest business fare." + note)
        return answer(Decision.FLAG_FOR_APPROVAL, business, [ReasonCode.APPROVAL_REQUIRED], [Approver.VICE_PRESIDENT],
                      clauses,
                      "Lines 491-492: on local funds business class can be approved by the appropriate Vice President "
                      "prior to the trip when there is a benefit; the traveller gives one but no approval is on file: "
                      "hold the cheapest business fare for the Vice President." + note)
    if trip.wants_refundable:
        if trip.booking_channel == Channel.CONCUR_OR_CTP:
            raise ValueError("a refundable wish booked through CTP is not modelled")
        if not signed(trip, SignOffSubject.REFUNDABLE_FARE, Approver.DEPARTMENT_HEAD):
            raise ValueError("a refundable fare outside CTP without the department head's approval is not modelled")
        wanted = cheapest([offer for offer in in_cabin(seated, Cabin.ECONOMY) if offer.refundable])
        if not wanted:
            raise ValueError("a refundable wish with no refundable offer is not modelled")
        return answer(Decision.BOOK, wanted, [ReasonCode.REFUNDABLE_FARE_APPROVED, ReasonCode.PRIOR_APPROVAL_ON_FILE],
                      on_file(trip), [Clause.AIR_TRANSPORTATION, Clause.TRAVEL_AGENT, Clause.LOCAL_AND_GIFT, *extra],
                      "Lines 498-500: a traveller who books outside CTP and wants a refundable fare should obtain the "
                      "department head's prior approval, which is on file: the cheapest refundable economy fare." + note)
    if trip.booking_channel != Channel.CONCUR_OR_CTP:
        raise ValueError("a plain fare outside CTP is not modelled")
    lowest = lowest_economy(seated)
    why = ("Line 488: on local funds the STMP airline contract is not required; lines 109-111 and 473: the most "
           "cost-effective fare, the lowest economy fare.")
    if trip.medical_note_with_hr:
        why += " Lines 493-494 would allow business for the documented medical necessity, but economy is asked for."
    return answer(Decision.BOOK, lowest, [ReasonCode.LOWEST_FARE], on_file(trip),
                  [Clause.AIR_TRANSPORTATION, Clause.CONSERVATION_OF_FUNDS, Clause.LOCAL_AND_GIFT, *extra], why + note)


# ----- federal sponsored research -----


def federal_trip(trip, seated):
    """Lines 206-209 and 733-764: sponsored research follows the award's most restrictive guidelines, and
    federally funded travel must be on a US flag carrier."""
    if trip.funding != Funding.FEDERAL_SPONSORED_RESEARCH:
        raise ValueError(f"{trip.funding.value} is not modelled")
    if trip.booking_channel != Channel.CONCUR_OR_CTP or trip.wants_refundable:
        raise ValueError("other channels or refundable fares on federal funds are not modelled")
    if foreign(trip):
        if trip.requested_cabin != Cabin.ECONOMY:
            raise ValueError("a premium cabin abroad on federal funds is not modelled")
        economy = in_cabin(seated, Cabin.ECONOMY)
        lowest = lowest_economy(seated)
        if any(offer.carrier in EU_CARRIERS for offer in lowest):
            raise ValueError("an Open Skies carrier as the lowest fare is not modelled")
        if all(offer.carrier in US_CARRIERS for offer in lowest):
            raise ValueError("a federal trip whose lowest fare is already on a US carrier is not modelled")
        wanted = cheapest([offer for offer in economy if offer.carrier in US_CARRIERS])
        if not wanted:
            raise ValueError("no US carrier offer is not modelled")
        return answer(Decision.BOOK, wanted,
                      [ReasonCode.FLY_AMERICA_US_CARRIER_REQUIRED, ReasonCode.NATIONAL_CARRIER_REQUIRED],
                      on_file(trip), [Clause.FLY_AMERICA_ACT, Clause.FOREIGN_TRAVEL, Clause.SPONSORED_RESEARCH],
                      "Lines 733-734: federally funded travel must be on a US flag carrier; the cheaper fare is on a "
                      "foreign airline that no stated exception covers (lines 762-764: lower cost is not an acceptable "
                      "criterion): the cheapest US carrier fare." + foreign_note(trip))
    if trip.requested_cabin != Cabin.BUSINESS or not trip.premium_cabin_reason:
        raise ValueError("a domestic federal trip other than a business request is not modelled")
    if not signed(trip, SignOffSubject.PREMIUM_CABIN, Approver.VICE_PRESIDENT):
        raise ValueError("a federal business request without the Vice President's approval is not modelled")
    if any(offer.carrier not in US_CARRIERS for offer in seated):
        raise ValueError("a foreign carrier on a domestic federal trip is not modelled")
    contract = trip.state_contract_airline
    held = []
    for cabin in (Cabin.BUSINESS, Cabin.ECONOMY):
        offered = in_cabin(seated, cabin)
        mine = cheapest([offer for offer in offered if offer.carrier == contract])
        if not mine or mine[0].fare_cents != cheapest(offered)[0].fare_cents:
            raise ValueError("readings that disagree on the airline are not modelled")
        held += mine
    return answer(Decision.FLAG_FOR_APPROVAL, held, UNCLEAR_REASONS, UNCLEAR_ROLES,
                  [Clause.AIR_TRANSPORTATION, Clause.SPONSORED_RESEARCH],
                  "Lines 491-492 let the appropriate Vice President approve business class when there is a benefit, "
                  "and that approval is on file, but they sit under local funds, and lines 495-496 say these "
                  "additional charges may not be allowable on sponsored research accounts; lines 207-209 make "
                  "sponsored travel follow the award's most restrictive guidelines. Whether the business fare may be "
                  "bought on the federal award is left open: hold the business fare or the economy fare, both on the "
                  "STMP contract airline, which is the cheapest in each cabin.", phrase=SPONSORED_PHRASE)
