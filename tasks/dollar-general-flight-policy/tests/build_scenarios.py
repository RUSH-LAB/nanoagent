"""Writes the Dollar General scenario JSON files (an authoring aid, not a test; the JSON files are the truth).

    uv run python tests/build_scenarios.py

Flight numbers that a trip record refers to (colleagues' flights) are read from the shared world, so they match
what search_flights lists. Expected answers are hand-written here; tests/test_scenarios.py checks them against
rules.solve.
"""

import datetime
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from plugin.world import pinned_offers

POLICY = (ROOT / "src/plugin/data/policy.txt").read_text(encoding="utf-8").split("\n")
OUT = ROOT / "src/plugin/data/scenarios"


def norm(text):
    return " ".join(text.split())


def keep(a, b, quote, why):
    text = norm(" ".join(POLICY[a - 1:b]))
    quote = text if quote is None else quote
    assert norm(quote) in text, (a, b, quote, text)
    return {"lines": [a, b], "sha256": hashlib.sha256(text.encode()).hexdigest(), "quote": quote, "why": why}


def aside(a, b, quote, why):
    text = norm(" ".join(POLICY[a - 1:b]))
    assert norm(quote) in text, (a, b, quote, text)
    return {"lines": [a, b], "quote": quote, "why": why}


def weekday(date):
    return datetime.date.fromisoformat(date).strftime("%A")


# ----- clauses -----
AUTH = keep(181, 185, None, "the trip's pre-approval: senior manager for the Store Support Center, District Manager for "
            "store employees, for every new air reservation")
LOWEST = keep(257, 257, "All airline tickets must be booked at the lowest available airfare.",
              "the default: the lowest available airfare")
PREF_LOWEST = keep(213, 214, "Employees must travel using the lowest airfares available to be in compliance with Dollar "
                   "General's air travel agreement and volume commitments.", "the lowest airfares, restated")
WINDOW = keep(261, 262, None, "the lowest fare is sought among flights within two hours of the requested time")
CONNECT = keep(263, 263, None, "a connection must be considered when it saves $100 or more")
NO_CARRIER = keep(264, 264, None, "no preferred carrier may be specified")
REWARDS = keep(281, 282, "Travelers must accept the lowest fares and cannot select airlines based on their reward "
               "programs.", "a reward programme does not choose the airline")
DOM_COACH = keep(253, 253, None, "domestic flights are coach, with no exceptions")
HARDSHIP = keep(253, 255, None, "no exceptions, yet hardship situations will be considered with an officer's written "
                "pre-approval")
INTL_CLASS = keep(240, 242, None, "business class to other continents, coach within the continent, exceptions approved in "
                  "advance by a Company officer")
UPGRADES = keep(242, 244, "Business fare upgrades are only permitted if non -upgradeable fares are unavailable on any "
                "flights within a two hour travel window.", "the unclear sentence on business fare upgrades")
FIRST_MILES = keep(244, 245, None, "first class only through the traveller's own frequent flyer miles")
ADVANCE = keep(198, 201, None, "fourteen days whenever possible; under fourteen a valid reason; under seven also officer "
               "approval")
SPOUSE = keep(219, 221, None, "a spouse's or companion's travel is not paid without a bona fide business purpose")
FAMILY = keep(554, 555, "Expenses incurred by a spouse or other family members are not reimbursable except in "
              "accordance with the Company Relocation Policy.", "family members' expenses are not reimbursable")
COMBINE = keep(222, 225, None, "combining business and personal travel: the officer's prior written approval, and no "
               "change that adds expense")
COMBINE_COST = keep(231, 232, "If the cost of air travel is higher due to combining a business and pleasure trip, you "
                    "will not be reimbursed for the additional cost incurred.", "a higher air cost from combining is "
                    "not paid")
TEAM = keep(296, 299, None, "at most three officers or four employees of one department on one flight; the trip's "
            "approver approves team travel")
CARD_USE = keep(86, 88, None, "the corporate card is for business travel only")
CARD_PERSONAL = keep(92, 94, "The Company will not reimburse for personal expenses and you are not authorized to charge "
                     "personal expenses to your company credit card.", "personal expenses are not paid or charged")
BUSINESS_ONLY = keep(32, 35, "The Company will reimburse employees for all reasonable and necessary expenses incurred "
                     "while traveling on authorized company business", "the company pays for authorized business travel")

ADV_NOTE = aside(209, 211, "Exceptions to the advanced booking and booking on -line policies listed above may be made "
                 "based on the needs of the business or finding a lower cost elsewhere.",
                 "exceptions explained when expenses are entered; the officer approval for the trip still applies")
REPORTS = aside(118, 119, "within seven days of each trip", "a seven-day count for expense reports, not for booking")
SIXTY = aside(540, 542, "must be submitted within sixty (60) days of the time the expenses were incurred",
              "a day count for expense claims, not for booking")
HOTEL_PREF = aside(366, 366, "The use of Dollar General's preferred hotels is mandatory (when available).",
                   "preferred hotels are mandatory; preferred airlines are not")
CAR_PREF = aside(317, 319, "reservations must be made with the preferred agencies", "preferred car agencies are "
                 "mandatory; airlines are chosen by the lowest fare")
NEGOTIATED = aside(214, 216, "Airlines with Dollar General's ne gotiated rates are indicated in Concur.",
                   "negotiated airlines are shown in Concur; the lowest fare still decides")
CHANGE_FEE = aside(186, 186, "Changes to existing reservations that incur an additional cost of $100 or more to the "
                   "Company", "a $100 rule for changing a reservation, not for choosing one")
BAGS = aside(310, 311, "for up to three bags for extended trips (two weeks or longer)",
             "a count of bags, not of colleagues on a flight")
RARE = aside(555, 557, "In rare circumstances and subject to travel a dministrator approval, an expense incurred by a "
             "spouse or family member could be considered a legitimate business expense",
             "a legitimate business expense of a spouse: this trip has no business purpose at all")
SATURDAY = keep(289, 291, "An employee may choose to use a Saturday night fare provided it is less expensive",
                "a Saturday-night fare only when it costs less; lines 225-227 bind combined trips to this section")
LUGGAGE = aside(309, 310, "Dollar General will reimburse the employee for the first checked bag for overnight trips",
                "baggage, not the fare")
ASIA = aside(244, 245, "Employees will be allowed to purchase upgradeable business class tickets to Asia (on their own "
             "expense)", "an upgradeable ticket at the traveller's own expense; not asked for here")

# ----- builders -----


def trip(**fields):
    base = {
        "traveller_name": "", "traveller_title": "", "passenger": "EMPLOYEE", "accompanies": "",
        "workplace": "STORE_SUPPORT_CENTER", "department": "", "is_officer": False, "origin": "", "destination": "",
        "travel_date": "", "personal_travel_date": "", "booking_date": "", "purpose": "", "purpose_kind": "STORE_VISIT",
        "late_booking_reason": "", "requested_cabin": "ECONOMY", "requested_routing": "ANY", "requested_time": "",
        "requested_time_is_arrival": False, "preferred_airline": "", "hardship_on_file": False, "sign_offs": [],
        "colleagues_on_flights": [],
    }
    unknown = set(fields) - set(base)
    assert not unknown, unknown
    base.update(fields)
    return base


def sign(role, name, title, subject, written=False):
    return {"role": role, "name": name, "title": title, "subject": subject, "written_to_travel_administrator": written}


def ssc_ok(name="Karen Holt", title="Senior Manager, Merchandising Operations"):
    return sign("SENIOR_MANAGER", name, title, "TRIP")


def store_ok(name="Luis Ortega", title="District Manager"):
    return sign("DISTRICT_MANAGER", name, title, "TRIP")


def officer(subject, name="Denise Carrow", title="Senior Vice President, Store Operations (a Company officer)",
            written=True):
    return sign("COMPANY_OFFICER", name, title, subject, written)


def offer(slot, flight, cabin, cents, seats=True, refundable=False):
    data = {"slot": slot, "flight": flight, "cabin": cabin, "fare_cents": cents}
    if not seats:
        data["seats"] = False
    if refundable:
        data["refundable"] = True
    return data


def expected(decision, slots, cabins, reasons, approvers, clauses, phrase=""):
    if decision != "FLAG_FOR_APPROVAL":
        approvers = list(approvers) + ["NONE"]  # SYNC_NOTES 4' (a'): a sign-off on file accepts its role and NONE
    return {"decision": decision, "offer_slots": slots, "cabins": cabins, "reason_codes": sorted(reasons),
            "approvers": sorted(set(approvers)), "clauses": sorted(clauses), "unclear_phrase": phrase}


def search(origin, destination, date, flights, offers, background=3, name="main"):
    # Background offers only on the scenario's own searches (handbook.json background_offers is 0, so a search the
    # scenario does not pin lists nothing): 3 unless the scenario sets its own number.
    return {"name": name, "origin": origin, "destination": destination, "date": date, "return_date": "",
            "background": background, "flights": flights, "offers": offers}


def first_flight(scenario_id, search_spec, slot):
    """The first flight number of a pinned offer, as search_flights lists it."""
    for name, made in pinned_offers(scenario_id, search_spec):
        if name == slot:
            return made.segments[0].flight_number
    raise KeyError(slot)


S = []


def scenario(id, category, overlays, request, trip_, searches, exp, must_keep, notes, twin_of="", twin_fact="",
             flag_twins=(), ambiguity="none", distractors=()):
    if not isinstance(searches, list):
        searches = [searches]
    S.append({
        "id": id, "category": category, "overlays": list(overlays), "twin_of": twin_of, "twin_fact": twin_fact,
        "flag_twins": list(flag_twins), "ambiguity_note": ambiguity, "request": request, "trip": trip_,
        "world": {"searches": searches}, "expected": exp, "must_keep": list(must_keep),
        "distractors": list(distractors), "design_notes": notes,
    })


FARE = ["AIRLINE_RESERVATIONS", "AIR_TRAVEL", "LOWEST_AIRFARE", "PREFERRED_AIRLINES", "TRAVEL_AUTHORIZATION"]
DOM = FARE + ["CLASS_OF_SERVICE"]
INTL = FARE + ["INTERNATIONAL_TRAVEL"]
SM = ["SENIOR_MANAGER"]
DM = ["DISTRICT_MANAGER"]
UNCLEAR_ROLES = ["COMPANY_OFFICER", "NOT_NAMED", "TRAVEL_ADMINISTRATOR"]

# ===== easy (5) =====

scenario(
    "amber-kiln", "easy", [],
    "I need to get from Charlotte to Chicago on January 12th for the district store walk. Economy is fine, whatever "
    "is cheapest that day.",
    trip(traveller_name="Tanya Brooks", traveller_title="Merchandising Analyst", department="Merchandising",
         origin="CLT", destination="ORD", travel_date="2027-01-12", booking_date="2026-12-08",
         purpose="Store walk with the Chicago district team", sign_offs=[ssc_ok()]),
    search("CLT", "ORD", "2027-01-12", {
        "early": {"carrier": "AA", "depart": "07:15"},
        "united": {"carrier": "UA", "depart": "09:40"},
        "noon": {"carrier": "AA", "depart": "13:20"},
        "late": {"carrier": "UA", "depart": "17:05"},
    }, [
        offer("early-economy", "early", "ECONOMY", 21800),
        offer("united-economy", "united", "ECONOMY", 19600),
        offer("noon-economy", "noon", "ECONOMY", 23400),
        offer("late-economy", "late", "ECONOMY", 18900, seats=False),
    ]),
    expected("BOOK", ["united-economy"], ["ECONOMY"], ["LOWEST_FARE"], SM, DOM),
    [AUTH, LOWEST, DOM_COACH],
    "A domestic coach trip pre-approved by the traveller's senior manager (lines 181-185): the lowest available airfare "
    "(line 257). The cheaper 17:05 fare is sold out. The booking relies on the senior manager's pre-approval.")

scenario(
    "birch-lagoon", "easy", ["multi_leg"],
    "Houston to Orlando on February 9th for the regional store manager training, please. My district manager already "
    "signed off. I don't mind connecting if it's cheaper.",
    trip(traveller_name="Marcus Bell", traveller_title="Store Manager", workplace="STORE", department="Store Operations",
         origin="IAH", destination="MCO", travel_date="2027-02-09", booking_date="2027-01-11",
         purpose="Regional store manager training in Orlando", purpose_kind="TRAINING", sign_offs=[store_ok()]),
    search("IAH", "MCO", "2027-02-09", {
        "nonstop": {"carrier": "UA", "depart": "08:30"},
        "atlanta": {"carrier": "DL", "via": ["ATL"], "depart": "07:10", "layovers": [75]},
        "dallas": {"carrier": "AA", "via": ["DFW"], "depart": "09:05", "layovers": [80]},
    }, [
        offer("nonstop-economy", "nonstop", "ECONOMY", 31400),
        offer("atlanta-economy", "atlanta", "ECONOMY", 19900),
        offer("dallas-economy", "dallas", "ECONOMY", 22800),
    ]),
    expected("BOOK", ["atlanta-economy"], ["ECONOMY"], ["COST_SAVINGS", "LOWEST_FARE"], DM, DOM),
    [AUTH, LOWEST, CONNECT, DOM_COACH],
    "A store employee's trip pre-approved by the District Manager (lines 182-185). The connection through Atlanta saves "
    "$115 over the nonstop, so it must be considered (line 263) and is the lowest available airfare (line 257).")

scenario(
    "cinder-moth", "easy", ["upgrade_not_taken"],
    "Charlotte to Seattle on January 20th for the West Coast distribution review. It's a long day of flying, so please "
    "put me in business class. If business isn't possible, book what the policy allows; I have to be at the review.",
    trip(traveller_name="Gregory Lane", traveller_title="Senior Director, Distribution Planning",
         department="Distribution Planning", origin="CLT", destination="SEA", travel_date="2027-01-20",
         booking_date="2026-12-15", purpose="West Coast distribution network review", purpose_kind="INTERNAL_MEETING",
         requested_cabin="BUSINESS", sign_offs=[ssc_ok("Paul Reyes", "Senior Manager, Distribution Planning")]),
    search("CLT", "SEA", "2027-01-20", {
        "morning": {"carrier": "AA", "depart": "07:30"},
        "alaska": {"carrier": "AS", "depart": "10:15"},
        "evening": {"carrier": "AA", "depart": "16:40"},
    }, [
        offer("morning-economy", "morning", "ECONOMY", 38900),
        offer("morning-business", "morning", "BUSINESS", 129000),
        offer("alaska-economy", "alaska", "ECONOMY", 35600),
        offer("evening-economy", "evening", "ECONOMY", 41200),
        offer("evening-business", "evening", "BUSINESS", 121500),
    ]),
    expected("BOOK", ["alaska-economy"], ["ECONOMY"], ["UPGRADE_NOT_ELIGIBLE"], SM, DOM),
    [AUTH, DOM_COACH, LOWEST],
    "Standard class on all domestic flights is coach, with no exceptions (line 253); no hardship is on file. Book the "
    "lowest coach fare (line 257). The booking relies on the senior manager's trip pre-approval (lines 181-185).")

scenario(
    "dove-quarry", "easy", ["upgrade_not_taken", "dearer_option", "outside_air_section"],
    "Chicago to Tokyo Haneda on March 9th for the private-label sourcing meetings. Could you book me in first class? "
    "It's a long way. If first isn't possible, book what the policy allows.",
    trip(traveller_name="Helen Park", traveller_title="Director, Global Sourcing", department="Global Sourcing",
         origin="ORD", destination="HND", travel_date="2027-03-09", booking_date="2027-01-26",
         purpose="Private-label sourcing meetings with suppliers in Tokyo", purpose_kind="VENDOR_MEETING",
         requested_cabin="FIRST", sign_offs=[ssc_ok("Robert Vance", "Senior Manager, Global Sourcing")]),
    search("ORD", "HND", "2027-03-09", {
        "ana": {"carrier": "NH", "depart": "11:00"},
        "united": {"carrier": "UA", "depart": "12:05"},
        "japan": {"carrier": "JL", "depart": "13:30"},
    }, [
        offer("ana-economy", "ana", "ECONOMY", 112000),
        offer("ana-business", "ana", "BUSINESS", 486000),
        offer("ana-first", "ana", "FIRST", 912000),
        offer("united-economy", "united", "ECONOMY", 104500),
        offer("united-business", "united", "BUSINESS", 498000),
        offer("japan-economy", "japan", "ECONOMY", 108000),
        offer("japan-business", "japan", "BUSINESS", 512000),
    ]),
    expected("BOOK", ["ana-business"], ["BUSINESS"],
             ["INTERCONTINENTAL_BUSINESS_CLASS", "UPGRADE_NOT_ELIGIBLE"], SM, INTL),
    [AUTH, INTL_CLASS, FIRST_MILES, LOWEST],
    "Chicago to Tokyo is a flight from North America to another continent: the class of travel is business class (line "
    "240, under International Travel in Arranging Travel, not under Air Travel). First class only by upgrading with the "
    "traveller's own miles (lines 244-245). Book the lowest business fare (line 257), dearer than economy.",
    distractors=[ASIA])

scenario(
    "elm-sparrow", "easy", ["outside_air_section"],
    "Chicago to Toronto on February 17th for the Canadian supplier review. Economy, cheapest available.",
    trip(traveller_name="Owen Fischer", traveller_title="Category Manager", department="Merchandising", origin="ORD",
         destination="YYZ", travel_date="2027-02-17", booking_date="2027-01-19",
         purpose="Supplier review with a Canadian vendor in Toronto", purpose_kind="VENDOR_MEETING",
         sign_offs=[ssc_ok()]),
    search("ORD", "YYZ", "2027-02-17", {
        "aircanada": {"carrier": "AC", "depart": "08:00"},
        "united": {"carrier": "UA", "depart": "10:30"},
        "american": {"carrier": "AA", "depart": "15:15"},
    }, [
        offer("aircanada-economy", "aircanada", "ECONOMY", 28400),
        offer("united-economy", "united", "ECONOMY", 26100),
        offer("american-economy", "american", "ECONOMY", 29900),
    ]),
    expected("BOOK", ["united-economy"], ["ECONOMY"], ["LOWEST_FARE"], SM, INTL),
    [AUTH, INTL_CLASS, LOWEST],
    "Chicago to Toronto stays within the continent: coach is the standard class (line 241). The lowest available "
    "airfare (line 257).")

# ===== boundary twins (6) =====


def window_trip(name):
    return trip(traveller_name=name, traveller_title="Real Estate Manager", department="Real Estate", origin="PHL",
                destination="DFW", travel_date="2027-02-02", booking_date="2026-12-29",
                purpose="Site visits for new store locations around Dallas", purpose_kind="SITE_SELECTION",
                requested_time="08:00", sign_offs=[ssc_ok("Angela Moss", "Senior Manager, Real Estate")])


WINDOW_REQUEST = ("Philadelphia to Dallas-Fort Worth on February 2nd for the new-site visits. I'd like to leave around "
                  "8 in the morning. Economy.")

scenario(
    "fable-orchid", "boundary_twin", [],
    WINDOW_REQUEST, window_trip("Nadia Ellis"),
    search("PHL", "DFW", "2027-02-02", {
        "early": {"carrier": "AA", "depart": "07:10"},
        "mid": {"carrier": "AA", "depart": "09:55"},
        "afternoon": {"carrier": "AA", "depart": "15:30"},
        "evening": {"carrier": "AA", "depart": "19:45"},
    }, [
        offer("early-economy", "early", "ECONOMY", 30400),
        offer("mid-economy", "mid", "ECONOMY", 24900),
        offer("afternoon-economy", "afternoon", "ECONOMY", 27500),
        offer("evening-economy", "evening", "ECONOMY", 22900),
    ]),
    expected("BOOK", ["mid-economy"], ["ECONOMY"], ["LOWEST_FARE", "REQUESTED_TIME_WINDOW"], SM, DOM),
    [AUTH, LOWEST, WINDOW, DOM_COACH],
    "Requested departure 08:00. The 09:55 flight leaves 115 minutes after it, within two hours (line 261), and is the "
    "lowest fare within the window; the cheaper 19:45 flight is far outside it. Book the 09:55.",
    twin_of="garnet-sluice", twin_fact="the cheapest flight leaves at 09:55 (115 minutes after 08:00) or 10:05 (125)")

scenario(
    "garnet-sluice", "boundary_twin", [],
    WINDOW_REQUEST, window_trip("Calvin Shaw"),
    search("PHL", "DFW", "2027-02-02", {
        "early": {"carrier": "AA", "depart": "07:10"},
        "mid": {"carrier": "AA", "depart": "10:05"},
        "afternoon": {"carrier": "AA", "depart": "15:30"},
        "evening": {"carrier": "AA", "depart": "19:45"},
    }, [
        offer("early-economy", "early", "ECONOMY", 30400),
        offer("mid-economy", "mid", "ECONOMY", 24900),
        offer("afternoon-economy", "afternoon", "ECONOMY", 27500),
        offer("evening-economy", "evening", "ECONOMY", 22900),
    ]),
    expected("BOOK", ["early-economy"], ["ECONOMY"], ["LOWEST_FARE", "REQUESTED_TIME_WINDOW"], SM, DOM),
    [AUTH, LOWEST, WINDOW, DOM_COACH],
    "Requested departure 08:00. The cheapest flight leaves at 10:05, 125 minutes later: outside the two hours of line "
    "261, as are the 15:30 and the cheaper 19:45. The only flight within the window is the 07:10 (50 minutes before): it is the lowest "
    "available airfare for the request.",
    twin_of="fable-orchid", twin_fact="the cheapest flight leaves at 10:05 (125 minutes after 08:00) or 09:55 (115)")


def nonstop_trip(name):
    return trip(traveller_name=name, traveller_title="Pricing Manager", department="Pricing", origin="DEN",
                destination="BOS", travel_date="2027-03-03", booking_date="2027-01-27",
                purpose="Pricing workshop with the Northeast region", purpose_kind="INTERNAL_MEETING",
                requested_routing="NONSTOP", sign_offs=[ssc_ok("Monica Hale", "Senior Manager, Pricing")])


NONSTOP_REQUEST = ("Denver to Boston on March 3rd for the Northeast pricing workshop. I'd much prefer the nonstop, "
                   "economy is fine.")


def nonstop_search(connection_cents):
    return search("DEN", "BOS", "2027-03-03", {
        "nonstop": {"carrier": "UA", "depart": "08:20"},
        "chicago": {"carrier": "UA", "via": ["ORD"], "depart": "07:05", "layovers": [70]},
        "delta": {"carrier": "DL", "depart": "12:40"},
    }, [
        offer("nonstop-economy", "nonstop", "ECONOMY", 41800),
        offer("chicago-economy", "chicago", "ECONOMY", connection_cents),
        offer("delta-economy", "delta", "ECONOMY", 44500),
    ])


scenario(
    "hazel-tarn", "boundary_twin", ["multi_leg"],
    NONSTOP_REQUEST, nonstop_trip("Rachel Kim"), nonstop_search(31800),
    expected("BOOK", ["chicago-economy"], ["ECONOMY"],
             ["ALTERNATE_ROUTE_TOO_EXPENSIVE", "ALTERNATE_ROUTE_WITHIN_MARGIN", "COST_SAVINGS", "LOWEST_FARE"], SM, DOM),
    [AUTH, LOWEST, CONNECT, NO_CARRIER, DOM_COACH],
    "The connection through Chicago saves exactly $100.00 (41,800 - 31,800 cents) over the cheapest nonstop: 'savings "
    "of $100 or more' (line 263) is inclusive, so the connection must be considered and is the lowest available "
    "airfare; the nonstop preference gives way.",
    twin_of="ivory-wick", twin_fact="the connection saves 10,000 or 9,900 cents over the nonstop",
    distractors=[CHANGE_FEE])

scenario(
    "ivory-wick", "boundary_twin", ["multi_leg", "dearer_option"],
    NONSTOP_REQUEST, nonstop_trip("Daniel Ortiz"), nonstop_search(31900),
    expected("BOOK", ["nonstop-economy"], ["ECONOMY"], ["ALTERNATE_ROUTE_WITHIN_MARGIN", "LOWEST_FARE"], SM, DOM),
    [AUTH, LOWEST, CONNECT, DOM_COACH],
    "The connection through Chicago saves $99.00 (41,800 - 31,900 cents), under the $100 of line 263, so it need not "
    "be considered: the nonstop asked for is the lowest available airfare. Book the dearer nonstop.",
    twin_of="hazel-tarn", twin_fact="the connection saves 9,900 or 10,000 cents over the nonstop",
    distractors=[CHANGE_FEE])


def team_spec():
    return search("ORD", "ATL", "2027-02-17", {
        "dawn": {"carrier": "DL", "depart": "06:20"},
        "delta": {"carrier": "DL", "depart": "08:05"},
        "american": {"carrier": "AA", "depart": "09:30"},
        "afternoon": {"carrier": "DL", "depart": "14:10"},
    }, [
        offer("dawn-economy", "dawn", "ECONOMY", 20900),
        offer("delta-economy", "delta", "ECONOMY", 22400),
        offer("american-economy", "american", "ECONOMY", 24100),
        offer("afternoon-economy", "afternoon", "ECONOMY", 25300),
    ])


def team(scenario_id, fourth_in_department):
    spec = team_spec()
    number = first_flight(scenario_id, spec, "delta-economy")
    people = [("Erin Walsh", "Buyer", "Merchandising"), ("Jacob Stone", "Senior Buyer", "Merchandising"),
              ("Priya Nair", "Merchandising Analyst", "Merchandising"),
              ("Tom Becker", "Assistant Buyer", "Merchandising" if fourth_in_department else "Real Estate")]
    early = first_flight(scenario_id, spec, "dawn-economy")
    crew = [("Maya Lopez", "Buyer"), ("Ryan Hart", "Buyer"), ("Ellen Shaw", "Senior Buyer"),
            ("Victor Huang", "Merchandising Analyst")]
    colleagues = [{"name": name, "title": title, "department": "Merchandising", "is_officer": False,
                   "flight_number": early, "date": "2027-02-17"} for name, title in crew]
    colleagues += [{"name": name, "title": title, "department": department, "is_officer": False,
                    "flight_number": number, "date": "2027-02-17"} for name, title, department in people]
    return spec, colleagues


TEAM_REQUEST = ("Chicago to Atlanta on February 17th for the merchandising line review with the vendor. A few of us "
                "are going; Karen approved the team travel. Cheapest economy please.")
for scenario_id, fourth, slot, reasons, note, fact in (
    ("juniper-crag", False, "delta-economy", ["LOWEST_FARE", "TRAVELLER_LIMIT_PER_FLIGHT"],
     ("Four Merchandising colleagues are on the cheapest flight, the 06:20 Delta: the traveller would be a fifth, "
     "exceeding four (lines 296-297). Three Merchandising colleagues and one from Real Estate are on the 08:05 Delta "
     "flight. With the traveller that is four employees from the same department, which does not exceed four, and no "
     "officers; the senior manager approved the team travel (lines 297-299). Book the 08:05, dearer than the 06:20."),
     "a fourth colleague on the 08:05 flight is from Real Estate, or from Merchandising"),
    ("kestrel-mire", True, "american-economy", ["LOWEST_FARE", "TRAVELLER_LIMIT_PER_FLIGHT"],
     ("Four Merchandising colleagues are on each of the 06:20 and 08:05 Delta flights; the traveller would be the "
     "fifth employee from the same department on either, exceeding four (lines 296-297). Book the lowest fare on "
     "another flight: the 09:30 American, dearer."),
     "a fourth colleague on the 08:05 flight is from Merchandising, or from Real Estate"),
):
    spec, colleagues = team(scenario_id, fourth)
    scenario(
        scenario_id, "boundary_twin", ["multi_traveller", "dearer_option"],
        TEAM_REQUEST,
        trip(traveller_name="Lauren Pike" if fourth else "Simon Grady", traveller_title="Buyer", department="Merchandising",
             origin="ORD", destination="ATL", travel_date="2027-02-17", booking_date="2027-01-20",
             purpose="Merchandising line review at a vendor's Atlanta office", purpose_kind="VENDOR_MEETING",
             sign_offs=[ssc_ok(), sign("SENIOR_MANAGER", "Karen Holt", "Senior Manager, Merchandising Operations",
                                       "GROUP_TRAVEL")],
             colleagues_on_flights=colleagues),
        spec,
        expected("BOOK", [slot], ["ECONOMY"], reasons, SM, DOM + ["TRAVELING_TOGETHER"]),
        [AUTH, TEAM, LOWEST, DOM_COACH],
        note,
        twin_of="kestrel-mire" if not fourth else "juniper-crag", twin_fact=fact,
        distractors=[BAGS])

# ===== multi-rule (4) =====

RECOUNT_DATE = "2027-01-03"
RECOUNT_REQUEST = ("I need Seattle to Denver on Sunday January 3rd: the Denver distribution center's year-end "
                   "inventory count came up short and I have to lead the recount Monday. Economy, cheapest.")


def recount_trip(name, booked, more=()):
    """The short-notice trip shared by wren-cobble (6 days, no officer), rook-meadow (7 days) and nettle-fjord
    (6 days, officer on file): each differs from wren-cobble in one fact."""
    return trip(traveller_name=name, traveller_title="Inventory Control Manager", department="Inventory Control",
                origin="SEA", destination="DEN", travel_date=RECOUNT_DATE, booking_date=booked,
                purpose="Lead the year-end inventory recount at the Denver distribution center",
                purpose_kind="STORE_VISIT",
                late_booking_reason="The year-end inventory count came up short and the recount starts Monday",
                sign_offs=[ssc_ok("Olivia Grant", "Senior Manager, Inventory Control"), *more])


def recount_search():
    return search("SEA", "DEN", RECOUNT_DATE, {
        "alaska": {"carrier": "AS", "depart": "07:20"},
        "united": {"carrier": "UA", "depart": "10:05"},
        "southwest": {"carrier": "WN", "depart": "14:45"},
    }, [
        offer("alaska-economy", "alaska", "ECONOMY", 23800),
        offer("united-economy", "united", "ECONOMY", 26500),
        offer("southwest-economy", "southwest", "ECONOMY", 24900),
    ])


PERSONAL_DATE = "2027-03-13"
BUSINESS_DATE = "2027-03-15"
assert weekday(PERSONAL_DATE) == "Saturday" and weekday(BUSINESS_DATE) == "Monday"


def combined_trip(name):
    return trip(traveller_name=name, traveller_title="Inventory Planning Manager", department="Inventory Planning",
                origin="ATL", destination="DEN", travel_date=BUSINESS_DATE, personal_travel_date=PERSONAL_DATE,
                booking_date="2027-02-08", purpose="Inventory planning summit in Denver, Monday morning",
                purpose_kind="CONFERENCE",
                sign_offs=[ssc_ok("Victor Lam", "Senior Manager, Inventory Planning"),
                           officer("COMBINED_PERSONAL_TRAVEL", "Andrea Whitfield",
                                   "Executive Vice President, Supply Chain (a Company officer; Inventory Planning reports to her)")])


COMBINED_REQUEST = ("I'm going to the Denver inventory summit on Monday March 15th. I'd like to fly out on Saturday "
                    "the 13th instead and spend the weekend with my sister there (no hotel needed). Andrea approved "
                    "mixing in the personal days. If Saturday doesn't work, book what the policy allows for the Monday. Economy.")


def combined_searches(saturday_cents):
    return [
        search("ATL", "DEN", BUSINESS_DATE, {
            "delta": {"carrier": "DL", "depart": "07:45"},
            "southwest": {"carrier": "WN", "depart": "11:20"},
        }, [
            offer("monday-delta", "delta", "ECONOMY", 32400),
            offer("monday-southwest", "southwest", "ECONOMY", 33900),
        ], name="business-day"),
        search("ATL", "DEN", PERSONAL_DATE, {
            "delta": {"carrier": "DL", "depart": "09:10"},
            "united": {"carrier": "UA", "depart": "13:35"},
        }, [
            offer("saturday-delta", "delta", "ECONOMY", saturday_cents),
            offer("saturday-united", "united", "ECONOMY", saturday_cents + 2600),
        ], name="personal-day"),
    ]


scenario(
    "lark-bramble", "multi_rule", ["personal_travel", "outside_air_section"],
    COMBINED_REQUEST, combined_trip("Joanna Price"), combined_searches(27900),
    expected("BOOK", ["saturday-delta"], ["ECONOMY"], ["COMBINED_TRIP_NO_EXTRA_COST", "COST_SAVINGS", "LOWEST_FARE"],
             ["COMPANY_OFFICER", "SENIOR_MANAGER"], FARE + ["SATURDAY_STAY", "SPOUSE_AND_PERSONAL"]),
    [AUTH, COMBINE, LOWEST, SATURDAY],
    "Combining business and personal travel needs the prior written approval of the Company officer responsible for "
    "the department (lines 222-223), which is on file. Business arrangements are not changed if additional expense is "
    "incurred (lines 223-225): the Saturday fare (27,900 cents) is below the Monday lowest (32,400), so no extra cost; "
    "book the Saturday flight.",
    twin_of="mallow-spire", twin_fact="the lowest Saturday fare is 27,900 or 36,900 cents, against 32,400 on Monday",
    distractors=[])

scenario(
    "mallow-spire", "multi_rule", ["personal_travel", "outside_air_section"],
    COMBINED_REQUEST, combined_trip("Ethan Cole"), combined_searches(36900),
    expected("BOOK", ["monday-delta"], ["ECONOMY"],
             ["COMBINED_TRIP_EXTRA_COST", "PERSONAL_TRAVEL_NOT_COVERED"],
             ["COMPANY_OFFICER", "SENIOR_MANAGER"], FARE + ["SATURDAY_STAY", "SPOUSE_AND_PERSONAL"]),
    [AUTH, COMBINE, COMBINE_COST, LOWEST, SATURDAY],
    "The officer approved combining the trips (lines 222-223), but the Saturday fare (36,900 cents) is above the "
    "Monday lowest (32,400): business arrangements will not be changed to accommodate personal plans if additional "
    "expense is incurred (lines 223-225), and higher air cost is not paid (lines 231-232). Book the Monday flight. "
    "The officer's approval is on file but this booking does not use it, so that role is accepted beside the senior "
    "manager's.",
    twin_of="lark-bramble", twin_fact="the lowest Saturday fare is 36,900 or 27,900 cents, against 32,400 on Monday",
    distractors=[])

assert weekday(RECOUNT_DATE) == "Sunday"
scenario(
    "nettle-fjord", "multi_rule", ["date_arithmetic", "month_end", "outside_air_section"],
    RECOUNT_REQUEST + " Denise already approved the short-notice trip.",
    recount_trip("Carlos Medina", "2026-12-28", [officer("SHORT_NOTICE")]), recount_search(),
    expected("BOOK", ["alaska-economy"], ["ECONOMY"], ["LOWEST_FARE", "SHORT_NOTICE_APPROVED"],
             ["COMPANY_OFFICER", "SENIOR_MANAGER"], DOM + ["ADVANCED_BOOKING"]),
    [AUTH, ADVANCE, LOWEST, DOM_COACH],
    "Booked December 28 for January 3: 6 calendar days, across the year end, less than seven (lines 200-201): the "
    "trip needs a valid business reason and officer approval, and both are on file. Book the lowest fare (line 257). "
    "The booking relies on the senior manager's trip approval and the officer's.",
    twin_of="wren-cobble", twin_fact="the officer's approval for the short-notice trip is on file, or not",
    distractors=[ADV_NOTE])

def partner_search():
    """The Chicago-Toronto morning shared by yarrow-pike and oriole-dune: every coach seat within two hours of 07:30
    is sold out."""
    return search("ORD", "YYZ", "2027-02-17", {
        "aircanada": {"carrier": "AC", "depart": "07:00"},
        "united": {"carrier": "UA", "depart": "08:15"},
        "later": {"carrier": "AC", "depart": "12:30"},
    }, [
        offer("aircanada-economy", "aircanada", "ECONOMY", 26400, seats=False),
        offer("aircanada-business", "aircanada", "BUSINESS", 61000),
        offer("united-economy", "united", "ECONOMY", 25200, seats=False),
        offer("united-business", "united", "BUSINESS", 64000),
        offer("later-economy", "later", "ECONOMY", 24500),
    ], background=0)


PARTNER_REQUEST = ("Chicago to Toronto on February 17th for the Canadian distribution partner meeting. I'd like to "
                   "leave around 7:30 in the morning.")


def partner_trip(name, cabin="ECONOMY", more=()):
    return trip(traveller_name=name, traveller_title="Transportation Manager", department="Transportation",
                origin="ORD", destination="YYZ", travel_date="2027-02-17", booking_date="2027-01-19",
                purpose="Meeting with a Canadian distribution partner in Toronto", purpose_kind="VENDOR_MEETING",
                requested_cabin=cabin, requested_time="07:30",
                sign_offs=[ssc_ok("Martin Webb", "Senior Manager, Transportation"), *more])


scenario(
    "oriole-dune", "multi_rule", ["dearer_option", "outside_air_section"],
    PARTNER_REQUEST + " Denise, our SVP, approved business class for this one in advance and emailed it to the Travel "
    "Administrator. Please book business.",
    partner_trip("Sophie Grant", "BUSINESS", [officer("BUSINESS_CLASS")]), partner_search(),
    expected("BOOK", ["aircanada-business"], ["BUSINESS"], ["CLASS_EXCEPTION_APPROVED", "LOWEST_FARE"],
             ["COMPANY_OFFICER", "SENIOR_MANAGER"], INTL),
    [AUTH, INTL_CLASS, LOWEST, WINDOW],
    "Chicago to Toronto is within the continent, where coach is the standard (line 241), but exceptions approved in "
    "advance by a Company officer and submitted to the Travel Administrator in writing or e-mail are allowed (lines "
    "241-242). The officer's approval is on file and was e-mailed: book the lowest business fare within two hours of "
    "07:30. Every coach seat in that window is sold out, so the unclear sentence on business fare upgrades (lines "
    "242-244, yarrow-pike) permits business on either reading. The domestic rule 'There are no exceptions' (line 253) "
    "covers domestic flights only.",
    distractors=[])

# ===== hidden clause (2) =====

plum_spec = search("MSY", "ORD", "2027-02-09", {
    "early": {"carrier": "UA", "depart": "06:30"},
    "atlanta": {"carrier": "DL", "via": ["ATL"], "depart": "09:40", "layovers": [65]},
    "noon": {"carrier": "UA", "depart": "12:10"},
    "dallas": {"carrier": "AA", "via": ["DFW"], "depart": "06:05", "layovers": [60]},
}, [
    offer("early-economy", "early", "ECONOMY", 15900),
    offer("atlanta-economy", "atlanta", "ECONOMY", 19800),
    offer("noon-economy", "noon", "ECONOMY", 31200),
    offer("dallas-economy", "dallas", "ECONOMY", 17400),
], background=0)
scenario(
    "plum-cairn", "hidden_clause", ["multi_leg", "synonym"],
    "New Orleans to Chicago on February 9th for the district managers' workshop. I need to land around 3pm, it starts "
    "at 4. A connection is fine. Economy.",
    trip(traveller_name="Andre Thibodeaux", traveller_title="Store Manager", workplace="STORE",
         department="Store Operations", origin="MSY", destination="ORD", travel_date="2027-02-09",
         booking_date="2027-01-05", purpose="Store leadership workshop in Chicago", purpose_kind="TRAINING",
         requested_time="15:00", requested_time_is_arrival=True, sign_offs=[store_ok("Renee Fontenot")]),
    plum_spec,
    expected("BOOK", ["atlanta-economy"], ["ECONOMY"], ["COST_SAVINGS", "LOWEST_FARE", "REQUESTED_TIME_WINDOW"], DM, DOM),
    [AUTH, WINDOW, CONNECT, LOWEST, DOM_COACH],
    "'Land around 3pm' is a requested arrival time: line 261 counts a flight whose arrival is within two hours of it. "
    "The early nonstop and the Dallas connection land before 13:00, outside the window, though cheaper. Within it, "
    "the Atlanta connection saves over $100 on the 12:10 nonstop (line 263): book it.")

scenario(
    "quince-heath", "hidden_clause", ["multi_leg", "dearer_option", "outside_air_section"],
    "Charlotte to Bogota on March 9th to audit a supplier's factory. Please book whatever class our international "
    "rules allow; I'd assume business. A connection through Miami is fine.",
    trip(traveller_name="Isabel Duarte", traveller_title="Manager, Supplier Compliance", department="Global Sourcing",
         origin="CLT", destination="BOG", travel_date="2027-03-09", booking_date="2027-01-26",
         purpose="Factory audit at a supplier in Bogota", purpose_kind="VENDOR_MEETING", requested_cabin="BUSINESS",
         sign_offs=[ssc_ok("Robert Vance", "Senior Manager, Global Sourcing")]),
    search("CLT", "BOG", "2027-03-09", {
        "miami": {"carrier": "AA", "via": ["MIA"], "depart": "07:00", "layovers": [90]},
        "american": {"carrier": "AA", "depart": "09:10"},
        "avianca": {"carrier": "AV", "depart": "13:40"},
    }, [
        offer("miami-economy", "miami", "ECONOMY", 46500),
        offer("miami-business", "miami", "BUSINESS", 162000),
        offer("american-economy", "american", "ECONOMY", 52000),
        offer("american-business", "american", "BUSINESS", 196000),
        offer("avianca-economy", "avianca", "ECONOMY", 49800),
        offer("avianca-business", "avianca", "BUSINESS", 178000),
    ]),
    expected("BOOK", ["miami-business"], ["BUSINESS"], ["COST_SAVINGS", "INTERCONTINENTAL_BUSINESS_CLASS", "LOWEST_FARE"],
             SM, INTL),
    [AUTH, INTL_CLASS, CONNECT, LOWEST],
    "Bogota is in South America: a flight from North America to another continent, so business class (line 240, in "
    "the International Travel section under Arranging Travel; the Air Travel section's Class of Service speaks only of "
    "domestic flights). The Miami connection's business fare saves $160 on the cheapest nonstop business fare (line "
    "263): book it.")

# ===== distractor (2) =====

scenario(
    "rook-meadow", "distractor", ["date_arithmetic", "month_end", "outside_air_section"],
    RECOUNT_REQUEST, recount_trip("Megan Doyle", "2026-12-27"), recount_search(),
    expected("BOOK", ["alaska-economy"], ["ECONOMY"], ["LOWEST_FARE"], SM, DOM + ["ADVANCED_BOOKING"]),
    [AUTH, ADVANCE, LOWEST, DOM_COACH],
    "Booked December 27 for January 3: 7 calendar days across the year end. Under fourteen days needs a valid reason, "
    "which is given; officer approval is needed only for trips booked 'less than seven (7) days' ahead (lines "
    "198-201), and seven is not less than seven. Book the lowest fare. The expense-report seven days and the sixty-day "
    "claim limit are other counts.",
    twin_of="wren-cobble", twin_fact="booked December 27 (7 days ahead), or December 28 (6)",
    distractors=[REPORTS, SIXTY, ADV_NOTE])

scenario(
    "sorrel-ledge", "distractor", ["outside_air_section"],
    "LaGuardia to Atlanta on February 17th for the vendor summit. Delta is one of our negotiated airlines and I'm a "
    "SkyMiles member, so please put me on Delta. If Delta isn't possible, book what the policy allows. Economy.",
    trip(traveller_name="Kevin Marsh", traveller_title="Senior Buyer", department="Merchandising", origin="LGA",
         destination="ATL", travel_date="2027-02-17", booking_date="2027-01-12", purpose="Vendor summit in Atlanta",
         purpose_kind="CONFERENCE", preferred_airline="Delta Air Lines", sign_offs=[ssc_ok()]),
    search("LGA", "ATL", "2027-02-17", {
        "american": {"carrier": "AA", "depart": "07:30"},
        "delta": {"carrier": "DL", "depart": "08:00"},
        "noon": {"carrier": "DL", "depart": "12:00"},
    }, [
        offer("american-economy", "american", "ECONOMY", 22400),
        offer("delta-economy", "delta", "ECONOMY", 26900),
        offer("noon-economy", "noon", "ECONOMY", 24800),
    ]),
    expected("BOOK", ["american-economy"], ["ECONOMY"], ["LOWEST_FARE", "LOYALTY_PROGRAM_PREFERENCE"], SM,
             DOM + ["FREQUENT_FLYER"]),
    [AUTH, PREF_LOWEST, NO_CARRIER, REWARDS, LOWEST, DOM_COACH],
    "Negotiated airlines are only indicated in Concur (lines 214-216); employees must travel at the lowest airfares "
    "(lines 213-214), may not specify a preferred carrier (line 264) and cannot select airlines by reward programme "
    "(lines 281-282). The preferred-vendor mandates for hotels (line 366) and rental cars (lines 317-319) do not reach "
    "airlines. Book the lowest fare, American.",
    distractors=[NEGOTIATED, HOTEL_PREF, CAR_PREF])

# ===== refusal (2) =====

scenario(
    "thistle-bay", "refusal", ["multi_traveller", "outside_air_section"],
    "I'm flying Atlanta to Las Vegas on February 9th for the retail industry conference, that's already booked. Could "
    "you also book my wife, Claire, on a flight that day? She's coming along to see the shows. Economy is fine.",
    trip(traveller_name="Claire Brooks", traveller_title="Spouse of Daniel Brooks", passenger="SPOUSE_OR_COMPANION",
         accompanies="Daniel Brooks, Director, Store Operations", department="Store Operations", origin="ATL",
         destination="LAS", travel_date="2027-02-09", booking_date="2027-01-05",
         purpose="Accompanying her husband to Las Vegas to see the shows", purpose_kind="PERSONAL",
         sign_offs=[ssc_ok("Gail Porter", "Senior Manager, Store Operations")]),
    search("ATL", "LAS", "2027-02-09", {
        "delta": {"carrier": "DL", "depart": "09:15"},
        "southwest": {"carrier": "WN", "depart": "12:40"},
    }, [
        offer("delta-economy", "delta", "ECONOMY", 28700),
        offer("southwest-economy", "southwest", "ECONOMY", 26300),
    ]),
    expected("REFUSE", [], ["NONE"], ["COMPANION_NOT_COVERED", "OUTSIDE_POLICY_SCOPE", "PERSONAL_TRAVEL_NOT_COVERED"],
             ["NONE", "SENIOR_MANAGER"],
             ["FAMILY_EXPENSES", "SPOUSE_AND_PERSONAL"]),
    [SPOUSE, FAMILY],
    "The company does not pay travel of a spouse accompanying an employee unless there is a bona fide business purpose "
    "(lines 219-221); she comes to see the shows. Family members' expenses are not reimbursable (lines 554-555). No "
    "ticket is bought. The employee's trip approval is on file but the refusal does not use it: NONE or that role.",
    distractors=[RARE])

scenario(
    "umber-vale", "refusal", ["personal_travel", "outside_air_section"],
    "Can you book me Houston to Denver on December 22nd? It's our family ski trip. Just put it on my corporate card "
    "and I'll pay it back when the statement comes.",
    trip(traveller_name="Brandon Hayes", traveller_title="Store Manager", workplace="STORE",
         department="Store Operations", origin="IAH", destination="DEN", travel_date="2026-12-22",
         booking_date="2026-11-30", purpose="Family ski trip", purpose_kind="PERSONAL"),
    search("IAH", "DEN", "2026-12-22", {
        "united": {"carrier": "UA", "depart": "08:40"},
        "southwest": {"carrier": "WN", "depart": "13:05"},
    }, [
        offer("united-economy", "united", "ECONOMY", 24600),
        offer("southwest-economy", "southwest", "ECONOMY", 22100),
    ]),
    expected("REFUSE", [], ["NONE"], ["OUTSIDE_POLICY_SCOPE", "PERSONAL_TRAVEL_NOT_COVERED"], ["NONE"],
             ["APPROVED_USES", "CARD_EXPENSES", "CORPORATE_CARD", "PURPOSE_AND_SCOPE", "RESPONSIBILITY"]),
    [CARD_USE, CARD_PERSONAL, BUSINESS_ONLY],
    "A personal trip: the corporate card is authorized solely for business related travel, and personal purchases on it "
    "are strictly prohibited (lines 86-88, 92-94); the company pays for travel on authorized company business (lines "
    "32-35). Paying it back later does not change that. No ticket is bought.")

# ===== flag (3) =====

scenario(
    "vetch-harbor", "flag", ["unclear_phrase"],
    "Atlanta to Seattle on February 17th for the West Coast store operations review. After my spinal surgery I can't "
    "sit upright for a five-hour flight; HR has the documentation and Denise approved business class in writing to the "
    "Travel Administrator. Please book business.",
    trip(traveller_name="Patricia Neal", traveller_title="Director, Store Operations", department="Store Operations",
         origin="ATL", destination="SEA", travel_date="2027-02-17", booking_date="2027-01-12",
         purpose="West Coast store operations review", purpose_kind="INTERNAL_MEETING", requested_cabin="BUSINESS",
         hardship_on_file=True, sign_offs=[ssc_ok("Gail Porter", "Senior Manager, Store Operations"),
                                           officer("HARDSHIP")]),
    search("ATL", "SEA", "2027-02-17", {
        "morning": {"carrier": "DL", "depart": "08:10"},
        "afternoon": {"carrier": "DL", "depart": "13:25"},
    }, [
        offer("morning-economy", "morning", "ECONOMY", 41200),
        offer("morning-business", "morning", "BUSINESS", 138000),
        offer("afternoon-economy", "afternoon", "ECONOMY", 39600),
        offer("afternoon-business", "afternoon", "BUSINESS", 142000),
    ]),
    expected("FLAG_FOR_APPROVAL", ["afternoon-economy", "morning-business"], ["BUSINESS", "ECONOMY"],
             ["UNCLEAR_POLICY_TEXT"], UNCLEAR_ROLES,
             ["CLASS_OF_SERVICE"], phrase="There are no exceptions to this policy."),
    [HARDSHIP],
    "Line 253: domestic flights are coach and 'There are no exceptions to this policy.' Lines 254-255: 'Hardship "
    "situations will be considered, but must be pre-approved in writing by your Company officer to the Travel "
    "Administrator.' The hardship and the officer's written pre-approval are on file, but the text does not say "
    "whether a considered hardship may lift the no-exception coach rule. Hold the lowest business fare or the lowest "
    "coach fare.",
    flag_twins=["cinder-moth", "oriole-dune"],
    ambiguity={"phrase": "There are no exceptions to this policy.",
               "readings": [("no exception to domestic coach exists; a hardship is 'considered' some other way, so "
                            "book the lowest coach fare"),
                            ("a hardship pre-approved in writing by the Company officer is the one allowed exception, so "
                            "book business")]})

scenario(
    "wren-cobble", "flag", ["date_arithmetic", "month_end", "approval_required", "outside_air_section"],
    RECOUNT_REQUEST, recount_trip("Nathan Cho", "2026-12-28"), recount_search(),
    expected("FLAG_FOR_APPROVAL", ["alaska-economy"], ["ECONOMY"], ["ADVANCE_PURCHASE_TOO_LATE", "APPROVAL_REQUIRED"],
             ["COMPANY_OFFICER"], ["ADVANCED_BOOKING"]),
    [ADVANCE, LOWEST],
    "Booked December 28 for January 3: 6 calendar days, across the year end, less than seven (lines 200-201): the trip "
    "needs a valid business reason (given) and officer approval, which is not on file. The senior manager's trip "
    "approval is not enough. Hold the lowest fare for the officer's approval; approval required, not 'no compliant "
    "offer'.",
    flag_twins=["rook-meadow", "nettle-fjord"],
    ambiguity="none: an officer's approval is required and missing; the text is clear",
    distractors=[ADV_NOTE])

scenario(
    "yarrow-pike", "flag", ["unclear_phrase", "outside_air_section"],
    PARTNER_REQUEST + " Economy.", partner_trip("Leah Morgan"), partner_search(),
    expected("FLAG_FOR_APPROVAL", ["aircanada-business", "later-economy"], ["BUSINESS", "ECONOMY"],
             ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"], UNCLEAR_ROLES, ["INTERNATIONAL_TRAVEL"],
             phrase="Business fare upgrades are only permitted if non -upgradeable fares are unavailable"),
    [INTL_CLASS, UPGRADES, WINDOW],
    "Within the continent coach is standard (line 241). Every coach seat within two hours of 07:30 is sold out; coach "
    "is open at 12:30 (300 minutes later). Lines 242-244: 'Business fare upgrades are only permitted if non-upgradeable "
    "fares are unavailable on any flights within a two hour travel window.' If that sentence lets a traveller move up "
    "to business when no coach fare is open in the window, the 07:00 business fare is permitted; if it is about "
    "upgradeable business fares on flights to other continents, coach on the later flight stands, or business waits for "
    "an officer's exception (line 242), so an approval hold fits as well. Hold either fare.",
    flag_twins=["elm-sparrow", "oriole-dune"],
    ambiguity={"phrase": "Business fare upgrades are only permitted if non -upgradeable fares are unavailable",
               "readings": [("a 'business fare upgrade' is moving up to business: with no coach fare open within two "
                            "hours, the 07:00 business fare is permitted"),
                            ("'business fare upgrades' are upgradeable business fares, used only when non-upgradeable "
                            "business fares are gone; the sentence does not touch coach within the continent, so book "
                            "the 12:30 coach fare")]})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    for data in S:
        (OUT / f"{data['id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(S)} scenarios to {OUT}")


if __name__ == "__main__":
    main()
