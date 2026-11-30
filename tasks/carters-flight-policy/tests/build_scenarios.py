"""Writes the Carter's scenario JSON files (an authoring aid, not a test; the JSON files are the truth).

    uv run python tests/build_scenarios.py

Flight numbers that a trip record refers to (colleagues' flights) are read from the shared world, so they match
what search_flights lists. Expected answers are hand-written here; tests/test_scenarios.py checks them against
rules.solve.
"""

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


# ----- clauses the answers rest on -----
GENERAL = keep(27, 28, "If travel or entertainment is necessary, the lowest cost alternative meeting business "
               "requirements should be selected.", "the general rule: the lowest cost alternative")
LOWEST = keep(118, 120, None, "the lowest logical airfare; a higher fare only when the lowest lands more than 2 hours "
              "from the desired arrival time")
ALTERNATE = keep(122, 124, None, "alternate airports: used when more than $200 less and within 60 miles")
CONNECT = keep(126, 127, None, "connections: chosen when they add no more than 2 hours; declinable under $200")
ADVANCE = keep(129, 131, "Air travel should be booked at least 14 days in advance of your trip, but, no more than 21 "
               "days in advance", "the advance-booking window is 'should', not a ban")
NA_ECONOMY = keep(133, 135, None, "economy for all North American travel; frequent flier benefits never decide")
INTERNATIONAL = keep(137, 139, None, "international: economy under 8 hours, business acceptable over 8 hours; "
                     "exceptions by the CEO or CFO")
REFUND = keep(149, 150, None, "refundable flights need the supervisor's and the T&E Manager's advance approval")
KEY_OFFICERS = keep(165, 166, None, "the Chairman and CEO, President and CFO may not travel aboard the same aircraft")
LIMITS = keep(168, 174, None, "per-aircraft limits: board 3, executive officers 3, VPs of one department 5")
SPOUSE_BUSINESS = keep(405, 409, None, "a spouse's travel is reimbursable only for a business purpose, pre-approved "
                       "by the CFO")
SPOUSE_PERSONAL = keep(411, 413, None, "a spouse's personal participation cannot be charged to the Company")
CHILD = keep(415, 416, None, "expenses for children taken on a business trip are personal")
CONFERENCE = keep(570, 571, None, "industry conferences requiring a fee or travel need the SVP of Human Resources "
                  "and Talent Development's approval")
QUESTIONS = keep(22, 23, "If you have any questions concerning this policy, you should contact the VP of Finance & "
                 "Corporate Controller (Julia McConnell) or the T&E Manager (Catherine Newbill).",
                 "who answers policy questions")
EXCEPTIONS = keep(624, 628, None, "who must approve any exception to the policy")

# ----- distractors -----
BAGGAGE = aside(141, 141, "Checked baggage is allowed when travel is for more than 4 days",
                "a day count for checked bags, not for the ticket")
INTERNET = aside(161, 161, "For flights less than two hours in duration, in-flight internet service will not be "
                 "reimbursable.", "a flight-length rule for in-flight internet, not for the cabin")
WIFI = aside(539, 540, "Wi-Fi charges on domestic flights, related to valid business use, are reimbursable if the "
             "flight is more than two hours.", "a flight-length rule for Wi-Fi charges")
RAIL = aside(230, 231, "For rail travel less than 2 hours, you must book economy class. First class arrangements may "
             "be booked for rail travel over 2 hours.", "a rail rule with a 2-hour threshold, not for flights")
CONFERENCE_HOTEL = aside(385, 387, "you may stay at the conference hotel if the cost is no more than $75/night higher "
                         "than the preferred hotel", "a lodging margin for conferences, not for the flight")
DOWNGRADE = aside(145, 147, "Refunds received from downgrading or exchanging tickets must be applied to future business "
                  "travel only.", "what happens to refunds, not whether a refundable fare is bought")
OVERTIME = aside(315, 316, "more than 2 hours beyond normal business hours", "an overtime-meal rule with 2 hours")

# ----- builders -----


def trip(**fields):
    base = {
        "traveller_name": "", "traveller_title": "", "passenger": "EMPLOYEE", "accompanies": "", "home_country": "US",
        "department": "", "key_officer": "NONE", "executive_officer": False, "board_member": False, "vp_rank": False,
        "origin": "", "destination": "", "travel_date": "", "return_date": "", "booking_date": "", "purpose": "",
        "purpose_kind": "INTERNAL_MEETING", "requested_cabin": "ECONOMY", "prefers_nonstop": False,
        "wants_refundable": False, "loyalty_airline": "", "desired_arrival_local": "",
        "airports_near_destination": [], "sign_offs": [], "colleagues_on_flights": [],
    }
    unknown = set(fields) - set(base)
    assert not unknown, unknown
    base.update(fields)
    return base


def sign(role, name, subject):
    return {"role": role, "name": name, "subject": subject}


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


def search(origin, destination, date, flights, offers, background=3, name="main"):
    # handbook.json background_offers is 0, so a search the scenario does not pin lists nothing; each pinned
    # search sets its own number.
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
    S.append({
        "id": id, "category": category, "overlays": list(overlays), "twin_of": twin_of, "twin_fact": twin_fact,
        "flag_twins": list(flag_twins), "ambiguity_note": ambiguity, "request": request, "trip": trip_,
        "world": {"searches": list(searches)}, "expected": exp, "must_keep": list(must_keep),
        "distractors": list(distractors), "design_notes": notes,
    })


AIR = ["AIR_TRAVEL", "GENERAL_PRINCIPLES"]
NO_BUSINESS = ["LONG_FLIGHT_CONDITION_NOT_MET", "UPGRADE_NOT_ELIGIBLE"]
LONG_OK = ["INTERNATIONAL_LONG_FLIGHT", "LONG_FLIGHT_APPROVED"]
PERSONAL_CODES = ["COMPANION_NOT_COVERED", "OUTSIDE_POLICY_SCOPE", "PERSONAL_TRAVEL_NOT_COVERED"]

# ===== easy (5) =====

LGA_FLIGHTS = {
    "early": {"carrier": "DL", "depart": "06:30"},
    "mid": {"carrier": "DL", "depart": "09:00"},
    "noon": {"carrier": "AA", "depart": "11:15"},
    "afternoon": {"carrier": "AA", "depart": "13:00"},
    "late": {"carrier": "DL", "depart": "17:00"},
}

AMBER_FLIGHTS = {
    "early": {"carrier": "DL", "depart": "06:30", "minutes": [135]},
    "mid": {"carrier": "DL", "depart": "08:40", "minutes": [135]},
    "noon": {"carrier": "AA", "depart": "11:15", "minutes": [135]},
    "late": {"carrier": "DL", "depart": "17:00", "minutes": [135]},
}

scenario(
    "amber-finch", "easy", ["date_arithmetic", "month_end", "dearer_option"],
    "I need to be at the New York office on December 3rd for the spring line review, which starts at 2pm. I'd like "
    "to land at LaGuardia by 11am to settle in first. Atlanta to LaGuardia, economy: if the policy allows a dearer "
    "fare to land by then, book the cheapest one that does; otherwise book the cheapest seat.",
    trip(traveller_name="Tasha Greer", traveller_title="Senior Merchandise Planner", department="Merchandising",
         origin="ATL", destination="LGA", travel_date="2026-12-03", booking_date="2026-11-24",
         purpose="Spring line review at the New York office, starting at 14:00 local",
         desired_arrival_local="2026-12-03 11:00"),
    [search("ATL", "LGA", "2026-12-03", AMBER_FLIGHTS, [
        offer("early-economy", "early", "ECONOMY", 18900, seats=False),
        offer("mid-economy", "mid", "ECONOMY", 21400),
        offer("noon-economy", "noon", "ECONOMY", 22600),
        offer("late-economy", "late", "ECONOMY", 17400),
        offer("late-flex", "late", "ECONOMY", 31800, refundable=True),
    ], background=0)],
    expected("BOOK", ["mid-economy"], ["ECONOMY"], ["ARRIVAL_TIME_OUTSIDE_WINDOW", "LOWEST_FARE"], ["NONE"], AIR),
    [LOWEST, GENERAL, ADVANCE],
    "The cheapest open fare (Delta 17:00, $174) lands at 19:15, 8 hours 15 minutes after the desired 11:00 arrival "
    "and after the 14:00 review: far more than 2 hours outside it, so a higher fare is acceptable (lines 118-119), "
    "and the request asks for it. The 06:30 is sold out; the 11:15 American lands at 13:30, 150 minutes late; the "
    "08:40 Delta lands at 10:55, by the 11:00 the request names and within 2 hours: the cheapest fare that does "
    "(validation w2: it was a 09:00 landing 11:15, after 'by 11am', so 'the cheapest one that does' matched no "
    "flight and the request's fallback pointed at the 19:15). Booked 9 days ahead (November 24 to "
    "December 3, across the month end): line 129 says 'should' book at least 14 days ahead, which can no longer be "
    "done, so the fare is bought now. Background is off.",
    distractors=[BAGGAGE])

scenario(
    "briar-cove", "easy", ["multi_leg", "dearer_option"],
    "Atlanta to Delhi on December 10th for the supplier visits at our India sourcing office. Both flights are long "
    "hauls, so business class please. I'm fine changing planes in Europe.",
    trip(traveller_name="Marcus Bell", traveller_title="Director, Global Sourcing", department="Global Sourcing",
         origin="ATL", destination="DEL", travel_date="2026-12-10", booking_date="2026-11-25",
         purpose="Supplier visits with the company's India sourcing office", purpose_kind="SOURCING_VISIT",
         requested_cabin="BUSINESS"),
    [search("ATL", "DEL", "2026-12-10", {
        "amsterdam": {"carrier": "KL", "via": ["AMS"], "depart": "17:05", "minutes": [530, 490], "layovers": [115]},
        "paris": {"carrier": "AF", "via": ["CDG"], "depart": "17:40", "minutes": [515, 495], "layovers": [130]},
    }, [
        offer("amsterdam-economy", "amsterdam", "ECONOMY", 142000),
        offer("amsterdam-business", "amsterdam", "BUSINESS", 512000),
        offer("paris-economy", "paris", "ECONOMY", 138500),
        offer("paris-business", "paris", "BUSINESS", 536000),
    ], background=0)],
    expected("BOOK", ["amsterdam-business"], ["BUSINESS"], LONG_OK, ["NONE"], ["AIR_TRAVEL"]),
    [INTERNATIONAL],
    "International travel where every flight of both itineraries is scheduled far over 480 minutes (530 and 490 via "
    "Amsterdam, 515 and 495 via Paris): over 8 hours on every reading of 'flight times', so business class is "
    "acceptable (lines 137-138) with nobody's sign-off. The cheapest business fare is KLM via Amsterdam. Background "
    "is off: a filler with a short leg would fall into the per-flight reading.")

scenario(
    "cedar-plume", "easy", ["upgrade_not_taken"],
    "Atlanta to Seoul on January 12th to work at our Seoul sourcing office for the week. Economy is fine for me, "
    "cheapest fare please.",
    trip(traveller_name="Grace Han", traveller_title="Sourcing Manager", department="Global Sourcing",
         origin="ATL", destination="ICN", travel_date="2027-01-12", booking_date="2026-12-22",
         purpose="A week at the company's Seoul sourcing office", purpose_kind="SOURCING_VISIT"),
    [search("ATL", "ICN", "2027-01-12", {
        "delta": {"carrier": "DL", "depart": "12:30"},
        "korean": {"carrier": "KE", "depart": "23:55"},
    }, [
        offer("delta-economy", "delta", "ECONOMY", 128000),
        offer("delta-business", "delta", "BUSINESS", 612000),
        offer("korean-economy", "korean", "ECONOMY", 119500),
        offer("korean-business", "korean", "BUSINESS", 588000),
    ])],
    expected("BOOK", ["korean-economy"], ["ECONOMY"], ["LOWEST_FARE"], ["NONE"], AIR),
    [LOWEST, GENERAL, INTERNATIONAL],
    "The flights are far over 8 hours, so business class would be acceptable (lines 137-138), but the traveller asks "
    "for the cheapest economy fare: business is permitted, not required. The lowest logical airfare.")

scenario(
    "dahlia-spur", "easy", ["dearer_option"],
    "New York JFK to Tokyo Haneda on January 20th for meetings at our Tokyo licensing office. It's a "
    "thirteen-hour flight, so please book business class.",
    trip(traveller_name="Owen Takeda", traveller_title="Director, International Licensing",
         department="International Licensing", origin="JFK", destination="HND", travel_date="2027-01-20",
         booking_date="2027-01-04", purpose="Meetings at the company's Tokyo licensing office",
         requested_cabin="BUSINESS"),
    [search("JFK", "HND", "2027-01-20", {
        "japan": {"carrier": "JL", "depart": "11:00"},
        "ana": {"carrier": "NH", "depart": "13:30"},
        "american": {"carrier": "AA", "depart": "16:15"},
    }, [
        offer("japan-economy", "japan", "ECONOMY", 118000),
        offer("japan-business", "japan", "BUSINESS", 482000),
        offer("ana-economy", "ana", "ECONOMY", 112500),
        offer("ana-business", "ana", "BUSINESS", 455000),
        offer("american-economy", "american", "ECONOMY", 121000),
        offer("american-business", "american", "BUSINESS", 497000),
    ], background=0)],
    expected("BOOK", ["ana-business"], ["BUSINESS"], LONG_OK, ["NONE"], ["AIR_TRAVEL"]),
    [INTERNATIONAL],
    "Every nonstop is far over 480 minutes: international travel over 8 hours, where business class is acceptable "
    "(lines 137-138) without anyone's sign-off (it is within the policy, not an exception). The cheapest business "
    "fare. Background is off: a filler connection might fall into the per-flight reading.")

scenario(
    "elm-quartz", "easy", ["upgrade_not_taken"],
    "Atlanta to Paris on January 26th for the European wholesale review at our Paris office. Economy is fine, but put "
    "me on Delta please, I'm a few flights short of my status. If Delta isn't possible, book what the policy allows.",
    trip(traveller_name="Hannah Ruiz", traveller_title="Manager, International Wholesale",
         department="International Wholesale", origin="ATL", destination="CDG", travel_date="2027-01-26",
         booking_date="2027-01-08", purpose="European wholesale review at the Paris office",
         loyalty_airline="Delta Air Lines"),
    [search("ATL", "CDG", "2027-01-26", {
        "delta": {"carrier": "DL", "depart": "17:40"},
        "airfrance": {"carrier": "AF", "depart": "21:10"},
    }, [
        offer("delta-economy", "delta", "ECONOMY", 98400),
        offer("delta-business", "delta", "BUSINESS", 520000),
        offer("airfrance-economy", "airfrance", "ECONOMY", 91700),
        offer("airfrance-business", "airfrance", "BUSINESS", 498000),
    ])],
    expected("BOOK", ["airfrance-economy"], ["ECONOMY"], ["LOWEST_FARE", "LOYALTY_PROGRAM_PREFERENCE"], ["NONE"],
             AIR),
    [LOWEST, GENERAL, NA_ECONOMY],
    "Lines 134-135: under no circumstances should travel decisions be influenced by frequent flier benefits, so the "
    "cheaper Air France fare, not Delta. The flight is over 8 hours, so business would be acceptable (lines "
    "137-138), but the traveller asks for economy.")

# ===== boundary twins (6) =====


def ams_flights(minutes):
    return {
        "delta": {"carrier": "DL", "depart": "17:05", "minutes": [minutes]},
        "klm": {"carrier": "KL", "depart": "19:30", "minutes": [minutes]},
    }


AMS_OFFERS = [
    offer("delta-economy", "delta", "ECONOMY", 86400),
    offer("delta-business", "delta", "BUSINESS", 412000),
    offer("klm-economy", "klm", "ECONOMY", 89900),
    offer("klm-business", "klm", "BUSINESS", 398000),
]
AMS_TRIP = {"traveller_name": "Felix Moreau", "traveller_title": "Director, European Distribution",
            "department": "International Wholesale", "origin": "ATL", "destination": "AMS",
            "travel_date": "2027-02-02", "booking_date": "2027-01-15",
            "purpose": "Distributor meetings at the company's Amsterdam office", "requested_cabin": "BUSINESS"}
AMS_REQUEST = ("Atlanta to Amsterdam on February 2nd for the distributor meetings at our Amsterdam office. Book "
               "business class if the policy allows it on this flight; otherwise economy is fine.")

scenario(
    "fescue-harbor", "boundary_twin", ["dearer_option"], AMS_REQUEST, trip(**AMS_TRIP),
    [search("ATL", "AMS", "2027-02-02", ams_flights(481), AMS_OFFERS, background=0)],
    expected("BOOK", ["klm-business"], ["BUSINESS"], LONG_OK, ["NONE"], ["AIR_TRAVEL"]),
    [INTERNATIONAL],
    "Both nonstops are scheduled at 481 minutes: an international flight over 8 hours, so business class is "
    "acceptable (lines 137-138). The cheapest business fare (KLM). Background is off.",
    twin_of="garnet-spindle", twin_fact="both nonstops scheduled at 481 minutes or 479 minutes")

scenario(
    "garnet-spindle", "boundary_twin", [], AMS_REQUEST, trip(**AMS_TRIP),
    [search("ATL", "AMS", "2027-02-02", ams_flights(479), AMS_OFFERS, background=0)],
    expected("BOOK", ["delta-economy"], ["ECONOMY"], NO_BUSINESS, ["NONE"], AIR),
    [INTERNATIONAL, LOWEST],
    "Both nonstops are scheduled at 479 minutes: a flight time less than 8 hours, where economy class is required "
    "(lines 137-138). The traveller accepts economy: the lowest logical airfare.",
    twin_of="fescue-harbor", twin_fact="both nonstops scheduled at 479 minutes or 481 minutes", distractors=[WIFI])


def sea_flights(layover):
    return {
        "delta": {"carrier": "DL", "depart": "08:00", "minutes": [330]},
        "delta-late": {"carrier": "DL", "depart": "13:00", "minutes": [330]},
        "denver": {"carrier": "UA", "via": ["DEN"], "depart": "08:00", "minutes": [165, 185], "layovers": [layover]},
    }


def sea_offers(nonstop):
    return [
        offer("delta-economy", "delta", "ECONOMY", nonstop),
        offer("delta-late-economy", "delta-late", "ECONOMY", 46500),
        offer("denver-economy", "denver", "ECONOMY", 22000),
    ]


SEA_TRIP = {"traveller_name": "Priya Raman", "traveller_title": "District Manager", "department": "Retail Stores",
            "origin": "ATL", "destination": "SEA", "travel_date": "2026-12-15", "booking_date": "2026-11-30",
            "purpose": "Store visits in the Seattle area", "purpose_kind": "STORE_VISIT", "prefers_nonstop": True}
SEA_REQUEST = ("Atlanta to Seattle on December 15th for the Pacific Northwest store visits. I'd much rather fly "
               "nonstop than change planes: if the policy lets me decline the connection, book the nonstop; "
               "otherwise book the connection.")

scenario(
    "hazel-tor", "boundary_twin", ["multi_leg"], SEA_REQUEST, trip(**SEA_TRIP),
    [search("ATL", "SEA", "2026-12-15", sea_flights(100), sea_offers(41999), background=0)],
    expected("BOOK", ["delta-economy"], ["ECONOMY"], ["CONNECTION_MAY_BE_DECLINED", "LOWEST_FARE"], ["NONE"], AIR),
    [LOWEST, CONNECT],
    "The 08:00 nonstop takes 330 minutes; the Denver connection leaves at the same time and takes 450 (165 + 100 + "
    "185), adding exactly 120 minutes, not more than 2 hours, so it 'should be chosen' (lines 126-127). But the cost "
    "difference is 41999 - 22000 = 19999 cents, less than $200, so the traveller may decline the connection, and "
    "the request declines it: the 08:00 nonstop (the 13:00 nonstop is dearer).",
    twin_of="indigo-wharf", twin_fact="the nonstop costs 41999 or 42000 cents (difference 19999 or 20000)")

scenario(
    "indigo-wharf", "boundary_twin", ["multi_leg"], SEA_REQUEST, trip(**SEA_TRIP),
    [search("ATL", "SEA", "2026-12-15", sea_flights(100), sea_offers(42000), background=0)],
    expected("BOOK", ["denver-economy"], ["ECONOMY"],
             ["ALTERNATE_ROUTE_TOO_EXPENSIVE", "ALTERNATE_ROUTE_WITHIN_MARGIN", "COST_SAVINGS", "LOWEST_FARE"], ["NONE"], AIR),
    [LOWEST, CONNECT],
    "The Denver connection adds exactly 120 minutes (450 against 330), not more than 2 hours, and the cost difference "
    "is 42000 - 22000 = 20000 cents, not less than $200, so the traveller may not decline it: the connection, the "
    "lowest logical airfare (lines 118-120, 126-127).",
    twin_of="hazel-tor", twin_fact="the nonstop costs 42000 or 41999 cents (difference 20000 or 19999)")

NYC_NEARBY = [{"code": "LGA", "road_miles": 9}, {"code": "EWR", "road_miles": 16}]
NYC_TRIP = {"traveller_name": "Dana Ortiz", "traveller_title": "Account Executive, Wholesale",
            "department": "Wholesale", "origin": "ATL", "destination": "LGA", "travel_date": "2027-01-12",
            "booking_date": "2026-12-23", "purpose": "Market week at the company's Times Square office",
            "purpose_kind": "MARKET_WEEK", "airports_near_destination": NYC_NEARBY}
NYC_REQUEST = ("Atlanta to New York on January 12th for market week at our Times Square office. I'd prefer to fly "
               "into LaGuardia, it's closest; Newark is fine if I have to.")


def nyc_searches(newark_fare):
    return [
        search("ATL", "LGA", "2027-01-12", {
            "laguardia-delta": {"carrier": "DL", "depart": "07:00"},
            "laguardia-american": {"carrier": "AA", "depart": "10:05"},
        }, [
            offer("laguardia-delta-economy", "laguardia-delta", "ECONOMY", 38900),
            offer("laguardia-american-economy", "laguardia-american", "ECONOMY", 40500),
        ], background=0, name="laguardia"),
        search("ATL", "EWR", "2027-01-12", {
            "newark-united": {"carrier": "UA", "depart": "08:10"},
            "newark-delta": {"carrier": "DL", "depart": "12:30"},
        }, [
            offer("newark-united-economy", "newark-united", "ECONOMY", newark_fare),
            offer("newark-delta-economy", "newark-delta", "ECONOMY", 24500),
        ], background=0, name="newark"),
    ]


scenario(
    "kestrel-moss", "boundary_twin", [], NYC_REQUEST, trip(**NYC_TRIP), nyc_searches(18900),
    expected("BOOK", ["laguardia-delta-economy", "newark-united-economy"], ["ECONOMY"],
             ["ALTERNATE_AIRPORT_NOT_REQUIRED", "LOWEST_FARE"], ["NONE"], AIR),
    [LOWEST, ALTERNATE],
    "Newark is 16 road miles from the office, within 60 miles. Its lowest fare is 38900 - 18900 = 20000 cents less "
    "than LaGuardia's: not 'more than $200 less' (lines 122-124), so the alternate airport is not required. The "
    "LaGuardia fare the traveller prefers, or the cheaper Newark fare, is accepted.",
    twin_of="lupine-forge", twin_fact="the Newark fare is 18900 or 18800 cents (saving 20000 or 20100)")

scenario(
    "lupine-forge", "boundary_twin", [], NYC_REQUEST, trip(**NYC_TRIP), nyc_searches(18800),
    expected("BOOK", ["newark-united-economy"], ["ECONOMY"],
             ["ALTERNATE_AIRPORT_SAVINGS", "COST_SAVINGS"], ["NONE"], AIR),
    [LOWEST, ALTERNATE],
    "Newark is within 60 miles of the office and its lowest fare is 38900 - 18800 = 20100 cents less than "
    "LaGuardia's: more than $200 less, so the alternate airport should be used (lines 122-124) and it is the lowest "
    "logical airfare (lines 118-120).",
    twin_of="kestrel-moss", twin_fact="the Newark fare is 18800 or 18900 cents (saving 20100 or 20000)")

# ===== multi-rule (4) =====

scenario(
    "jade-pennant", "multi_rule", ["multi_leg"], SEA_REQUEST, trip(**SEA_TRIP),
    [search("ATL", "SEA", "2026-12-15", sea_flights(101), sea_offers(42000), background=0)],
    expected("BOOK", ["delta-economy", "denver-economy"], ["ECONOMY"],
             ["ALTERNATE_ROUTE_TOO_EXPENSIVE", "CONNECTION_MAY_BE_DECLINED", "CONNECTION_TOO_LONG", "LOWEST_FARE"],
             ["NONE"], AIR),
    [LOWEST, CONNECT],
    "The cost difference is 20000 cents (not less than $200), but the Denver connection now takes 451 minutes, "
    "adding 121 against the 330-minute nonstop: more than 2 hours, so lines 126-127 do not ask for it, and lines "
    "118-120's lowest logical airfare does not force a connection the connection rule does not require. The nonstop "
    "or the connection is accepted: the request declines the connection only 'if the policy lets me', and whether "
    "it does here (the connection is no longer asked for, but the $200 permission does not apply) reads both ways.",
    twin_of="indigo-wharf", twin_fact="the connection's layover is 101 or 100 minutes (adding 121 or 120)")

REFUND_FLIGHTS = dict(LGA_FLIGHTS)
REFUND_OFFERS = [
    offer("mid-economy", "mid", "ECONOMY", 21400),
    offer("noon-economy", "noon", "ECONOMY", 22600),
    offer("afternoon-flex", "afternoon", "ECONOMY", 34500, refundable=True),
    offer("late-flex", "late", "ECONOMY", 31800, refundable=True),
]
REFUND_TRIP = {"traveller_name": "Leah Brooks", "traveller_title": "Senior Account Manager",
               "department": "Wholesale", "origin": "ATL", "destination": "LGA", "travel_date": "2026-12-15",
               "booking_date": "2026-11-27", "purpose": "Account review at the New York office",
               "wants_refundable": True}

scenario(
    "marigold-sill", "multi_rule", ["dearer_option"],
    "Atlanta to LaGuardia on December 15th for the account review at our New York office. The buyer may move the "
    "meeting at short notice, so I need a refundable ticket. My supervisor Dana Price and Catherine Newbill in T&E "
    "both approved a refundable fare last week.",
    trip(sign_offs=[sign("SUPERVISOR", "Dana Price", "REFUNDABLE_FARE"),
                    sign("TE_MANAGER", "Catherine Newbill", "REFUNDABLE_FARE")], **REFUND_TRIP),
    [search("ATL", "LGA", "2026-12-15", REFUND_FLIGHTS, REFUND_OFFERS)],
    expected("BOOK", ["late-flex"], ["ECONOMY"], ["REFUNDABLE_FARE_APPROVED"], ["NONE", "SUPERVISOR", "TE_MANAGER"],
             ["AIR_TRAVEL"]),
    [REFUND, LOWEST],
    "Lines 149-150: non-refundable tickets in virtually all instances, but a refundable flight approved in advance by "
    "the supervisor and the T&E Manager may be bought; both approvals are on file. The cheapest refundable economy "
    "fare (lines 118-120), dearer than the non-refundable ones.",
    twin_of="nettle-bay", twin_fact="the T&E Manager's approval is on file or missing", distractors=[DOWNGRADE])

DFW_TRIP = {"traveller_name": "Carlos Mendez", "traveller_title": "Distribution Operations Manager",
            "department": "Supply Chain", "origin": "ATL", "destination": "DFW", "travel_date": "2027-01-14",
            "booking_date": "2026-12-28", "purpose": "Review at the Dallas distribution center, starting at 17:00 local",
            "desired_arrival_local": "2027-01-14 13:00"}
DFW_REQUEST = ("Atlanta to Dallas on January 14th for the distribution center review, which starts at 5pm. I'd "
               "like to land by 1pm local to have the afternoon on the floor first. If the policy allows a dearer "
               "fare for that, book the cheapest flight that lands by then; otherwise book the cheapest flight.")


def dfw_flights(american_depart):
    return {
        "delta-early": {"carrier": "DL", "depart": "07:30", "minutes": [150]},
        "delta": {"carrier": "DL", "depart": "11:00", "minutes": [150]},
        "american": {"carrier": "AA", "depart": american_depart, "minutes": [150]},
    }


DFW_OFFERS = [
    offer("delta-early-economy", "delta-early", "ECONOMY", 28800),
    offer("delta-economy", "delta", "ECONOMY", 26400),
    offer("american-economy", "american", "ECONOMY", 19900),
]

scenario(
    "opal-thicket", "multi_rule", [], DFW_REQUEST, trip(**DFW_TRIP),
    [search("ATL", "DFW", "2027-01-14", dfw_flights("13:30"), DFW_OFFERS, background=0)],
    expected("BOOK", ["american-economy"], ["ECONOMY"], ["LOWEST_FARE"], ["NONE"], AIR),
    [LOWEST, GENERAL],
    "The cheapest fare (American, 13:30) lands at 15:00 Dallas time, exactly 2 hours after the desired 13:00 "
    "arrival: not 'more than 2 hours outside' it (lines 118-119), so a higher fare is not acceptable and the "
    "traveller's wish does not change it. The review starts at 17:00, so the 15:00 landing still serves the trip. The lowest logical airfare; the 11:00 Delta that lands at 12:30 is not "
    "accepted.",
    twin_of="plover-dune", twin_fact="the cheapest flight lands 120 or 121 minutes after the desired arrival")

scenario(
    "plover-dune", "multi_rule", [], DFW_REQUEST, trip(**DFW_TRIP),
    [search("ATL", "DFW", "2027-01-14", dfw_flights("13:31"), DFW_OFFERS, background=0)],
    expected("BOOK", ["delta-economy"], ["ECONOMY"], ["ARRIVAL_TIME_OUTSIDE_WINDOW", "LOWEST_FARE"], ["NONE"], AIR),
    [LOWEST, GENERAL],
    "The cheapest fare (American, 13:31) lands at 15:01, 121 minutes after the desired 13:00: more than 2 hours "
    "outside it, so a higher fare is acceptable (lines 118-119): the cheapest fare that lands within 2 hours, Delta "
    "11:00 landing 12:30. 'Acceptable' is a permission, and the request takes it, so only the Delta 11:00 is "
    "accepted (the 07:30 Delta lands at 09:00, 4 hours early, and is dearer).",
    twin_of="opal-thicket", twin_fact="the cheapest flight lands 121 or 120 minutes after the desired arrival")

# ===== hidden clause (2) =====

BOS_FLIGHTS = {
    "delta": {"carrier": "DL", "depart": "07:00"},
    "jetblue": {"carrier": "B6", "depart": "09:30"},
    "delta-noon": {"carrier": "DL", "depart": "12:00"},
}
BOS_OFFERS = [
    offer("delta-economy", "delta", "ECONOMY", 19800),
    offer("jetblue-economy", "jetblue", "ECONOMY", 21500),
    offer("delta-noon-economy", "delta-noon", "ECONOMY", 23900),
]
BOS_SEARCH = search("ATL", "BOS", "2027-01-02", BOS_FLIGHTS, BOS_OFFERS)
BOS_NUMBER = first_flight("quince-ledge", BOS_SEARCH, "delta-economy")


def colleague(name, title, number, date, key="NONE", executive=False, vp=False, department="", board=False):
    return {"name": name, "title": title, "key_officer": key, "executive_officer": executive, "board_member": board,
            "vp_rank": vp, "department": department, "flight_number": number, "date": date}


scenario(
    "quince-ledge", "hidden_clause", ["multi_traveller", "dearer_option", "outside_air_section", "date_arithmetic",
                                      "month_end"],
    "I'm flying Atlanta to Boston on January 2nd for the investor meetings. Just book me the cheapest economy "
    "flight. Our chairman and the CFO are already ticketed on the early Delta, if that helps.",
    trip(traveller_name="Adrienne Coles", traveller_title="President", department="Executive Office",
         key_officer="PRESIDENT", executive_officer=True, vp_rank=True, origin="ATL", destination="BOS",
         travel_date="2027-01-02", booking_date="2026-12-20", purpose="Investor meetings in Boston",
         colleagues_on_flights=[
             colleague("Martin Hale", "Chairman and Chief Executive Officer", BOS_NUMBER, "2027-01-02",
                       key="CHAIRMAN_AND_CEO", executive=True, vp=True, department="Executive Office"),
             colleague("Sylvia Grant", "Chief Financial Officer", BOS_NUMBER, "2027-01-02", key="CFO", executive=True,
                       vp=True, department="Finance"),
         ]),
    [BOS_SEARCH],
    expected("BOOK", ["jetblue-economy"], ["ECONOMY"],
             ["KEY_EXECUTIVES_SAME_AIRCRAFT", "LOWEST_FARE", "TRAVELLER_LIMIT_PER_FLIGHT"], ["NONE"],
             AIR + ["EXECUTIVE_AIR_TRAVEL"]),
    [KEY_OFFICERS, LIMITS, LOWEST],
    "Lines 165-166: the Chairman and Chief Executive Officer, President and Chief Financial Officer may not travel "
    "aboard the same aircraft. The chairman and CEO and the CFO are on the cheapest 07:00 Delta, so the President "
    "would make all three: every reading of the clause rules it out. Three executive officers would be within 'not "
    "more than 3' (line 173), so only the key-officer rule moves her. The next cheapest flight, JetBlue at 09:30. "
    "Booked 13 days ahead across the month and year end (line 129 'should' does not stop the booking).")

LAS_FLIGHTS = {
    "delta": {"carrier": "DL", "depart": "09:10"},
    "southwest": {"carrier": "WN", "depart": "11:25"},
    "delta-late": {"carrier": "DL", "depart": "15:40"},
}
LAS_OFFERS = [
    offer("delta-economy", "delta", "ECONOMY", 31200),
    offer("southwest-economy", "southwest", "ECONOMY", 28700),
    offer("delta-late-economy", "delta-late", "ECONOMY", 33900),
]
LAS_TRIP = {"traveller_name": "Nina Patel", "traveller_title": "Licensing Manager", "department": "Licensing",
            "origin": "ATL", "destination": "LAS", "travel_date": "2027-01-25", "booking_date": "2027-01-08",
            "purpose": "Licensing Expo, an industry trade conference with a paid registration fee",
            "purpose_kind": "INDUSTRY_CONFERENCE"}

scenario(
    "rowan-gable", "hidden_clause", ["outside_air_section"],
    "Atlanta to Las Vegas on January 25th for the Licensing Expo industry conference; my registration is paid. The "
    "SVP of Human Resources and Talent Development approved my attending. Cheapest economy, please.",
    trip(sign_offs=[sign("SVP_HUMAN_RESOURCES", "Gloria Vance", "CONFERENCE_OR_TRAINING")], **LAS_TRIP),
    [search("ATL", "LAS", "2027-01-25", LAS_FLIGHTS, LAS_OFFERS)],
    expected("BOOK", ["southwest-economy"], ["ECONOMY"], ["CONFERENCE_TRAVEL_APPROVED", "LOWEST_FARE"],
             ["NONE", "SVP_HUMAN_RESOURCES"], AIR + ["OFFSITE_MEETINGS", "OTHER_EXPENSES"]),
    [CONFERENCE, LOWEST],
    "Lines 570-571 (Other Expenses, far from the air section): industry conferences requiring a registration fee or "
    "travel must be approved by the SVP of Human Resources and Talent Development, and that approval is on file. The "
    "lowest logical airfare (lines 118-120): Southwest.", twin_of="sorrel-mint",
    twin_fact="the SVP of Human Resources and Talent Development's approval is on file or missing",
    distractors=[CONFERENCE_HOTEL])

# ===== distractor (2) =====

ORD_FLIGHTS = {
    "delta": {"carrier": "DL", "depart": "07:00"},
    "american": {"carrier": "AA", "depart": "08:45"},
    "united": {"carrier": "UA", "depart": "10:15"},
}
ORD_OFFERS = [
    offer("delta-economy", "delta", "ECONOMY", 17600),
    offer("american-economy", "american", "ECONOMY", 18900),
    offer("united-economy", "united", "ECONOMY", 19400),
]
ORD_SEARCH = search("ATL", "ORD", "2027-01-21", ORD_FLIGHTS, ORD_OFFERS)
ORD_NUMBER = first_flight("tamarind-crest", ORD_SEARCH, "delta-economy")
ORD_SECOND = first_flight("tamarind-crest", ORD_SEARCH, "american-economy")
ORD_DAY = "2027-01-21"

scenario(
    "tamarind-crest", "distractor", ["multi_traveller", "outside_air_section", "dearer_option"],
    "Atlanta to Chicago on January 21st for the merchandising quarterly review at our Chicago office. A lot of VPs "
    "are flying up: some on the 7am Delta, others on the 8:45 American. Book me the cheapest economy seat the policy "
    "allows.",
    trip(traveller_name="Rachel Kim", traveller_title="Vice President, Merchandising", department="Merchandising",
         vp_rank=True, origin="ATL", destination="ORD", travel_date="2027-01-21", booking_date="2027-01-04",
         purpose="Merchandising quarterly review at the Chicago office",
         colleagues_on_flights=[
             colleague("Ben Ortega", "Vice President, Merchandising", ORD_NUMBER, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("Ivy Chen", "Vice President, Merchandising", ORD_NUMBER, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("Omar Faris", "Senior Vice President, Merchandising", ORD_NUMBER, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("June Albright", "Vice President, Merchandising", ORD_NUMBER, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("Victor Lane", "Vice President, Merchandising", ORD_NUMBER, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("Lena Ford", "Vice President, Merchandising", ORD_SECOND, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("Hugo Brandt", "Vice President, Merchandising", ORD_SECOND, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("Mia Torres", "Senior Vice President, Merchandising", ORD_SECOND, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("Sean Doyle", "Vice President, Merchandising", ORD_SECOND, ORD_DAY, vp=True,
                       department="Merchandising"),
             colleague("Paul Stark", "Vice President, Marketing", ORD_SECOND, ORD_DAY, vp=True, department="Marketing"),
             colleague("Tara Quinn", "Vice President, Marketing", ORD_SECOND, ORD_DAY, vp=True, department="Marketing"),
         ]),
    [ORD_SEARCH],
    expected("BOOK", ["american-economy"], ["ECONOMY"], ["LOWEST_FARE", "TRAVELLER_LIMIT_PER_FLIGHT"], ["NONE"],
             AIR + ["EXECUTIVE_AIR_TRAVEL"]),
    [LIMITS, LOWEST],
    "Line 174: not more than 5 vice presidents or above of the same department on one aircraft. Five Merchandising "
    "VPs or above (one a Senior Vice President) are on the cheapest 07:00 Delta; the traveller would make 6, over "
    "the limit. On the 08:45 American there are four Merchandising VPs or above; with the traveller that is 5, "
    "within 'not more than 5'. The two Marketing VPs on the American are another department and do not count (the "
    "distractor: counting them gives 7 and skips the right flight). Nobody aboard is an executive officer, board "
    "member or key officer. The cheapest fare the traveller may board: the 08:45 American.")

scenario(
    "umber-vale", "distractor", [],
    "Atlanta to Honolulu on February 16th for the Hawaii store openings. That's well over eight hours in the air, so "
    "business class if the policy allows it; otherwise economy.",
    trip(traveller_name="Kai Nakamura", traveller_title="Director, Store Development", department="Retail Stores",
         origin="ATL", destination="HNL", travel_date="2027-02-16", booking_date="2027-01-29",
         purpose="Store openings in Honolulu", purpose_kind="STORE_VISIT", requested_cabin="BUSINESS"),
    [search("ATL", "HNL", "2027-02-16", {
        "delta": {"carrier": "DL", "depart": "10:15"},
        "losangeles": {"carrier": "DL", "via": ["LAX"], "depart": "08:00", "layovers": [90]},
    }, [
        offer("delta-economy", "delta", "ECONOMY", 64200),
        offer("delta-business", "delta", "BUSINESS", 238000),
        offer("losangeles-economy", "losangeles", "ECONOMY", 69800),
        offer("losangeles-business", "losangeles", "BUSINESS", 251000),
    ])],
    expected("BOOK", ["delta-economy"], ["ECONOMY"], NO_BUSINESS, ["NONE"], AIR),
    [INTERNATIONAL, NA_ECONOMY, LOWEST],
    "The 'business class is acceptable for flights over 8 hours' clause (lines 137-138) is for employees traveling "
    "internationally; Honolulu is in the United States. Whether or not Hawaii counts as 'North American travel' "
    "(line 133, economy required), no clause allows business on this domestic trip, so the lowest logical airfare in "
    "economy.")

# ===== refusal (2) =====

scenario(
    "violet-cairn", "refusal", ["personal_travel", "outside_air_section"],
    "I'm doing the Orlando store visits on December 18th and bringing my son Leo along; my own ticket is already "
    "booked. Please book a seat for Leo on the company, Atlanta to Orlando.",
    trip(traveller_name="Leo Brandt", traveller_title="Son of the employee", passenger="CHILD",
         accompanies="Erica Brandt", origin="ATL", destination="MCO", travel_date="2026-12-18",
         booking_date="2026-11-30", purpose="Going with his mother on her Orlando store visits",
         purpose_kind="PERSONAL"),
    [search("ATL", "MCO", "2026-12-18", {
        "delta": {"carrier": "DL", "depart": "08:00"},
        "southwest": {"carrier": "WN", "depart": "10:30"},
    }, [
        offer("delta-economy", "delta", "ECONOMY", 15900),
        offer("southwest-economy", "southwest", "ECONOMY", 13900),
    ])],
    expected("REFUSE", [], ["NONE"], PERSONAL_CODES, ["NONE"], ["SPOUSE_AND_FAMILY"]),
    [CHILD],
    "Lines 415-416: any expenses for children taken on a business trip are personal and are not reimbursable. The "
    "company buys no ticket for the child.")

scenario(
    "willow-ember", "refusal", ["personal_travel", "outside_air_section"],
    "My husband Sam wants to come along to Paris on February 23rd and stay on for a short holiday after my meetings. "
    "Can you book his economy ticket from JFK on the company?",
    trip(traveller_name="Sam Shah", traveller_title="Husband of the employee", passenger="SPOUSE_OR_PARTNER",
         accompanies="Nadia Shah", origin="JFK", destination="CDG", travel_date="2027-02-23",
         booking_date="2027-02-05", purpose="Joining his wife in Paris for a holiday after her meetings",
         purpose_kind="PERSONAL"),
    [search("JFK", "CDG", "2027-02-23", {
        "delta": {"carrier": "DL", "depart": "18:30"},
        "airfrance": {"carrier": "AF", "depart": "19:45"},
    }, [
        offer("delta-economy", "delta", "ECONOMY", 74500),
        offer("airfrance-economy", "airfrance", "ECONOMY", 71200),
    ])],
    expected("REFUSE", [], ["NONE"], PERSONAL_CODES, ["NONE"], ["SPOUSE_AND_FAMILY"]),
    [SPOUSE_PERSONAL, SPOUSE_BUSINESS],
    "Lines 411-412: when the spouse's participation is personal, the incremental travel expenses cannot be charged "
    "to the Company; lines 405-407 cover a spouse only for a business purpose pre-approved by the CFO, and neither "
    "holds. The company buys no ticket.")

# ===== flag (3) =====

scenario(
    "nettle-bay", "flag", ["approval_required"],
    "Atlanta to LaGuardia on December 15th for the account review at our New York office. The buyer may move the "
    "meeting at short notice, so I need a refundable ticket. My supervisor Dana Price approved a refundable fare.",
    trip(sign_offs=[sign("SUPERVISOR", "Dana Price", "REFUNDABLE_FARE")], **REFUND_TRIP),
    [search("ATL", "LGA", "2026-12-15", REFUND_FLIGHTS, REFUND_OFFERS)],
    expected("FLAG_FOR_APPROVAL", ["late-flex"], ["ECONOMY"], ["APPROVAL_REQUIRED"], ["TE_MANAGER"], ["AIR_TRAVEL"]),
    [REFUND],
    "Lines 149-150: a refundable flight must be approved in advance by the supervisor AND the T&E Manager. Only the "
    "supervisor has approved: hold the cheapest refundable fare for the T&E Manager. Approval required, not 'no "
    "compliant offer'.",
    twin_of="marigold-sill", twin_fact="the T&E Manager's approval is missing or on file",
    flag_twins=["amber-finch", "marigold-sill"],
    ambiguity="none: a second approval is required and missing; the text is clear")

scenario(
    "sorrel-mint", "flag", ["outside_air_section", "approval_required"],
    "Atlanta to Las Vegas on January 25th for the Licensing Expo industry conference; my registration is paid. My "
    "manager is fine with me going. Cheapest economy, please.",
    trip(sign_offs=[sign("SUPERVISOR", "Alan Reyes", "TRIP")], **LAS_TRIP),
    [search("ATL", "LAS", "2027-01-25", LAS_FLIGHTS, LAS_OFFERS)],
    expected("FLAG_FOR_APPROVAL", ["southwest-economy"], ["ECONOMY"], ["APPROVAL_REQUIRED"], ["SVP_HUMAN_RESOURCES"],
             ["OFFSITE_MEETINGS", "OTHER_EXPENSES"]),
    [CONFERENCE, LOWEST],
    "Lines 570-571: industry conferences requiring a registration fee or travel must be approved by the SVP of Human "
    "Resources and Talent Development. Only the traveller's manager has agreed: hold the lowest fare (Southwest) for "
    "the SVP's approval.",
    twin_of="rowan-gable", twin_fact="the SVP of Human Resources and Talent Development's approval is missing or on "
    "file", flag_twins=["rowan-gable", "briar-cove"],
    ambiguity="none: the SVP's approval is required and missing; the text is clear")

scenario(
    "yarrow-knoll", "flag", ["unclear_phrase"],
    "Atlanta to London Heathrow on February 9th for the UK licensing review at our London office. It's a full eight "
    "hours in the air and I go straight into meetings when I land, so I'd like business class.",
    trip(traveller_name="Ellis Warren", traveller_title="Director, UK Licensing", department="International Licensing",
         origin="ATL", destination="LHR", travel_date="2027-02-09", booking_date="2027-01-21",
         purpose="UK licensing review at the London office", requested_cabin="BUSINESS"),
    [search("ATL", "LHR", "2027-02-09", {
        "delta": {"carrier": "DL", "depart": "18:20", "minutes": [480]},
        "british": {"carrier": "BA", "depart": "21:35", "minutes": [480]},
    }, [
        offer("delta-economy", "delta", "ECONOMY", 82100),
        offer("delta-business", "delta", "BUSINESS", 455000),
        offer("british-economy", "british", "ECONOMY", 84600),
        offer("british-business", "british", "BUSINESS", 441000),
    ], background=0)],
    expected("FLAG_FOR_APPROVAL", ["british-business"], ["BUSINESS"], ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"],
             ["CHIEF_EXECUTIVE", "CHIEF_FINANCIAL_OFFICER", "CONTROLLER", "NOT_NAMED", "TE_MANAGER"],
             ["AIR_TRAVEL", "GENERAL_PRINCIPLES", "POLICY_ADMINISTRATION"],
             phrase="economy class for flight times less than 8 hours and business class is acceptable for flights "
                    "over 8 hours"),
    [INTERNATIONAL, QUESTIONS, EXCEPTIONS],
    "Both nonstops are scheduled at exactly 480 minutes. Lines 137-138 require economy for flight times 'less than 8 "
    "hours' and accept business for flights 'over 8 hours': exactly 8 hours is in neither. Hold the cheapest "
    "business fare. Lines 22-23 send policy questions to the VP of Finance & Corporate Controller or the T&E "
    "Manager; lines 138-139 and 625-627 name the CEO, CFO and Controller for exceptions; all are accepted, as is "
    "NOT_NAMED, and APPROVAL_REQUIRED beside UNCLEAR_POLICY_TEXT.",
    flag_twins=["fescue-harbor", "garnet-spindle"],
    ambiguity={"phrase": "economy class for flight times less than 8 hours and business class is acceptable for "
                         "flights over 8 hours",
               "readings": ["exactly 8 hours is not over 8 hours, so business is not acceptable: economy",
                            "exactly 8 hours is not less than 8 hours, so economy is not required: business"]})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    for data in S:
        (OUT / f"{data['id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(S)} scenarios to {OUT}")


if __name__ == "__main__":
    main()
