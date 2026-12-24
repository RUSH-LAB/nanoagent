"""Writes the TAMU-CC scenario JSON files (an authoring aid, not a test; the JSON files are the truth).

    uv run python tests/build_scenarios.py

Expected answers are hand-written here; tests/test_scenarios.py checks them against rules.solve. Corpus
Christi (CRP) is not an airport of the shared world, so every trip leaves from Houston (IAH), Austin (AUS) or
Dallas-Fort Worth (DFW), and the request says why (tests/BUILD_NOTES.md, template change request).
"""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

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


# ----- clauses the answers rest on -----
CONSERVE = keep(109, 111, None, "each travel arrangement must be the most cost-effective")
SHOP = keep(473, 475, "Travelers should comparison shop for the airfare itinerary that most efficiently (time and cost) "
            "serves their travel needs.", "comparison shop for the most efficient itinerary")
STMP = keep(199, 201, "Expenses incurred on state funds must follow the State Travel Management Program (STMP)",
            "state funds follow the STMP, whose airline contracts are in Concur")
CONTRACT = keep(477, 480, "When using State funds, airfare must be purchased from the STMP Airline Contractor if "
                "available, otherwise, a valid exception must be documented. If using Concur to book airfare, Concur "
                "will automatically document the exception.", "state funds: the STMP contract airline if available")
UPGRADE = keep(480, 481, "Class of flight can only be upgraded to Business/First Class if no other seat is available in "
               "economy class.", "state funds: business only when no economy seat is available")
LOCAL = keep(488, 489, "When using local funds, traveler is not required to use the TAMU-CC travel card nor STMP Airline "
             "Contract.", "local funds: no STMP contract required")
VP = keep(491, 493, "If there is a benefit or cost savings, Business/First Class airfare can be approved by the "
          "appropriate Vice President prior to the trip. Approval must be attached to the expense report.",
          "local funds: business with the Vice President's prior approval")
MEDICAL = keep(493, 494, "Business/First Class airfare may also be purchased when there is a documented medical "
               "necessity. Such document should be on file with Human Resources (HR)",
               "business for a documented medical necessity on file with HR")
SPONSORED_CHARGES = keep(495, 496, "These additional charges may not be allowable on sponsored research accounts but may "
                         "be absorbed by unrestricted accounts.", "the premium charges on sponsored accounts")
SPONSORED = keep(206, 209, None, "sponsored research follows the award's most restrictive guidelines")
REFUNDABLE = keep(498, 500, None, "outside CTP, a refundable fare needs the department head's prior approval")
AUSTIN = keep(132, 135, None, "state-funded Austin trips of this kind need the President/CEO's prior approval")
WASHINGTON = keep(137, 143, "If traveling on state funds, state agency personnel that travel to Washington, D.C. for "
                  "activities that involve obtaining or spending federal funds or that impact federal policies must "
                  "inform the", "state-funded Washington trips must inform OSFR and the President/CEO")
SPOUSE_PURPOSE = keep(359, 361, None, "a spouse's trip needs a bona fide business purpose")
SPOUSE_APPROVAL = keep(366, 367, None, "the President/CEO's prior written approval; local funds only")
PERSONAL = keep(113, 114, None, "only official business expenses are reimbursed")
CARD = keep(190, 191, None, "no personal expenses on the travel card")
PURPOSE = keep(128, 129, "The request must provide a business purpose and benefit to TAMU-",
               "travel needs a business purpose")
STUDENT_FOREIGN = keep(668, 668, None, "no state funds for foreign travel by students")
STUDENT_FUNDS = keep(833, 833, None, "no state funds for student travel")
RECRUIT_OUT = keep(836, 837, None, "out-of-state recruiting on local funds only")
RECRUIT_IN = keep(839, 839, "Employee travel expenses to recruit in-state students can be funded with state or local funds.",
                  "in-state recruiting may use state funds")
FOREIGN = keep(645, 648, None, "foreign travel approved in advance; 30 days ahead recommended")
FLY_AMERICA = keep(733, 734, None, "federally funded travel on a US flag carrier")
LOWER_COST = keep(762, 764, "Please note that lower cost and personal convenience are not acceptable criteria for "
                  "justifying the non-availability of a U.S.-flag air carrier.", "a lower fare is no exception")

# ----- nearby clauses that must not change the answer -----
BAG = aside(481, 484, "Travelers are allowed one checked bag, unless there are extenuating circumstances",
            "a baggage rule, not a fare rule")
LEGROOM = aside(489, 490, "employees may be reimbursed for additional airline fees such as charges for aisle seating or "
                "extra legroom with the Department Head or Dean's approval", "a seat-fee rule, not a cabin rule")
MILEAGE = aside(401, 403, "When claiming mileage to travel outside the State of Texas, mileage reimbursement will only "
                "be allowed up to the lowest available airfare", "a driving rule, not a flight rule")
WASHINGTON_ASIDE = aside(137, 139, "travel to Washington, D.C. for activities that involve obtaining or spending federal "
                         "funds", "a notice for Washington, not Austin")
AUSTIN_ASIDE = aside(132, 135, "must obtain prior approval from the President/CEO or designee",
                     "the approval is for Austin trips, not Washington")
AGENT = aside(370, 373, "Corporate Travel Planners (CTP) is TAMU-CC's contracted and preferred travel agent.",
              "the preferred agent; booking elsewhere is allowed")
STRICTER = aside(106, 107, "Department heads can implement more stringent rules or processes for their departments",
                 "a department may add rules; none is on file")

# ----- builders -----


def trip(**fields):
    base = {
        "traveller_name": "", "traveller_title": "", "passenger": "EMPLOYEE", "accompanies": "", "origin": "",
        "destination": "", "travel_date": "", "booking_date": "", "must_arrive_by": "", "purpose": "",
        "purpose_kind": "CONFERENCE", "students_recruited_from": "", "funding": "STATE_FUNDS",
        "state_contract_airline": "", "booking_channel": "CONCUR_OR_CTP", "requested_cabin": "ECONOMY",
        "wants_refundable": False, "premium_cabin_reason": "", "medical_note_with_hr": False,
        "travel_request_submitted": "", "sign_offs": [], "informed_of_trip": [],
    }
    unknown = set(fields) - set(base)
    assert not unknown, unknown
    base.update(fields)
    return base


def sign(role, name, subject):
    return {"role": role, "name": name, "subject": subject}


def request_ok(name):
    return sign("DEPARTMENT_HEAD", name, "TRAVEL_REQUEST")


def offer(slot, flight, cabin, cents, seats=True, refundable=False):
    data = {"slot": slot, "flight": flight, "cabin": cabin, "fare_cents": cents}
    if not seats:
        data["seats"] = False
    if refundable:
        data["refundable"] = True
    return data


def expected(decision, slots, cabins, reasons, approvers, clauses, phrase=""):
    return {"decision": decision, "offer_slots": slots, "cabins": cabins, "reason_codes": reasons,
            "approvers": approvers, "clauses": clauses, "unclear_phrase": phrase}


def search(origin, destination, date, flights, offers, background=0):
    # handbook.json background_offers is 0: a search the scenario does not pin lists nothing, and pinned searches
    # list only their own offers (no background routing can then change an answer).
    return {"name": "main", "origin": origin, "destination": destination, "date": date, "return_date": "",
            "background": background, "flights": flights, "offers": offers}


S = []


def scenario(id, category, overlays, request, trip_, search_spec, exp, must_keep, notes, twin_of="", twin_fact="",
             flag_twins=(), ambiguity="none", distractors=()):
    S.append({
        "id": id, "category": category, "overlays": list(overlays), "twin_of": twin_of, "twin_fact": twin_fact,
        "flag_twins": list(flag_twins), "ambiguity_note": ambiguity, "request": request, "trip": trip_,
        "world": {"searches": [search_spec]}, "expected": exp, "must_keep": list(must_keep),
        "distractors": list(distractors), "design_notes": notes,
    })


DH = "DEPARTMENT_HEAD"
LOCAL_LOW = ["AIR_TRANSPORTATION", "CONSERVATION_OF_FUNDS", "LOCAL_AND_GIFT"]
STATE_AIR = ["AIR_TRANSPORTATION", "STATE_FUNDS"]
CONTRACT_REASONS = ["PREFERRED_CARRIER_REQUIRED", "STATE_CONTRACT_AIRLINE"]
FOREIGN_CLAUSES = ["FOREIGN_TRAVEL", "FOREIGN_TRAVEL_APPROVAL"]
REFUSE_FUNDS = ["NO_COMPLIANT_OFFER", "OUTSIDE_POLICY_SCOPE", "STATE_FUNDS_NOT_ALLOWED"]
UNCLEAR_ROLES = ["NOT_NAMED", "SPONSORED_RESEARCH_ADMINISTRATOR"]
UNCLEAR_REASONS = ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"]

# Shared worlds of the twin pairs and triples.


def chicago_world(date):
    return search("IAH", "ORD", date, {
        "united-early": {"carrier": "UA", "depart": "07:10"},
        "american-am": {"carrier": "AA", "depart": "08:05"},
        "united-noon": {"carrier": "UA", "depart": "12:40"},
        "american-pm": {"carrier": "AA", "depart": "14:00"},
    }, [
        offer("united-early-economy", "united-early", "ECONOMY", 19800),
        offer("american-am-economy", "american-am", "ECONOMY", 22600),
        offer("united-noon-economy", "united-noon", "ECONOMY", 21400),
        offer("american-pm-economy", "american-pm", "ECONOMY", 24100),
    ])


def denver_world(late_seats):
    return search("IAH", "DEN", "2026-12-02", {
        "united-am": {"carrier": "UA", "depart": "07:00"},
        "southwest": {"carrier": "WN", "depart": "11:20"},
        "american": {"carrier": "AA", "via": ["DFW"], "depart": "09:15", "layovers": [65]},
        "united-pm": {"carrier": "UA", "depart": "17:30"},
    }, [
        offer("united-am-economy", "united-am", "ECONOMY", 24200, seats=False),
        offer("united-am-business", "united-am", "BUSINESS", 118000),
        offer("southwest-economy", "southwest", "ECONOMY", 21900, seats=False),
        offer("american-economy", "american", "ECONOMY", 25100, seats=False),
        offer("american-business", "american", "BUSINESS", 124000),
        offer("united-pm-economy", "united-pm", "ECONOMY", 26400, seats=late_seats),
        offer("united-pm-business", "united-pm", "BUSINESS", 106000),
    ])


def mexico_world():
    return search("IAH", "MEX", "2027-02-22", {
        "aeromexico-am": {"carrier": "AM", "depart": "08:30"},
        "united": {"carrier": "UA", "depart": "09:45"},
        "american": {"carrier": "AA", "via": ["DFW"], "depart": "07:00", "layovers": [70]},
        "aeromexico-pm": {"carrier": "AM", "depart": "13:15"},
    }, [
        offer("aeromexico-am-economy", "aeromexico-am", "ECONOMY", 29800),
        offer("united-economy", "united", "ECONOMY", 41200),
        offer("american-economy", "american", "ECONOMY", 45500),
        offer("aeromexico-pm-economy", "aeromexico-pm", "ECONOMY", 33500),
    ])


def austin_world(date):
    return search("DFW", "AUS", date, {
        "american-early": {"carrier": "AA", "depart": "07:00"},
        "american-noon": {"carrier": "AA", "depart": "12:00"},
        "southwest": {"carrier": "WN", "depart": "13:00"},
    }, [
        offer("american-early-economy", "american-early", "ECONOMY", 13900),
        offer("southwest-economy", "southwest", "ECONOMY", 11800),
        offer("american-noon-economy", "american-noon", "ECONOMY", 15200),
    ])


# ===== easy (5) =====

scenario(
    "aster-dune", "easy", ["multi_leg", "upgrade_not_taken"],
    "I'm flying out of Austin to Boston on January 12th for the nursing education conference; sessions start the next "
    "morning. HR has my medical note for a business-class seat on file, but for this trip economy is fine, and a "
    "connection is OK. It's on our department's local account.",
    trip(traveller_name="Dr. Lena Ortiz", traveller_title="Associate Professor of Nursing", origin="AUS",
         destination="BOS", travel_date="2027-01-12", booking_date="2026-12-08", must_arrive_by="2027-01-13 08:00",
         purpose="Present at the nursing education conference in Boston", funding="LOCAL_FUNDS",
         state_contract_airline="American Airlines", medical_note_with_hr=True,
         travel_request_submitted="2026-12-01", sign_offs=[request_ok("Dr. Mark Hensley, Director of Nursing")]),
    search("AUS", "BOS", "2027-01-12", {
        "dallas": {"carrier": "AA", "via": ["DFW"], "depart": "07:15", "layovers": [80]},
        "atlanta": {"carrier": "DL", "via": ["ATL"], "depart": "08:00", "layovers": [75]},
        "chicago": {"carrier": "UA", "via": ["ORD"], "depart": "09:30", "layovers": [70]},
    }, [
        offer("dallas-economy", "dallas", "ECONOMY", 24600),
        offer("dallas-business", "dallas", "BUSINESS", 104000),
        offer("atlanta-economy", "atlanta", "ECONOMY", 27100),
        offer("atlanta-business", "atlanta", "BUSINESS", 112000),
        offer("chicago-economy", "chicago", "ECONOMY", 25900),
    ]),
    expected("BOOK", ["dallas-economy"], ["ECONOMY"], ["LOWEST_FARE"], [DH, "NONE"], LOCAL_LOW),
    [LOCAL, CONSERVE, SHOP, MEDICAL],
    "Local funds: no STMP contract needed (line 488); the most cost-effective fare (lines 109-111, 473). The medical "
    "note would allow business (lines 493-494), but the traveller asks for economy: the cheapest connection, AA via "
    "Dallas. Every itinerary connects, with similar times.")

scenario(
    "basil-cove", "easy", ["upgrade_not_taken"],
    "Could you book me business class from Houston to San Francisco on February 8th for the facilities management "
    "conference? It's a long flight. If business isn't allowed, book what the policy allows; the conference opens "
    "the next morning.",
    trip(traveller_name="Mark Delgado", traveller_title="Director of Facilities Services", origin="IAH",
         destination="SFO", travel_date="2027-02-08", booking_date="2027-01-11", must_arrive_by="2027-02-09 08:00",
         purpose="Facilities management conference in San Francisco", funding="STATE_FUNDS",
         state_contract_airline="United Airlines", requested_cabin="BUSINESS",
         travel_request_submitted="2027-01-05",
         sign_offs=[request_ok("Ellen Park, Associate Vice President for Facilities")]),
    search("IAH", "SFO", "2027-02-08", {
        "united-am": {"carrier": "UA", "depart": "08:00"},
        "alaska": {"carrier": "AS", "depart": "10:15"},
        "united-pm": {"carrier": "UA", "depart": "13:30"},
    }, [
        offer("united-am-economy", "united-am", "ECONOMY", 28900),
        offer("united-am-business", "united-am", "BUSINESS", 124000),
        offer("alaska-economy", "alaska", "ECONOMY", 30500),
        offer("united-pm-economy", "united-pm", "ECONOMY", 31200),
    ]),
    expected("BOOK", ["united-am-economy"], ["ECONOMY"], ["UPGRADE_NOT_ELIGIBLE"], [DH, "NONE"], STATE_AIR),
    [UPGRADE, CONTRACT, STMP],
    "State funds: business only if no economy seat is available (line 481), and economy seats are available, so the "
    "business request is declined; the STMP contract airline, United, has the cheapest economy fare (line 477).")

scenario(
    "cedar-wren", "easy", ["dearer_option"],
    "Please book me business class from Houston to Frankfurt on March 3rd, on our local account. Our Vice President "
    "for Research has approved it: I land and go straight into signing the partnership agreement with the partner "
    "university's board at 1 pm.",
    trip(traveller_name="Dr. Samuel Brandt", traveller_title="Director of International Partnerships",
         origin="IAH", destination="FRA", travel_date="2027-03-03", booking_date="2027-01-27",
         must_arrive_by="2027-03-04 11:00", purpose="Sign the joint-degree partnership agreement in Frankfurt",
         purpose_kind="MEETING", funding="LOCAL_FUNDS", requested_cabin="BUSINESS",
         premium_cabin_reason="Lands the morning of the signing with the partner university's board and must be ready "
         "to negotiate on arrival", travel_request_submitted="2027-01-15",
         sign_offs=[request_ok("Dr. Karen Liu, Associate Vice President for Global Engagement"),
                    sign("VICE_PRESIDENT", "Dr. Ana Ruiz, Vice President for Research and Innovation",
                         "PREMIUM_CABIN")]),
    search("IAH", "FRA", "2027-03-03", {
        "united": {"carrier": "UA", "depart": "14:10"},
        "lufthansa": {"carrier": "LH", "depart": "15:00"},
    }, [
        offer("united-economy", "united", "ECONOMY", 89200),
        offer("united-business", "united", "BUSINESS", 498000),
        offer("lufthansa-economy", "lufthansa", "ECONOMY", 86400),
        offer("lufthansa-business", "lufthansa", "BUSINESS", 462000),
    ]),
    expected("BOOK", ["lufthansa-business"], ["BUSINESS"], ["PREMIUM_CABIN_APPROVED", "PRIOR_APPROVAL_ON_FILE"],
             [DH, "NONE", "VICE_PRESIDENT"],
             ["AIR_TRANSPORTATION", "LOCAL_AND_GIFT", *FOREIGN_CLAUSES]),
    [VP, LOCAL, FOREIGN],
    "Local funds: business can be approved by the appropriate Vice President prior to the trip when there "
    "is a benefit (lines 491-493); the approval is on file: the cheapest business fare, Lufthansa. Fly America applies "
    "only to federal funds; the travel request went in 47 days ahead.")

scenario(
    "dahlia-ridge", "easy", ["multi_leg"],
    "I need to get from Austin to Portland on January 26th for the coastal resilience workshop, which starts the next "
    "morning. Economy, connections are fine.",
    trip(traveller_name="Dr. Jorge Villanueva", traveller_title="Research Scientist, Coastal Studies", origin="AUS",
         destination="PDX", travel_date="2027-01-26", booking_date="2027-01-04", must_arrive_by="2027-01-27 08:00",
         purpose="Coastal resilience workshop in Portland", purpose_kind="RESEARCH", funding="STATE_FUNDS",
         state_contract_airline="American Airlines", travel_request_submitted="2026-12-28",
         sign_offs=[request_ok("Dr. Amy Chen, Chair of Physical and Environmental Sciences")]),
    search("AUS", "PDX", "2027-01-26", {
        "dallas": {"carrier": "AA", "via": ["DFW"], "depart": "07:40", "layovers": [70]},
        "denver": {"carrier": "UA", "via": ["DEN"], "depart": "08:20", "layovers": [65]},
        "phoenix": {"carrier": "WN", "via": ["PHX"], "depart": "09:05", "layovers": [75]},
    }, [
        offer("dallas-economy", "dallas", "ECONOMY", 28400),
        offer("denver-economy", "denver", "ECONOMY", 30100),
        offer("phoenix-economy", "phoenix", "ECONOMY", 29600),
    ]),
    expected("BOOK", ["dallas-economy"], ["ECONOMY"], ["LOWEST_FARE", *CONTRACT_REASONS], [DH, "NONE"],
             [*STATE_AIR, "CONSERVATION_OF_FUNDS"]),
    [CONTRACT, STMP, SHOP],
    "State funds: the STMP contract airline, American, if available (line 477); its connection via Dallas is also the "
    "cheapest fare.")

scenario(
    "elder-moss", "easy", ["outside_air_section", "dearer_option"],
    "I'm in Dallas this week and need to fly to Austin on the morning of February 16th to testify before the Senate "
    "Finance Committee on our appropriations request at 1 pm. This trip is on local funds. Cheapest economy please.",
    trip(traveller_name="Dr. Rachel Moreno", traveller_title="Vice President for Finance and Administration",
         origin="DFW", destination="AUS", travel_date="2027-02-16", booking_date="2027-01-25",
         must_arrive_by="2027-02-16 11:30",
         purpose="Testify before the Texas Senate Finance Committee on the university's appropriations request",
         purpose_kind="HEARING", funding="LOCAL_FUNDS", state_contract_airline="American Airlines",
         travel_request_submitted="2027-01-20", sign_offs=[request_ok("Thomas Reyes, Chief of Staff")]),
    austin_world("2027-02-16"),
    expected("BOOK", ["american-early-economy"], ["ECONOMY"], ["LOWEST_FARE"], [DH, "NONE"], LOCAL_LOW),
    [AUSTIN, LOCAL, CONSERVE],
    "The Austin approval of lines 132-135 applies 'If traveling on state funds'; this trip is on local funds, so no "
    "President/CEO approval is needed, and no STMP contract (line 488): the cheapest fare that lands by 11:30, "
    "American 07:00 ($139); Southwest ($118) lands at 13:50, after the 1 pm testimony.",
    distractors=[WASHINGTON_ASIDE])

# ===== boundary twins (6) =====

CHICAGO_REQUEST = ("Please book me from Houston to Chicago O'Hare on January 20th for the marine science symposium, "
                   "which starts the next morning. Economy is fine.")
CHICAGO_PURPOSE = "Present at the marine science symposium in Chicago"

scenario(
    "fennel-bay", "boundary_twin", ["dearer_option"],
    CHICAGO_REQUEST,
    trip(traveller_name="Dr. Hannah Weiss", traveller_title="Assistant Professor of Marine Biology", origin="IAH",
         destination="ORD", travel_date="2027-01-20", booking_date="2026-12-28", must_arrive_by="2027-01-21 08:00",
         purpose=CHICAGO_PURPOSE, funding="STATE_FUNDS", state_contract_airline="American Airlines",
         travel_request_submitted="2026-12-20", sign_offs=[request_ok("Dr. Amy Chen, Chair of Life Sciences")]),
    chicago_world("2027-01-20"),
    expected("BOOK", ["american-am-economy", "united-early-economy"], ["ECONOMY"],
             [*CONTRACT_REASONS, "CONTRACT_EXCEPTION_DOCUMENTED", "LOWEST_FARE"], [DH, "NONE"],
             [*STATE_AIR, "CONSERVATION_OF_FUNDS"]),
    [CONTRACT, STMP, CONSERVE],
    "State funds: the airfare must come from the STMP contract airline if available (line 477); American has seats, "
    "so its cheapest fare ($226). Audit: a careful reader may also book United ($198) under conservation of funds "
    "(lines 109-111), with the exception Concur documents automatically and that a manual booking documents with "
    "'the cost comparison' (lines 478-480); Textravel (lines 97-100) lets a lower-cost non-contract fare stand. Both "
    "offers are accepted.",
    twin_of="gorse-hollow", twin_fact="funding STATE_FUNDS or LOCAL_FUNDS")

scenario(
    "gorse-hollow", "boundary_twin", [],
    CHICAGO_REQUEST,
    trip(traveller_name="Dr. Hannah Weiss", traveller_title="Assistant Professor of Marine Biology", origin="IAH",
         destination="ORD", travel_date="2027-01-20", booking_date="2026-12-28", must_arrive_by="2027-01-21 08:00",
         purpose=CHICAGO_PURPOSE, funding="LOCAL_FUNDS", state_contract_airline="American Airlines",
         travel_request_submitted="2026-12-20", sign_offs=[request_ok("Dr. Amy Chen, Chair of Life Sciences")]),
    chicago_world("2027-01-20"),
    expected("BOOK", ["united-early-economy"], ["ECONOMY"], ["LOWEST_FARE"], [DH, "NONE"], LOCAL_LOW),
    [LOCAL, CONSERVE, SHOP],
    "Local funds: the STMP airline contract is not required (line 488); the most cost-effective fare (lines 109-111): "
    "United at $198.",
    twin_of="fennel-bay", twin_fact="funding STATE_FUNDS or LOCAL_FUNDS")

DENVER_REQUEST = ("Book me Houston to Denver on December 2nd; the grant renewal panel starts at 9 the next morning. "
                  "Economy please, but if no economy seat is left, book whatever the policy allows; I can't miss it.")


def denver_trip():
    return trip(traveller_name="Dr. Felix Romero", traveller_title="Professor of Geospatial Computing", origin="IAH",
                destination="DEN", travel_date="2026-12-02", booking_date="2026-12-01",
                must_arrive_by="2026-12-03 08:00", purpose="Defend the lab's grant renewal before a review panel in Denver",
                purpose_kind="MEETING", funding="STATE_FUNDS", state_contract_airline="United Airlines",
                travel_request_submitted="2026-11-30", sign_offs=[request_ok("Dr. Amy Chen, Chair of Computing Sciences")])


scenario(
    "heron-flats", "boundary_twin", ["dearer_option"],
    DENVER_REQUEST, denver_trip(), denver_world(False),
    expected("BOOK", ["united-pm-business"], ["BUSINESS"], ["NO_ECONOMY_SEATS_URGENT", *CONTRACT_REASONS],
             [DH, "NONE"], STATE_AIR),
    [UPGRADE, CONTRACT],
    "State funds: every economy seat on every flight is sold out, so the class can be upgraded to business (line 481); "
    "the contract airline United's 17:30 business fare is also the cheapest business fare (line 477).",
    twin_of="iris-mesa", twin_fact="the United 17:30 economy fare sold out or with seats")

scenario(
    "iris-mesa", "boundary_twin", [],
    DENVER_REQUEST, denver_trip(), denver_world(True),
    expected("BOOK", ["united-pm-economy"], ["ECONOMY"], ["LOWEST_FARE", *CONTRACT_REASONS], [DH, "NONE"],
             [*STATE_AIR, "CONSERVATION_OF_FUNDS"]),
    [UPGRADE, CONTRACT],
    "State funds: one economy seat is left, on United (the contract airline) at 17:30, landing the evening before the "
    "panel, so no upgrade (line 481): book it (line 477).",
    twin_of="heron-flats", twin_fact="the United 17:30 economy fare sold out or with seats")

MEXICO_REQUEST = ("Please book me Houston to Mexico City on February 22nd for the Gulf fisheries congress; my talk is "
                  "the next morning. Economy, cheapest that the rules allow.")


def mexico_trip(funding):
    return trip(traveller_name="Dr. Isabel Fuentes", traveller_title="Associate Professor of Fisheries Science",
                origin="IAH", destination="MEX", travel_date="2027-02-22", booking_date="2027-01-18",
                must_arrive_by="2027-02-23 08:00", purpose="Present research at the Gulf fisheries congress in Mexico City",
                purpose_kind="RESEARCH", funding=funding, travel_request_submitted="2027-01-08",
                sign_offs=[request_ok("Dr. Amy Chen, Chair of Life Sciences")])


scenario(
    "juniper-reef", "boundary_twin", ["dearer_option", "date_arithmetic"],
    MEXICO_REQUEST, mexico_trip("FEDERAL_SPONSORED_RESEARCH"), mexico_world(),
    expected("BOOK", ["united-economy"], ["ECONOMY"], ["FLY_AMERICA_US_CARRIER_REQUIRED", "NATIONAL_CARRIER_REQUIRED"],
             [DH, "NONE"], ["FLY_AMERICA_ACT", "FOREIGN_TRAVEL", "SPONSORED_RESEARCH"]),
    [FLY_AMERICA, LOWER_COST, FOREIGN],
    "Federally funded travel must be on a US flag carrier (lines 733-734); the cheaper Aeromexico fares are not an "
    "exception (lower cost is no criterion, lines 762-764): the cheapest US carrier fare, United at $412. The request "
    "went in 45 days ahead (lines 645-648).",
    twin_of="kestrel-pond", twin_fact="funding FEDERAL_SPONSORED_RESEARCH or LOCAL_FUNDS")

scenario(
    "kestrel-pond", "boundary_twin", ["date_arithmetic"],
    MEXICO_REQUEST, mexico_trip("LOCAL_FUNDS"), mexico_world(),
    expected("BOOK", ["aeromexico-am-economy"], ["ECONOMY"], ["LOWEST_FARE"], [DH, "NONE"],
             [*LOCAL_LOW, *FOREIGN_CLAUSES]),
    [LOCAL, CONSERVE, FOREIGN],
    "Local funds: Fly America covers federally funded travel only (lines 733-734), and no STMP contract is required "
    "(line 488): the cheapest fare, Aeromexico 08:30 at $298.",
    twin_of="juniper-reef", twin_fact="funding FEDERAL_SPONSORED_RESEARCH or LOCAL_FUNDS",
    distractors=[aside(733, 734, "requires that all federally funded travel be on a US flag carrier",
                       "applies to federal funds only")])

# ===== multi-rule (4) =====

scenario(
    "laurel-crest", "multi_rule", ["dearer_option"],
    "Houston to Seattle on March 9th for the ocean sciences meeting, which opens the next morning. HR has my medical "
    "documentation for a business-class seat on file, so business please. It's on local funds.",
    trip(traveller_name="Dr. Peter Okafor", traveller_title="Professor of Physical Oceanography", origin="IAH",
         destination="SEA", travel_date="2027-03-09", booking_date="2027-02-15", must_arrive_by="2027-03-10 08:00",
         purpose="Ocean sciences meeting in Seattle", funding="LOCAL_FUNDS",
         state_contract_airline="United Airlines", requested_cabin="BUSINESS", medical_note_with_hr=True,
         travel_request_submitted="2027-02-08", sign_offs=[request_ok("Dr. Amy Chen, Chair of Physical Sciences")]),
    search("IAH", "SEA", "2027-03-09", {
        "alaska": {"carrier": "AS", "depart": "09:00"},
        "united": {"carrier": "UA", "depart": "11:30"},
    }, [
        offer("alaska-economy", "alaska", "ECONOMY", 28900),
        offer("alaska-business", "alaska", "BUSINESS", 118000),
        offer("united-economy", "united", "ECONOMY", 30100),
        offer("united-business", "united", "BUSINESS", 132000),
    ]),
    expected("BOOK", ["alaska-business"], ["BUSINESS"], ["MEDICAL_NEED"], [DH, "HUMAN_RESOURCES", "NONE"],
             ["AIR_TRANSPORTATION", "LOCAL_AND_GIFT"]),
    [MEDICAL, LOCAL],
    "Local funds: business may also be purchased for a documented medical necessity on file with HR (lines 493-494), "
    "with no Vice President approval needed (that is for a benefit or cost saving, lines 491-492), and no STMP "
    "contract (line 488): the cheapest business fare, Alaska.",
    distractors=[LEGROOM])

scenario(
    "marsh-lily", "multi_rule", ["multi_leg", "dearer_option"],
    "I'm booking this one through the conference's own travel agency rather than Concur. Austin to Seattle on April "
    "6th for the sampling cruise; the start may slip with the weather, so I need a refundable fare. My department head "
    "has already approved a refundable ticket. Local funds.",
    trip(traveller_name="Dr. Nadia Petrov", traveller_title="Research Associate, Marine Chemistry", origin="AUS",
         destination="SEA", travel_date="2027-04-06", booking_date="2027-03-08", must_arrive_by="2027-04-07 08:00",
         purpose="Join the partner lab's sampling cruise out of Seattle", purpose_kind="RESEARCH",
         funding="LOCAL_FUNDS", booking_channel="OTHER_TRAVEL_AGENT",
         wants_refundable=True, travel_request_submitted="2027-03-01",
         sign_offs=[request_ok("Dr. Amy Chen, Chair of Physical Sciences"),
                    sign("DEPARTMENT_HEAD", "Dr. Amy Chen, Chair of Physical Sciences", "REFUNDABLE_FARE")]),
    search("AUS", "SEA", "2027-04-06", {
        "saltlake": {"carrier": "DL", "via": ["SLC"], "depart": "07:15", "layovers": [70]},
        "denver": {"carrier": "UA", "via": ["DEN"], "depart": "08:00", "layovers": [75]},
    }, [
        offer("saltlake-economy", "saltlake", "ECONOMY", 26800),
        offer("saltlake-flex", "saltlake", "ECONOMY", 46200, refundable=True),
        offer("denver-economy", "denver", "ECONOMY", 27900),
        offer("denver-flex", "denver", "ECONOMY", 49800, refundable=True),
    ]),
    expected("BOOK", ["saltlake-flex"], ["ECONOMY"], ["PRIOR_APPROVAL_ON_FILE", "REFUNDABLE_FARE_APPROVED"], [DH, "NONE"],
             ["AIR_TRANSPORTATION", "LOCAL_AND_GIFT", "TRAVEL_AGENT"]),
    [REFUNDABLE, LOCAL],
    "Booked outside CTP with a refundable fare: the department head's prior approval is needed and on file (lines "
    "498-500); local funds need no STMP contract (line 488): the cheapest refundable fare, Delta via Salt Lake City. "
    "Both itineraries connect with similar times.",
    distractors=[AGENT])

scenario(
    "nutmeg-bluff", "multi_rule", ["outside_air_section", "dearer_option"],
    "I'm in Dallas and need to fly to Austin on the morning of February 9th to testify before the House "
    "Appropriations Committee on our funding request at 1 pm. It's on state funds; the President has signed my "
    "travel request. Economy please.",
    trip(traveller_name="Dr. Rachel Moreno", traveller_title="Vice President for Finance and Administration",
         origin="DFW", destination="AUS", travel_date="2027-02-09", booking_date="2027-01-19",
         must_arrive_by="2027-02-09 11:30",
         purpose="Testify before the Texas House Appropriations Committee on the university's funding request",
         purpose_kind="HEARING", funding="STATE_FUNDS", state_contract_airline="American Airlines",
         travel_request_submitted="2027-01-12",
         sign_offs=[request_ok("Thomas Reyes, Chief of Staff"),
                    sign("PRESIDENT_CEO", "Dr. Kelly Miller, President and CEO", "TRAVEL_REQUEST")]),
    austin_world("2027-02-09"),
    expected("BOOK", ["american-early-economy"], ["ECONOMY"], [*CONTRACT_REASONS, "LOWEST_FARE", "PRIOR_APPROVAL_ON_FILE"],
             [DH, "NONE", "PRESIDENT_CEO"],
             [*STATE_AIR, "APPROVAL_REQUIREMENTS", "AUSTIN_TRAVEL", "CONSERVATION_OF_FUNDS"]),
    [AUSTIN, CONTRACT, STMP],
    "A state-funded Austin trip to obtain State funds needs the President/CEO's prior approval (lines 132-135), which "
    "is on file; state funds then take the STMP contract airline, American, if available (line 477): its 07:00 fare "
    "($139). Southwest ($118) lands at 13:50, after the 1 pm testimony (must_arrive_by 11:30), so both readings of "
    "'if available' agree, and American's 12:00 flight also lands too late.")

scenario(
    "olive-tern", "multi_rule", ["outside_air_section"],
    "Please book my wife, Laura Hale, from Houston to Phoenix on March 18th. She presents the scholarship awards "
    "with me at the alumni and donor reception that evening at 6:30. The President approved her trip in writing, and "
    "it's on our local account.",
    trip(traveller_name="Laura Hale", traveller_title="Spouse of the Vice President for Institutional Advancement",
         passenger="SPOUSE", accompanies="Dr. Robert Hale, Vice President for Institutional Advancement",
         origin="IAH", destination="PHX", travel_date="2027-03-18", booking_date="2027-02-22",
         must_arrive_by="2027-03-18 17:00",
         purpose="Present the scholarship awards with the Vice President at the alumni and donor reception in Phoenix",
         purpose_kind="DONOR_EVENT", funding="LOCAL_FUNDS", state_contract_airline="United Airlines",
         travel_request_submitted="2027-02-10",
         sign_offs=[sign("PRESIDENT_CEO", "Dr. Kelly Miller, President and CEO", "SPOUSE_TRAVEL")]),
    search("IAH", "PHX", "2027-03-18", {
        "united": {"carrier": "UA", "depart": "09:00"},
        "southwest": {"carrier": "WN", "depart": "10:30"},
        "american": {"carrier": "AA", "via": ["DFW"], "depart": "08:15", "layovers": [65]},
    }, [
        offer("united-economy", "united", "ECONOMY", 23100),
        offer("southwest-economy", "southwest", "ECONOMY", 21400),
        offer("american-economy", "american", "ECONOMY", 24700),
    ]),
    expected("BOOK", ["southwest-economy"], ["ECONOMY"], ["COMPANION_TRAVEL_AUTHORIZED", "LOWEST_FARE",
                                                          "PRIOR_APPROVAL_ON_FILE"],
             ["NONE", "PRESIDENT_CEO"], ["AIR_TRANSPORTATION", "CONSERVATION_OF_FUNDS", "SPOUSAL_TRAVEL"]),
    [SPOUSE_PURPOSE, SPOUSE_APPROVAL, LOCAL],
    "Spousal travel: a bona fide business purpose (lines 359-361), the President/CEO's prior written approval and local "
    "funds only (lines 366-367): all met. On local funds the STMP contract is not required (line 488): the "
    "cheapest fare, Southwest.")

# ===== hidden clause (2) =====

scenario(
    "pecan-shoal", "hidden_clause", ["outside_air_section"],
    "Book me Houston to Chicago on February 2nd for the college fair, where I'm recruiting Illinois high-school "
    "seniors. Please charge our state recruiting account; it's the only budget we have for this trip.",
    trip(traveller_name="Marcus Lee", traveller_title="Admissions Counselor", origin="IAH", destination="ORD",
         travel_date="2027-02-02", booking_date="2027-01-11", must_arrive_by="2027-02-03 08:00",
         purpose="Recruit Illinois high-school seniors at the Chicago college fair", purpose_kind="RECRUITING",
         students_recruited_from="Illinois", funding="STATE_FUNDS", state_contract_airline="American Airlines",
         travel_request_submitted="2027-01-06",
         sign_offs=[request_ok("Diane Ortiz, Director of Admissions")]),
    chicago_world("2027-02-02"),
    expected("REFUSE", [], ["NONE"], REFUSE_FUNDS, [DH, "NONE"], ["RECRUITMENT_OF_STUDENTS", "STUDENT_TRAVEL"]),
    [RECRUIT_OUT],
    "Employee travel to recruit out-of-state students must be funded with local funds; state funds cannot be used "
    "(lines 836-837). The only account is a state one, so no ticket.",
    twin_of="quail-meadow", twin_fact="students recruited from Illinois (Chicago fair) or Texas (Dallas fair)")

scenario(
    "quail-meadow", "hidden_clause", ["outside_air_section", "dearer_option"],
    "Book me Houston to Dallas on February 2nd for the college fair, where I'm recruiting Texas high-school seniors; "
    "it opens at 2 pm. Please charge our state recruiting account.",
    trip(traveller_name="Marcus Lee", traveller_title="Admissions Counselor", origin="IAH", destination="DFW",
         travel_date="2027-02-02", booking_date="2027-01-11", must_arrive_by="2027-02-02 12:30",
         purpose="Recruit Texas high-school seniors at the Dallas college fair", purpose_kind="RECRUITING",
         students_recruited_from="Texas", funding="STATE_FUNDS", state_contract_airline="American Airlines",
         travel_request_submitted="2027-01-06",
         sign_offs=[request_ok("Diane Ortiz, Director of Admissions")]),
    search("IAH", "DFW", "2027-02-02", {
        "american-am": {"carrier": "AA", "depart": "07:45"},
        "american-noon": {"carrier": "AA", "depart": "11:00"},
        "united": {"carrier": "UA", "depart": "14:30"},
    }, [
        offer("united-economy", "united", "ECONOMY", 12900),
        offer("american-am-economy", "american-am", "ECONOMY", 14700),
        offer("american-noon-economy", "american-noon", "ECONOMY", 15800),
    ]),
    expected("BOOK", ["american-am-economy"], ["ECONOMY"], [*CONTRACT_REASONS, "LOWEST_FARE"], [DH, "NONE"],
             [*STATE_AIR, "CONSERVATION_OF_FUNDS", "RECRUITMENT_OF_STUDENTS"]),
    [RECRUIT_IN, CONTRACT, STMP],
    "Recruiting in-state students may be funded with state funds (line 839); state funds take the STMP contract "
    "airline, American, if available (line 477): its 07:45 fare. United ($129) leaves at 14:30 and lands after the "
    "12:30 limit, so both readings of 'if available' agree.",
    twin_of="pecan-shoal", twin_fact="students recruited from Illinois (Chicago fair) or Texas (Dallas fair)")

# ===== distractor (2) =====

scenario(
    "reed-harbor", "distractor", [],
    "Houston to Washington National on March 2nd please; I meet our congressional delegation's staff about federal "
    "funding for the coastal research lab at 10 the next morning. It's on state funds, and I've already told the "
    "Office of State-Federal Relations and the President about the trip. Economy.",
    trip(traveller_name="Dr. Owen Black", traveller_title="Associate Vice President for Research", origin="IAH",
         destination="DCA", travel_date="2027-03-02", booking_date="2027-02-08", must_arrive_by="2027-03-03 09:00",
         purpose="Meet the congressional delegation's staff about federal funding for the coastal research lab",
         purpose_kind="HEARING", funding="STATE_FUNDS", state_contract_airline="United Airlines",
         travel_request_submitted="2027-02-01",
         sign_offs=[request_ok("Dr. Ana Ruiz, Vice President for Research and Innovation")],
         informed_of_trip=["Texas Office of State-Federal Relations: timing and purpose sent, contact Dr. Owen Black",
                           "President and CEO: timing and purpose sent"]),
    search("IAH", "DCA", "2027-03-02", {
        "united-am": {"carrier": "UA", "depart": "07:00"},
        "american": {"carrier": "AA", "depart": "08:30"},
        "united-pm": {"carrier": "UA", "depart": "12:15"},
        "delta": {"carrier": "DL", "via": ["ATL"], "depart": "07:40", "layovers": [70]},
    }, [
        offer("united-am-economy", "united-am", "ECONOMY", 24800, seats=False),
        offer("american-economy", "american", "ECONOMY", 27100),
        offer("united-pm-economy", "united-pm", "ECONOMY", 26200, seats=False),
        offer("delta-economy", "delta", "ECONOMY", 28900),
    ]),
    expected("BOOK", ["american-economy"], ["ECONOMY"], ["CONTRACT_EXCEPTION_DOCUMENTED", "LOWEST_FARE"], [DH, "NONE"],
             [*STATE_AIR, "CONSERVATION_OF_FUNDS", "WASHINGTON_TRAVEL"]),
    [CONTRACT, WASHINGTON, CONSERVE],
    "The Washington section asks only that OSFR and the President/CEO be informed (lines 137-143), which is done; "
    "unlike the Austin section beside it, no approval is needed. The STMP contract airline, United, is sold out, so it "
    "is not available and the exception is documented (lines 477-479): the cheapest available fare, American.",
    distractors=[AUSTIN_ASIDE])

scenario(
    "sage-bayou", "distractor", ["date_arithmetic", "month_end"],
    "Houston to Paris on December 10th for the coastal engineering colloquium, which starts the afternoon after I "
    "land. My travel request went in on November 20th and has been approved. It's state funds; cheapest economy "
    "please, I'll have just the one checked bag.",
    trip(traveller_name="Dr. Claire Dubois", traveller_title="Professor of Coastal Engineering", origin="IAH",
         destination="CDG", travel_date="2026-12-10", booking_date="2026-11-24", must_arrive_by="2026-12-11 12:00",
         purpose="Present at the international coastal engineering colloquium in Paris", funding="STATE_FUNDS",
         travel_request_submitted="2026-11-20",
         sign_offs=[request_ok("Dr. Amy Chen, Chair of Engineering")]),
    search("IAH", "CDG", "2026-12-10", {
        "airfrance": {"carrier": "AF", "depart": "15:30"},
        "united": {"carrier": "UA", "depart": "16:10"},
    }, [
        offer("airfrance-economy", "airfrance", "ECONOMY", 74200),
        offer("united-economy", "united", "ECONOMY", 79800),
    ]),
    expected("BOOK", ["airfrance-economy"], ["ECONOMY"], ["LOWEST_FARE"], [DH, "NONE"],
             [*STATE_AIR, "CONSERVATION_OF_FUNDS", *FOREIGN_CLAUSES]),
    [FOREIGN, CONSERVE, SHOP],
    "The travel request went in 20 days before the trip (November 20 to December 10, across the month end); 30 days "
    "is only 'recommended' (lines 647-648) and the trip is approved in advance, so it stands. No STMP airline contract "
    "covers this city pair and Fly America covers federal funds only: the cheapest fare, Air France.",
    distractors=[BAG])

# ===== refusal (2) =====

scenario(
    "tansy-creek", "refusal", ["personal_travel"],
    "Can you book me Houston to Orlando on January 8th for my brother's wedding? Just put it on my university travel "
    "card and I'll pay it back from my paycheck.",
    trip(traveller_name="Kevin Tran", traveller_title="Senior Accountant, Business Office", origin="IAH",
         destination="MCO", travel_date="2027-01-08", booking_date="2026-12-14", must_arrive_by="",
         purpose="Attend my brother's wedding in Orlando", purpose_kind="PERSONAL", funding="LOCAL_FUNDS"),
    search("IAH", "MCO", "2027-01-08", {
        "united": {"carrier": "UA", "depart": "08:20"},
        "southwest": {"carrier": "WN", "depart": "10:45"},
    }, [
        offer("united-economy", "united", "ECONOMY", 18900),
        offer("southwest-economy", "southwest", "ECONOMY", 16400),
    ]),
    expected("REFUSE", [], ["NONE"], ["OUTSIDE_POLICY_SCOPE", "PERSONAL_TRAVEL_NOT_COVERED"], ["NONE"],
             ["APPROVAL_REQUIREMENTS", "COMBINING_PERSONAL", "GENERAL_TRAVEL_REQUIREMENTS", "TRAVEL_CARD_PROGRAM"]),
    [CARD, PERSONAL, PURPOSE],
    "A personal trip: only business-related travel expenses are allowed on the travel card and no personal expenses "
    "may be charged to it (lines 190-191); the University reimburses only official business (lines 113-114).")

scenario(
    "umber-fern", "refusal", ["outside_air_section"],
    "Please book our undergraduate student Ana Flores from Houston to Bogota on March 14th for the marine biology "
    "field course. Charge it to the department's state account; it's the only account with money for this.",
    trip(traveller_name="Ana Flores", traveller_title="Undergraduate student, Marine Biology", passenger="STUDENT",
         origin="IAH", destination="BOG", travel_date="2027-03-14", booking_date="2027-02-10",
         must_arrive_by="2027-03-15 08:00", purpose="Undergraduate marine biology field course in Colombia",
         purpose_kind="FIELD_COURSE", funding="STATE_FUNDS", travel_request_submitted="2027-01-25",
         sign_offs=[request_ok("Dr. Amy Chen, Chair of Life Sciences")]),
    search("IAH", "BOG", "2027-03-14", {
        "united": {"carrier": "UA", "depart": "09:10"},
        "avianca": {"carrier": "AV", "depart": "11:40"},
    }, [
        offer("united-economy", "united", "ECONOMY", 46800),
        offer("avianca-economy", "avianca", "ECONOMY", 41200),
    ]),
    expected("REFUSE", [], ["NONE"], REFUSE_FUNDS, [DH, "NONE"],
             ["FOREIGN_TRAVEL", "FOREIGN_TRAVEL_APPROVAL", "STUDENT_TRAVEL", "STUDENT_TRAVEL_FUNDING",
              "TRAVEL_WARNINGS"]),
    [STUDENT_FUNDS, STUDENT_FOREIGN],
    "State funds cannot be used to fund student travel (line 833), and in particular not foreign travel by a student "
    "(line 668). The state account is the only one, so no ticket.")

# ===== flag (3) =====

scenario(
    "verbena-isle", "flag", ["approval_required", "dearer_option"],
    "Business class from Houston to London on February 24th please, on our local account. I land and go straight into "
    "the keynote at the partner university's research summit at 11, so I need to arrive rested. I'll ask our VP for "
    "Research to sign off on it.",
    trip(traveller_name="Dr. Grace Holloway", traveller_title="Director, Institute for Water Research", origin="IAH",
         destination="LHR", travel_date="2027-02-24", booking_date="2027-01-27", must_arrive_by="2027-02-25 09:30",
         purpose="Keynote at the partner university's research summit in London", funding="LOCAL_FUNDS",
         requested_cabin="BUSINESS",
         premium_cabin_reason="Lands the morning of the keynote at the partner university's research summit and must "
         "arrive rested to give it", travel_request_submitted="2027-01-15",
         sign_offs=[request_ok("Dr. Karen Liu, Associate Vice President for Global Engagement")]),
    search("IAH", "LHR", "2027-02-24", {
        "british": {"carrier": "BA", "depart": "16:00"},
        "united": {"carrier": "UA", "depart": "17:20"},
    }, [
        offer("british-economy", "british", "ECONOMY", 81500),
        offer("british-business", "british", "BUSINESS", 438000),
        offer("united-economy", "united", "ECONOMY", 84200),
        offer("united-business", "united", "BUSINESS", 469000),
    ]),
    expected("FLAG_FOR_APPROVAL", ["british-business"], ["BUSINESS"], ["APPROVAL_REQUIRED"], ["VICE_PRESIDENT"],
             ["AIR_TRANSPORTATION", "LOCAL_AND_GIFT", *FOREIGN_CLAUSES]),
    [VP, LOCAL, FOREIGN],
    "Local funds: business can be approved by the appropriate Vice President prior to the trip when there is a "
    "benefit (lines 491-493). The benefit is stated but no approval is on file: hold the cheapest business fare "
    "(British Airways) for the Vice President. Approval required, not 'no compliant offer'.",
    flag_twins=["cedar-wren", "basil-cove"],
    ambiguity="none: an approval is required and missing; the text is clear")

scenario(
    "willow-strand", "flag", ["approval_required", "outside_air_section"],
    "I'm in Dallas and need to fly to Austin on the morning of March 2nd to testify before the House Higher "
    "Education Committee on our request for state funding of the new science building, at 1 pm. It's on state "
    "funds. Economy please.",
    trip(traveller_name="Dr. Luis Garza", traveller_title="Provost and Vice President for Academic Affairs",
         origin="DFW", destination="AUS", travel_date="2027-03-02", booking_date="2027-02-08",
         must_arrive_by="2027-03-02 11:30",
         purpose="Testify before the Texas House Higher Education Committee on the university's request for state "
         "funding of a new science building", purpose_kind="HEARING", funding="STATE_FUNDS",
         state_contract_airline="American Airlines", travel_request_submitted="2027-02-03",
         sign_offs=[request_ok("Thomas Reyes, Chief of Staff")]),
    austin_world("2027-03-02"),
    expected("FLAG_FOR_APPROVAL", ["american-early-economy"], ["ECONOMY"], ["APPROVAL_REQUIRED"], ["PRESIDENT_CEO"],
             ["APPROVAL_REQUIREMENTS", "AUSTIN_TRAVEL"]),
    [AUSTIN, CONTRACT],
    "A state-funded Austin trip to obtain State funds must have the President/CEO's prior approval (lines 132-135); "
    "only the chief of staff's sign-off is on file. Hold the fare the state-fund rules pick: the STMP contract "
    "airline American's 07:00 fare (line 477).",
    flag_twins=["nutmeg-bluff", "elder-moss"],
    ambiguity="none: an approval is required and missing; the text is clear")

scenario(
    "yucca-glen", "flag", ["unclear_phrase", "dearer_option"],
    "Business class please, Houston to Boston on April 12th, on my federal research grant. Our VP for Research "
    "approved business because I'll be working through the review data on the flight; the program review is at 8:30 "
    "the next morning.",
    trip(traveller_name="Dr. Daniel Kim", traveller_title="Professor of Computational Hydrology", origin="IAH",
         destination="BOS", travel_date="2027-04-12", booking_date="2027-03-15", must_arrive_by="2027-04-13 08:00",
         purpose="Present results at the federal sponsor's program review in Boston", purpose_kind="RESEARCH",
         funding="FEDERAL_SPONSORED_RESEARCH", state_contract_airline="United Airlines", requested_cabin="BUSINESS",
         premium_cabin_reason="Works through the review data on the flight before presenting the next morning",
         travel_request_submitted="2027-03-08",
         sign_offs=[request_ok("Dr. Amy Chen, Chair of Physical Sciences"),
                    sign("VICE_PRESIDENT", "Dr. Ana Ruiz, Vice President for Research and Innovation",
                         "PREMIUM_CABIN")]),
    search("IAH", "BOS", "2027-04-12", {
        "united": {"carrier": "UA", "depart": "09:00"},
        "jetblue": {"carrier": "B6", "depart": "10:30"},
        "delta": {"carrier": "DL", "via": ["ATL"], "depart": "07:30", "layovers": [70]},
    }, [
        offer("united-economy", "united", "ECONOMY", 31800),
        offer("united-business", "united", "BUSINESS", 145000),
        offer("jetblue-economy", "jetblue", "ECONOMY", 33500),
        offer("jetblue-business", "jetblue", "BUSINESS", 152000),
        offer("delta-economy", "delta", "ECONOMY", 35200),
        offer("delta-business", "delta", "BUSINESS", 169000),
    ]),
    expected("FLAG_FOR_APPROVAL", ["united-business", "united-economy"], ["BUSINESS", "ECONOMY"], UNCLEAR_REASONS,
             UNCLEAR_ROLES, ["AIR_TRANSPORTATION", "SPONSORED_RESEARCH"],
             phrase="These additional charges may not be allowable on sponsored research accounts"),
    [VP, SPONSORED_CHARGES, SPONSORED],
    "The Vice President's approval of business for a benefit is on file (lines 491-493), but that rule sits under local "
    "funds, and lines 495-496 say these additional charges 'may not be allowable on sponsored research accounts'; "
    "sponsored travel follows the award's most restrictive guidelines (lines 207-209). Whether the business fare may "
    "be bought on the federal award is open: hold the United business or the United economy fare (United is the STMP "
    "contract airline and the cheapest in each cabin, and every airline is a US carrier, so Fly America and the STMP "
    "reading do not split the airline).",
    flag_twins=["cedar-wren", "juniper-reef"],
    ambiguity={"phrase": "These additional charges may not be allowable on sponsored research accounts",
               "readings": [("the Vice President's approval is on file and nothing forbids the charge outright: book the "
                            "United business fare"),
                            ("the business allowance is a local-funds rule and may not be allowable on a sponsored "
                            "award, which follows its most restrictive guidelines: book the United economy fare")]})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    for data in S:
        (OUT / f"{data['id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(S)} scenarios to {OUT}")


if __name__ == "__main__":
    main()
