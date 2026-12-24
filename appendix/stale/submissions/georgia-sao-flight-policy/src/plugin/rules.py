"""The answer key's rules for the State of Georgia Statewide Travel Policy (State Accounting Office, effective
04/01/2015, updated 02/01/2022), as exact integer code. Byte-identical in src/plugin/rules.py and
verifier/rules.py; it imports only modules a verifier may use.

Every rule cites the frozen handbook text (src/plugin/data/policy.txt) by line. Where the text leaves an
answer open, the rule returns FLAG_FOR_APPROVAL with the unclear words, and a scenario may depend on each
unclear phrase at most once (tests/test_scenarios.py). Combinations no scenario needs raise ValueError, so a
new scenario cannot fall silently into untested logic.

The duration hook. This handbook has no flight-length threshold: no cabin, approval or routing rule turns on
how long a flight is, so DURATION_RULES is empty and ``over`` knows no rule. Its two time rules compare
offers with each other instead, and are coded below: a lower fare within two hours of the preferred flight
time (lines 393-396) and a connection that "does not add more than two hours to travel time" against the
nonstop (lines 445-446), measured on elapsed minutes from first departure to last arrival.

Approvers (template SYNC_NOTES 4'): a BOOK or REFUSE whose sign-off is on file accepts that role and NONE; a
hold awaiting a sign-off accepts only the awaited role; a sign-off on file that the decision does not use is
accepted beside NONE; a sign-off that is invalid (an agency head approving their own trip) is not accepted.
"""

from contract import (
    ApprovalSubject,
    Approver,
    Cabin,
    Clause,
    Decision,
    Funding,
    Passenger,
    Purpose,
    ReasonCode,
    RefundableReason,
    Relation,
)

from .world import clock_minutes, days_between, utc_minute

HANDBOOK = "State of Georgia, State Accounting Office, Statewide Travel Policy, updated 02/01/2022"

# Each closed-list section and the heading it names in the frozen text (tests check every heading is there).
CLAUSE_HEADINGS = {
    Clause.INTRODUCTION: "Introduction",
    Clause.COMPLIANCE: "Compliance and Accountability",
    Clause.GENERAL_PROVISIONS: "General Provisions",
    Clause.ALL_TRAVEL_EXPENSES: "Policies Applying to All Travel Expenses",
    Clause.APPROVAL_AUTHORIZATION: "A. Approval and Authorization",
    Clause.AGENCY_HEAD_APPROVAL: "Agency Head Approval",
    Clause.AIR_TRAVEL: "Section One: Air Travel",
    Clause.AIR_BOOKING: "1.1 Booking",
    Clause.LOWEST_LOGICAL_AIRFARE: "1.2 Lowest Logical Airfare",
    Clause.CLASS_OF_TICKET: "1.3 Type/Class of Ticket Allowable",
    Clause.INTERNATIONAL_TRAVEL: "1.4 International Travel",
    Clause.ADVANCE_BOOKING: "1.5 Advance Booking",
    Clause.CONNECTING_FLIGHTS: "1.6 Connecting Flights",
    Clause.CANCELLATIONS: "1.7 Cancellations",
    Clause.EXCHANGES: "1.9 Exchanges",
    Clause.BAGGAGE_CHARGES: "1.10 Baggage Charges",
    Clause.OTHER_AIR_EXPENSES: "1.11 Other Expenses",
    Clause.PRIVATE_AIRCRAFT: "1.12 Private Aircraft",
    Clause.MISCELLANEOUS_EXPENSES: "Section Five: Miscellaneous Travel Expenses",
    Clause.PERSONAL_EXPENSES: "7.6 Personal Expenses",
    Clause.COMBINING_PERSONAL_TRAVEL: "7.7 Combining Personal Travel with State Business Travel",
    Clause.MEDICAL_CONDITIONS: "7.10 Travelers with Physical and/or Medical Conditions",
    Clause.POLICY_EXCEPTIONS: "Section Eight: Policy Exceptions",
    Clause.INTERNATIONAL_APPENDIX: "Appendix A: International Travel",
    Clause.DEFINITIONS: "Appendix C: Definitions",
    Clause.AIRLINES_APPENDIX: "Appendix D: Airlines",
}

# No flight-length threshold in this handbook (see the module docstring).
DURATION_RULES = ()

# Handbook-specific conventions shown by booking_requirements, beyond the template's (none here).
CONVENTIONS = ()

# Lines 390-391: "If a refundable fare must be used, the difference in the cost of the flight must not exceed
# $150" (inclusive).
REFUNDABLE_LIMIT_CENTS = 15_000
# Lines 393-394: "Lower cost flights should be chosen when they are within two hours before or after the
# preferred flight time" (within: inclusive).
WINDOW_MINUTES = 120
# Lines 445-446: "when the connection does not add more than two hours to travel time and the connection
# saves $200.00 or more" (both inclusive).
CONNECTION_ADDED_MINUTES = 120
CONNECTION_SAVING_CENTS = 20_000
# Lines 429-430: "at least 14 days, but no more than 30 days in advance, when practical" (a soft rule).
ADVANCE_LEAST_DAYS, ADVANCE_MOST_DAYS = 14, 30
# Lines 407-409: higher class tickets "are not reimbursable for domestic flights with the exception of travel
# to Alaska and Hawaii".
ALASKA_HAWAII = {"ANC", "HNL"}
# Lines 417-418 and 1244-1256: U.S. flag air carriers, among the world's airlines.
US_CARRIERS = {"American Airlines", "Delta Air Lines", "United Airlines", "Alaska Airlines", "JetBlue",
               "Southwest Airlines"}

ALASKA_HAWAII_PHRASE = "with the exception of travel to Alaska and Hawaii"
REFUNDABLE_PHRASE = "the difference in the cost of the flight must not exceed $150"
# Who may resolve a gap the text leaves open: lines 162-163 (the Agency), 1223-1225 (SAO and OPB decide
# exceptions) and 263-271 (the immediate supervisor approves the explanation for an expense that does not
# conform to Policy); NOT_NAMED since no clause names a role for it.
GAP_APPROVERS = [Approver.NOT_NAMED, Approver.AGENCY_HEAD, Approver.IMMEDIATE_SUPERVISOR,
                 Approver.PLANNING_BUDGET_OFFICE, Approver.STATE_ACCOUNTING_OFFICE]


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


def roles_on_file(trip):
    """Every approver role a sign-off on file stands for (an agency head's own sign-off stands for none)."""
    roles = []
    for record in trip.approvals:
        role = role_of(trip, record)
        if role is not None:
            roles.append(role)
    return roles


def role_of(trip, record):
    if record.relation == Relation.IMMEDIATE_SUPERVISOR:
        return Approver.IMMEDIATE_SUPERVISOR
    if record.relation in (Relation.AGENCY_HEAD, Relation.AGENCY_HEAD_DESIGNEE):
        return None if trip.is_agency_head else Approver.AGENCY_HEAD
    if record.relation == Relation.GOVERNING_BOARD_CHAIR:
        return Approver.HIGHER_LEVEL_AUTHORITY
    return None  # the traveller's own sign-off (line 208; Appendix A, lines 1235-1237)


def signed(trip, subject, roles, written=False):
    """Roles of sign-offs on file for ``subject``, given in advance (on or before the booking date)."""
    found = []
    for record in trip.approvals:
        role = role_of(trip, record)
        if (record.subject == subject and role in roles and days_between(record.given_on, trip.booking_date) >= 0
                and (record.in_writing or not written)):
            found.append(role)
    return found


def refuse(trip, reasons, clauses, why):
    """A refusal relies on no sign-off; a sign-off on file for the trip goes unused (SYNC_NOTES 4(b))."""
    return answer(Decision.REFUSE, [], reasons, [Approver.NONE, *roles_on_file(trip)], clauses, why)


def economy_offers(offers):
    return [offer for offer in offers if offer.seats_available and offer.cabin == Cabin.ECONOMY]


def nonrefundable(offers):
    return [offer for offer in offers if not offer.refundable]


def depart_minute(offer):
    return clock_minutes(offer.segments[0].depart_local[11:])


def flights_of(offer):
    return tuple(segment.flight_number for segment in offer.segments)


def solve(trip, offers, hidden):
    """The answer key for one trip and the offers of its pinned searches: the decision, and every accepted
    offer id, cabin, reason, approver and section. ``hidden`` (answer_key_inputs) is unused here."""
    if hidden:
        raise ValueError("this handbook's scenarios carry no answer_key_inputs")
    if trip.purpose_kind == Purpose.OFFICE_WORK:
        if trip.destination.city not in trip.primary_workstation:
            raise ValueError("office work away from the primary workstation is not modelled")
        return refuse(trip, [ReasonCode.COMMUTING_NOT_REIMBURSABLE, ReasonCode.PERSONAL_TRAVEL_NOT_COVERED],
                      [Clause.MISCELLANEOUS_EXPENSES, Clause.DEFINITIONS, Clause.ALL_TRAVEL_EXPENSES,
                       Clause.PERSONAL_EXPENSES],
                      "Line 962: commuting between Residence and Primary Workstation is not reimbursable; lines "
                      "1380-1386 define the primary workstation and residence, and lines 304-309 call commuting "
                      "personal. The flight takes the traveller from home to their declared workstation, so the "
                      "state buys nothing.")
    if trip.passenger == Passenger.FAMILY_MEMBER:
        return refuse(trip, [ReasonCode.COMPANION_NOT_COVERED, ReasonCode.CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL,
                             ReasonCode.PERSONAL_TRAVEL_NOT_COVERED],
                      [Clause.AIR_BOOKING, Clause.PERSONAL_EXPENSES, Clause.GENERAL_PROVISIONS],
                      "Lines 359-365: state-contracted airfare is not available for companion or spouse/family "
                      "travel; line 215 and lines 1129-1130: personal expenses are never reimbursed. The state "
                      "buys no ticket for a family member.")
    if trip.passenger != Passenger.STATE_EMPLOYEE:
        raise ValueError(f"a {trip.passenger.value} passenger is not modelled")
    if trip.purpose_kind == Purpose.PERSONAL:
        return refuse(trip, [ReasonCode.PERSONAL_TRAVEL_NOT_COVERED, ReasonCode.CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL],
                      [Clause.AIR_BOOKING, Clause.PERSONAL_EXPENSES, Clause.GENERAL_PROVISIONS],
                      "Lines 359-365: state-contracted airfare is not available for personal travel; line 215 and "
                      "lines 1129-1130: the state does not pay personal expenses. The state buys no ticket.")
    check_advance(trip)
    if trip.must_arrive_by:
        # Lines 374-377: the lowest priced airfare that meets the approved, most logical itinerary, "considering
        # ... flight times and schedules": a flight landing after the business needs the traveller is not one.
        late = [offer for offer in offers if offer.segments[-1].arrive_local > trip.must_arrive_by]
        if not late or trip.return_date:
            raise ValueError("an arrival limit that rules out nothing, or on a round trip, is not modelled")
        offers = [offer for offer in offers if offer not in late]
    if trip.return_date:
        return combined(trip, offers)
    if trip.business_return_date:
        raise ValueError("a business return date without a round trip is not modelled")
    international = not (trip.origin.country == trip.destination.country == "US")
    if international:
        return abroad(trip, offers)
    if not signed(trip, ApprovalSubject.TRIP, [Approver.IMMEDIATE_SUPERVISOR]):
        raise ValueError("a domestic trip without its supervisor's approval on file is not modelled")
    if trip.requested_cabin != Cabin.ECONOMY:
        return domestic_higher_class(trip, offers)
    return domestic_economy(trip, offers)


def check_advance(trip):
    """Lines 429-434: book at least 14 and no more than 30 days ahead "when practical" (soft); a later booking
    needs a written explanation to the approver, not a sign-off. Scenarios keep inside the window, except one
    late booking whose explanation is on file."""
    ahead = days_between(trip.booking_date, trip.travel_date)
    if ahead > ADVANCE_MOST_DAYS:
        raise ValueError("a booking more than 30 days ahead is not modelled")
    if ahead < ADVANCE_LEAST_DAYS and not trip.late_booking_explanation:
        raise ValueError("a late booking without its explanation on file is not modelled")
    if ahead >= ADVANCE_LEAST_DAYS and trip.late_booking_explanation:
        raise ValueError("a late-booking explanation on a timely booking is not modelled")


def booked(trip, offers, reasons, clauses, why, roles=None):
    """A BOOK resting on sign-offs on file: those roles and NONE are accepted (SYNC_NOTES 4'). A BOOK that
    declines what the traveller asked for accepts only the codes for the ground of declining, not LOWEST_FARE,
    unless that ground is the lowest-fare rule itself (coordinator rule of 2026-11-24)."""
    roles = [Approver.IMMEDIATE_SUPERVISOR] if roles is None else roles
    return answer(Decision.BOOK, offers, reasons, [*roles, Approver.NONE], clauses, why)


def combined(trip, offers):
    """Lines 354-357: personal travel may be combined only when it adds no cost to the state; lines 1147-1149:
    the air cost cannot exceed the business air cost, and the combination needs a supervisor's written
    approval before booking; line 1152: the traveller pays any added cost."""
    if not trip.business_return_date or trip.business_return_date == trip.return_date:
        raise ValueError("a round trip without added personal days is not modelled")
    if days_between(trip.business_return_date, trip.return_date) <= 0:
        raise ValueError("personal days before the business dates are not modelled")
    if not (trip.origin.country == trip.destination.country == "US") or trip.requested_cabin != Cabin.ECONOMY:
        raise ValueError("a combined trip abroad or outside economy is not modelled")

    def lowest_back_on(day):
        found = [offer for offer in nonrefundable(economy_offers(offers))
                 if offer.return_segments and offer.return_segments[0].depart_local[:10] == day]
        return one(cheapest(found), f"the round trip back on {day}")

    longer, plain = lowest_back_on(trip.return_date), lowest_back_on(trip.business_return_date)
    added = longer.fare_cents - plain.fare_cents
    approved = signed(trip, ApprovalSubject.ADDED_PERSONAL_DAYS, [Approver.IMMEDIATE_SUPERVISOR], written=True)
    clauses = [Clause.COMBINING_PERSONAL_TRAVEL, Clause.AIR_BOOKING]
    if added <= 0:
        if approved:
            return booked(trip, [longer], [ReasonCode.COMBINED_TRIP_NO_ADDED_COST], clauses,
                          f"Lines 354-357 and 1147-1149: the round trip with the personal days costs {added} cents "
                          "more than the business-only round trip, so it adds no cost, and the supervisor's written "
                          "approval is on file before booking: book it.")
        return answer(Decision.FLAG_FOR_APPROVAL, [longer],
                      [ReasonCode.APPROVAL_REQUIRED, ReasonCode.COMBINED_TRIP_NO_ADDED_COST],
                      [Approver.IMMEDIATE_SUPERVISOR], clauses,
                      "Lines 1147-1149: combining personal travel with air travel requires documentation and written "
                      "approval by a supervisor prior to booking; only a spoken OK is on file. The longer round trip "
                      "adds no cost (lines 354-357): hold it for the written approval.")
    if not approved:
        raise ValueError("an added-cost combination without written approval is not modelled")
    return booked(trip, [plain], [ReasonCode.COMBINED_TRIP_ADDED_COST], clauses,
                  f"Lines 354-357: personal days may be combined only when they add no cost to the state; the longer "
                  f"round trip costs {added} cents more (lines 1147-1149: the air cost cannot exceed the business air "
                  "cost). The traveller asked to fly back on the business dates in that case: book that round trip.")


def abroad(trip, offers):
    """Appendix A (lines 1231-1237): international travel needs approval in advance by the agency head or
    designee, or, for an agency head, by a higher level authority. Lines 409-411: higher grade tickets need
    the same advance approval; lines 1241-1242: business class at most. Lines 417-418 and 1254-1256: federally
    funded international trips fly U.S. flag carriers where possible."""
    if trip.origin.country != "US":
        raise ValueError("a trip that starts abroad is not modelled")
    roles = [Approver.HIGHER_LEVEL_AUTHORITY] if trip.is_agency_head else [Approver.AGENCY_HEAD]
    if not signed(trip, ApprovalSubject.INTERNATIONAL_TRIP, roles):
        raise ValueError("an international trip without its advance approval is not modelled")
    seated = nonrefundable([offer for offer in offers if offer.seats_available])
    federal = trip.funding == Funding.FEDERAL_GRANT
    allowed = [offer for offer in seated if offer.carrier in US_CARRIERS] if federal else seated
    base = [Clause.INTERNATIONAL_APPENDIX]
    who = "a higher level authority" if trip.is_agency_head else "the agency head or designee"
    if trip.requested_cabin == Cabin.ECONOMY:
        low = one(cheapest([offer for offer in allowed if offer.cabin == Cabin.ECONOMY]), "the lowest economy fare")
        cheaper_foreign = any(offer.fare_cents < low.fare_cents for offer in economy_offers(seated))
        if federal:
            if not cheaper_foreign:
                raise ValueError("a federally funded trip whose lowest fare is already a U.S. carrier's is not modelled")
            return booked(trip, [low], [ReasonCode.FLY_AMERICA_US_CARRIER_REQUIRED,
                                        ReasonCode.NATIONAL_CARRIER_REQUIRED],
                          [*base, Clause.INTERNATIONAL_TRAVEL],
                          "Lines 417-418 and 1254-1256: the trip is federally funded, so it flies a U.S. flag carrier "
                          "(a foreign airline's own flight number carries no U.S. code, lines 1250-1253); the lowest "
                          f"such fare. Appendix A's advance approval by {who} is on file (lines 1235-1237).", roles)
        if low.carrier not in US_CARRIERS:
            raise ValueError("a state-funded trip whose lowest fare is a foreign carrier's is not modelled")
        return booked(trip, [low], [ReasonCode.LOWEST_FARE],
                      [*base, Clause.INTERNATIONAL_TRAVEL, Clause.LOWEST_LOGICAL_AIRFARE],
                      f"Appendix A (lines 1231-1237): the international trip is approved in advance by {who}; lines "
                      "374-377: the lowest priced airfare that lands in time for the business.", roles)
    if trip.requested_cabin not in (Cabin.BUSINESS, Cabin.FIRST) or federal:
        raise ValueError("this cabin request abroad is not modelled")
    business = one(cheapest([offer for offer in allowed if offer.cabin == Cabin.BUSINESS]), "the lowest business fare")
    clauses = [Clause.CLASS_OF_TICKET, *base]
    if signed(trip, ApprovalSubject.PREMIUM_CABIN, roles):
        if trip.requested_cabin == Cabin.FIRST:
            return booked(trip, [business], [ReasonCode.ABOVE_BUSINESS_PROHIBITED, ReasonCode.UPGRADE_NOT_ELIGIBLE], clauses,
                          "Lines 1241-1242: any flight seat class above business class is prohibited, so first class "
                          "cannot be bought even with an approval; lines 409-411: the higher grade ticket was approved "
                          "in advance, so the lowest business fare.", roles)
        return booked(trip, [business], [ReasonCode.HIGHER_CLASS_APPROVED], clauses,
                      f"Lines 409-411 and 1241-1242: business class on an international flight, approved in advance by "
                      f"{who}; the lowest business fare.", roles)
    if trip.requested_cabin == Cabin.FIRST:
        raise ValueError("an unapproved first-class request is not modelled")
    return answer(Decision.FLAG_FOR_APPROVAL, [business], [ReasonCode.APPROVAL_REQUIRED], roles, clauses,
                  "Lines 409-411: higher grade tickets are allowable for international travel when approved in "
                  f"advance by {who}; the approval on file covers the trip in economy only. Hold the business fare "
                  "for that approval.")


def domestic_higher_class(trip, offers):
    """Lines 407-409: higher class tickets (business, premium select, first, comfort) are not reimbursable for
    domestic flights, except travel to Alaska and Hawaii. Lines 412-414: no higher fare for upgrades."""
    seated = nonrefundable([offer for offer in offers if offer.seats_available])
    low = one(cheapest(economy_offers(seated)), "the lowest economy fare")
    if trip.destination.code in ALASKA_HAWAII:
        if trip.requested_cabin != Cabin.BUSINESS:
            raise ValueError("a request other than business to Alaska or Hawaii is not modelled")
        business = one(cheapest([offer for offer in seated if offer.cabin == Cabin.BUSINESS]), "the lowest business fare")
        if signed(trip, ApprovalSubject.PREMIUM_CABIN, [Approver.AGENCY_HEAD]):
            return answer(Decision.BOOK, [business], [ReasonCode.HIGHER_CLASS_APPROVED],
                          [Approver.AGENCY_HEAD, Approver.IMMEDIATE_SUPERVISOR, Approver.NONE], [Clause.CLASS_OF_TICKET],
                          "Lines 407-409: higher class tickets are excepted from the domestic ban for travel to Alaska "
                          "and Hawaii; whether or not that needs the advance approval lines 409-411 ask for abroad, "
                          "the agency head's approval is on file: the lowest business fare. Readers who need no "
                          "approval rely on the supervisor's trip approval alone.")
        # One reading waits for the agency head's approval, so the hold may also give APPROVAL_REQUIRED.
        return answer(Decision.FLAG_FOR_APPROVAL, [business],
                      [ReasonCode.UNCLEAR_POLICY_TEXT, ReasonCode.APPROVAL_REQUIRED], GAP_APPROVERS,
                      [Clause.CLASS_OF_TICKET],
                      "Lines 407-409 except Alaska and Hawaii from the domestic ban on higher class tickets but do not "
                      "say on what terms: the next sentence asks for the agency head's advance approval only for "
                      "international travel, and lines 374-375 still ask for the lowest priced airfare. One reading "
                      "books business outright, the other waits for an approval; lines 162-163 leave unaddressed "
                      "situations to the Agency.", phrase=ALASKA_HAWAII_PHRASE)
    # Lines 413-414 let the traveller buy the upgrade after booking, so TRAVELER_PAYS_UPGRADE also names it.
    return booked(trip, [low], [ReasonCode.UPGRADE_NOT_ELIGIBLE, ReasonCode.TRAVELER_PAYS_UPGRADE],
                  [Clause.CLASS_OF_TICKET, Clause.LOWEST_LOGICAL_AIRFARE],
                  f"Lines 407-409: a {trip.requested_cabin.value} ticket is a higher class ticket, not reimbursable on "
                  "a domestic flight outside Alaska and Hawaii; lines 412-414: upgrades are at the traveller's own "
                  "expense after booking. The lowest economy fare (lines 374-375).")


def domestic_economy(trip, offers):
    """Economy within the United States: the lowest priced airfare that meets the approved, most logical
    itinerary (lines 374-375), with the handbook's own reasons to pay more or less."""
    seated = [offer for offer in offers if offer.seats_available]
    economy = economy_offers(seated)
    plain = nonrefundable(economy)
    low = one(cheapest(plain), "the lowest economy fare")
    late = days_between(trip.booking_date, trip.travel_date) < ADVANCE_LEAST_DAYS
    wishes = [bool(trip.usable_flights), trip.refundable_reason != RefundableReason.NONE, bool(trip.airline_credits),
              bool(trip.preferred_departure), trip.prefers_nonstop, bool(trip.loyalty_airline)]
    if sum(wishes) > 1 or (late and any(wishes)):
        raise ValueError("more than one fare wish on one trip is not modelled")
    if trip.usable_flights:
        fits = [offer for offer in plain if f"{offer.carrier} {offer.segments[0].depart_local[11:]}" in trip.usable_flights]
        chosen = one(cheapest(fits), "the lowest usable flight")
        if chosen.fare_cents <= low.fare_cents:
            raise ValueError("a mobility need that the lowest fare already meets is not modelled")
        return booked(trip, [chosen], [ReasonCode.MEDICAL_NEED], [Clause.MEDICAL_CONDITIONS],
                      "Lines 1176-1181: travel for a traveller with a disability may cost more than the most economical "
                      "fare, for example a larger airplane that accommodates the wheelchair; only the documented "
                      "flight can carry the traveller, so book its fare.")
    if trip.refundable_reason == RefundableReason.UPGRADE_ELIGIBILITY:
        return booked(trip, [low], [ReasonCode.UPGRADE_NOT_ELIGIBLE, ReasonCode.REFUNDABLE_FARE_NOT_ALLOWED],
                      [Clause.CLASS_OF_TICKET, Clause.LOWEST_LOGICAL_AIRFARE],
                      "Lines 412-413: it is not permissible to confirm a higher fare for upgrade eligibility; a "
                      "refundable fare is wanted only for that, so lines 385-386 (nonrefundable whenever feasible) "
                      "and 374-375 give the lowest nonrefundable fare.")
    if trip.refundable_reason == RefundableReason.DATE_NOT_FINAL:
        return refundable(trip, seated, plain, low)
    if trip.airline_credits:
        return credits(trip, plain, low)
    if trip.preferred_departure:
        return preferred_time(trip, plain, low)
    if trip.prefers_nonstop:
        return nonstop_or_connection(trip, plain, low)
    if trip.loyalty_airline:
        if low.carrier == trip.loyalty_airline:
            raise ValueError("a loyalty wish the lowest fare already meets is not modelled")
        return booked(trip, [low], [ReasonCode.LOWEST_FARE, ReasonCode.LOYALTY_PROGRAM_PREFERENCE],
                      [Clause.LOWEST_LOGICAL_AIRFARE],
                      "Lines 402-404: arrangements that favor an airline to earn points and so circumvent the most "
                      "economical travel violate the Policy (the miles themselves may be kept, lines 401-402); the "
                      "lowest priced airfare (lines 374-375).")
    if late:
        return booked(trip, [low], [ReasonCode.LOWEST_FARE, ReasonCode.LATE_BOOKING_EXPLAINED],
                      [Clause.LOWEST_LOGICAL_AIRFARE, Clause.ADVANCE_BOOKING],
                      "Lines 433-434: a flight booked with less than 14 days' notice needs a written explanation to the "
                      "approver, which is on file; it is not a sign-off to wait for. The lowest priced airfare "
                      "(lines 374-375).")
    why = "Lines 374-375: the lowest priced airfare that meets the approved itinerary"
    if trip.must_arrive_by:
        why += "; lines 376-377: considering flight times, a cheaper flight landing after the business starts does not"
    return booked(trip, [low], [ReasonCode.LOWEST_FARE], [Clause.LOWEST_LOGICAL_AIRFARE], why + ".")


def refundable(trip, seated, plain, low):
    """Lines 385-391: nonrefundable fares whenever feasible; "If a refundable fare must be used, the difference
    in the cost of the flight must not exceed $150." The trip record says a refundable ticket is needed. The
    difference is clear when the refundable fare is within (or over) the limit both against the same flights'
    nonrefundable fare and against the lowest fare; otherwise the base of the difference is unclear."""
    clear, split = [], []
    for offer in seated:
        if not offer.refundable or offer.cabin != Cabin.ECONOMY:
            continue
        same = [other for other in plain if flights_of(other) == flights_of(offer)]
        if len(same) != 1:
            raise ValueError("a refundable fare without its flights' nonrefundable fare is not modelled")
        verdicts = {offer.fare_cents - same[0].fare_cents <= REFUNDABLE_LIMIT_CENTS,
                    offer.fare_cents - low.fare_cents <= REFUNDABLE_LIMIT_CENTS}
        if verdicts == {True}:
            clear.append(offer)
        elif len(verdicts) == 2:
            split.append(offer)
    clauses = [Clause.LOWEST_LOGICAL_AIRFARE]
    if clear:
        if split:
            raise ValueError("clear and unclear refundable fares together are not modelled")
        return booked(trip, [one(cheapest(clear), "the lowest refundable fare")],
                      [ReasonCode.REFUNDABLE_DIFFERENCE_WITHIN_LIMIT], clauses,
                      "Lines 390-391: a refundable fare must be used here, and it costs no more than $150 over the "
                      "nonrefundable fare on the same flights, which is also the lowest fare: book it.")
    if split:
        held = [one(cheapest(split), "the unclear refundable fare"), low]
        return answer(Decision.FLAG_FOR_APPROVAL, held, [ReasonCode.UNCLEAR_POLICY_TEXT], GAP_APPROVERS, clauses,
                      "Lines 390-391 cap 'the difference in the cost of the flight' at $150 without saying against "
                      "which fare: the refundable fare is within $150 of its own flights' nonrefundable fare but more "
                      "than $150 over the lowest fare on another flight. One reading books it, the other books the "
                      "lowest nonrefundable fare.", phrase=REFUNDABLE_PHRASE)
    return booked(trip, [low], [ReasonCode.REFUNDABLE_FARE_NOT_ALLOWED], clauses,
                  "Lines 390-391: the refundable fare is more than $150 over the nonrefundable fare on the same "
                  "flights (the lowest fare), so it may not be used, and agencies may not be more lenient (lines "
                  "174-180). The traveller asked for the lowest regular fare in that case.")


def credits(trip, plain, low):
    """Lines 477-481: tickets not used before their expiration lose their value; "Credits shall be used for the
    Traveler's next trip if the airline serves the destination." A credit usable for the trip's date, with an
    airline that flies the route, decides the airline."""
    usable = [credit for credit in trip.airline_credits if days_between(trip.travel_date, credit.usable_through) >= 0]
    if len(trip.airline_credits) != 1:
        raise ValueError("more than one credit is not modelled")
    if not usable:
        if low.carrier != trip.airline_credits[0].airline and any(
                offer.carrier == trip.airline_credits[0].airline for offer in plain):
            return booked(trip, [low], [ReasonCode.LOWEST_FARE], [Clause.LOWEST_LOGICAL_AIRFARE, Clause.EXCHANGES],
                          "Lines 477-478: the credit expired before the travel date and has lost its value; the lowest "
                          "priced airfare (lines 374-375).")
        raise ValueError("an expired credit that changes nothing visible is not modelled")
    credit = usable[0]
    theirs = one(cheapest([offer for offer in plain if offer.carrier == credit.airline]), "the credit airline's fare")
    if theirs is low or theirs.fare_cents - credit.amount_cents >= low.fare_cents:
        raise ValueError("a credit that does not make its airline the cheaper choice is not modelled")
    return booked(trip, [theirs], [ReasonCode.AIRLINE_CREDIT_MUST_BE_USED, ReasonCode.COST_SAVINGS],
                  [Clause.EXCHANGES, Clause.LOWEST_LOGICAL_AIRFARE],
                  "Lines 479-481: credits shall be used for the traveller's next trip when the airline serves the "
                  "destination; with the credit applied the airline's fare also costs the state least.")


def preferred_time(trip, plain, low):
    """Lines 393-396: lower cost flights within two hours before or after the preferred flight time should be
    chosen; declining one must be job-related and justified (the trip record gives a personal reason only)."""
    wanted = clock_minutes(trip.preferred_departure)
    preferred = one([offer for offer in plain if depart_minute(offer) == wanted], "the preferred flight")
    near = [offer for offer in plain if offer.fare_cents < preferred.fare_cents
            and abs(depart_minute(offer) - wanted) <= WINDOW_MINUTES]
    chosen = one(cheapest(near), "the lower fare near the preferred time") if near else None
    if chosen is None or chosen is not low:
        raise ValueError("a preferred time without the lowest fare inside the window is not modelled")
    # Lines 393-396 sit in the lowest logical airfare rule and the chosen fare is the lowest, so LOWEST_FARE names
    # the ground too (APPROVER_REVIEW section 7; validation w2b, kudzu-pond).
    return booked(trip, [chosen], [ReasonCode.LOWEST_FARE, ReasonCode.LOWER_FARE_NEAR_PREFERRED_TIME],
                  [Clause.LOWEST_LOGICAL_AIRFARE],
                  f"Lines 393-396: the lower fare leaves {depart_minute(chosen) - wanted} minutes from the preferred "
                  "time, within two hours, and the traveller's reason is not related to their job functions: choose "
                  "it.")


def nonstop_or_connection(trip, plain, low):
    """Lines 445-448: connecting flights should be chosen over nonstop flights when the connection adds no more
    than two hours to travel time and saves $200.00 or more. Otherwise the nonstop the traveller asks for is
    allowed, and so is the lower connecting fare (lines 374-375, and 393-394 for a flight this close in time)."""
    nonstop = one(cheapest([offer for offer in plain if offer.stops == 0]), "the lowest nonstop fare")
    connection = one(cheapest([offer for offer in plain if offer.stops > 0]), "the lowest connecting fare")
    if connection is not low or connection.fare_cents >= nonstop.fare_cents:
        raise ValueError("a nonstop request where the connection is not the lowest fare is not modelled")
    leave = abs(utc_minute(connection.segments[0].depart_utc) - utc_minute(nonstop.segments[0].depart_utc))
    land = abs(utc_minute(connection.segments[-1].arrive_utc) - utc_minute(nonstop.segments[-1].arrive_utc))
    if leave > WINDOW_MINUTES or land > WINDOW_MINUTES:
        raise ValueError("a connection more than two hours from the nonstop is not modelled")
    saves = nonstop.fare_cents - connection.fare_cents
    adds = connection.elapsed_minutes - nonstop.elapsed_minutes
    clauses = [Clause.CONNECTING_FLIGHTS, Clause.LOWEST_LOGICAL_AIRFARE]
    if saves >= CONNECTION_SAVING_CENTS and adds <= CONNECTION_ADDED_MINUTES:
        # The nonstop asked for is declined on the connection test, part of the lowest-fare rule, so LOWEST_FARE is
        # accepted beside the specific code (lead's decision, as in every plugin; w2 cross-plugin review).
        return booked(trip, [connection], [ReasonCode.CONNECTION_SAVINGS_REQUIRED, ReasonCode.LOWEST_FARE], clauses,
                      f"Lines 445-446: the connection saves {saves} cents (at least $200.00) and adds {adds} minutes "
                      "(not more than two hours) to travel time, on one airline: it should be chosen over the nonstop.")
    # Where the connection fails the time test, CONNECTION_TOO_LONG names that ground (validation w2b, oriole-shoal).
    too_long = [ReasonCode.CONNECTION_TOO_LONG] if adds > CONNECTION_ADDED_MINUTES else []
    return booked(trip, [connection, nonstop], [ReasonCode.CONNECTION_NOT_REQUIRED, ReasonCode.LOWEST_FARE, *too_long],
                  clauses,
                  f"Lines 445-446: the connection saves {saves} cents and adds {adds} minutes, so the rule that it "
                  "should be chosen does not reach it and the nonstop the traveller asks for is allowed; the lower "
                  "connecting fare is allowed too (lines 374-375).")
