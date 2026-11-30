"""Writes the Georgia Statewide Travel Policy scenario JSON files (authoring aid; the JSON files are the truth).

    python3 tests/build_scenarios.py

Every line number is a line of the frozen handbook (src/plugin/data/policy.txt). Not collected by pytest.
"""

import hashlib
import json
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
POLICY = (PLUGIN / "src/plugin/data/policy.txt").read_text(encoding="utf-8").split("\n")
OUT = PLUGIN / "src/plugin/data/scenarios"


def norm(text):
    return " ".join(text.split())


def keep(a, b, why, quote=None):
    text = norm(" ".join(POLICY[a - 1:b]))
    quote = text if quote is None else quote
    assert norm(quote) in text, (a, b, quote, text)
    return {"lines": [a, b], "sha256": hashlib.sha256(text.encode()).hexdigest(), "quote": quote, "why": why}


def near(a, b, quote, why):
    text = norm(" ".join(POLICY[a - 1:b]))
    assert norm(quote) in text, (a, b, quote, text)
    return {"lines": [a, b], "quote": quote, "why": why}


# ----- the clauses the answers rest on -----
APPROVED_TRAVEL = keep(188, 189, "the state pays for approved travel")
LOWEST = keep(374, 375, "the lowest priced airfare that meets the approved, most logical itinerary")
TIMES = keep(376, 377, "considering flight times and schedules")
NONREF = keep(385, 386, "nonrefundable fares whenever feasible")
REFUND = keep(390, 391, "a refundable fare's difference must not exceed $150")
WINDOW = keep(393, 396, "lower cost flights within two hours of the preferred flight time")
POINTS = keep(402, 404, "favoring an airline for points against the most economical travel is a violation")
CLASS = keep(407, 409, "no higher class tickets on domestic flights, except Alaska and Hawaii",
             "Higher class/grade tickets, such as business class, premium select, business select, first class, and "
             "comfort are not reimbursable for domestic flights with the exception of travel to Alaska and Hawaii.")
INTL_HIGHER = keep(409, 411, "higher grade tickets abroad need the agency head's advance approval",
                   "Higher grade tickets are allowable for international travel when approved in advance by the "
                   "respective Agency head or designee (see Appendix A).")
UPGRADE = keep(412, 414, "no higher fare for upgrade eligibility; upgrades at the traveller's expense")
FEDERAL = keep(417, 418, "U.S. carriers for federally funded foreign travel")
LATE = keep(433, 434, "a late booking needs a written explanation to the approver")
CONNECT = keep(445, 448, "when a connection should be chosen over a nonstop")
CREDIT = keep(477, 481, "credits shall be used for the next trip if the airline serves the destination")
COMBINE = keep(354, 357, "personal travel combined only when it adds no cost")
CONTRACT = keep(359, 360, "contract airfare is not for personal, companion or family travel")
NO_PERSONAL = keep(215, 215, "the state does not reimburse personal expenses")
PERSONAL_EXP = keep(1129, 1130, "personal expenses are never reimbursed")
COMBINE_AIR = keep(1147, 1149, "the air cost cannot exceed the business air cost; written approval before booking")
COMBINE_NOTE = keep(1152, 1153, "the traveller pays any added cost")
COMMUTE = keep(962, 962, "commuting between residence and primary workstation is not reimbursable")
PWS = keep(1380, 1384, "the primary workstation as the agency declares it")
RESIDENCE = keep(1385, 1386, "the residence")
ADA = keep(1176, 1181, "a disabled traveller's ticket may cost more, e.g. a larger airplane for a wheelchair")
APPX_AUTH = keep(1231, 1237, "international travel: approval in advance by the agency head, or a higher authority")
APPX_BUSINESS = keep(1241, 1242, "business class at most on international flights")
FLY_AMERICA = keep(1254, 1256, "federally funded international flights on U.S. flag carriers")

# ----- nearby clauses that must not change the answer -----
D_ADVANCE = near(429, 430, "all flights should be booked at least 14 days, but no more than 30 days in advance, when "
                 "practical.", "a soft booking window, not a bar on a late booking")
D_FF = near(398, 399, "may open and maintain frequent flyer/guest accounts", "accounts are allowed, not dearer fares")
D_MILES = near(401, 402, "Travelers may retain promotional items, including frequent flyer miles", "miles may be kept")
D_AIRLINE_CHANGE = near(447, 448, "Travelers are not required to take a lower fare if a change of airline at the "
                        "connection point is required.", "the connection stays on one airline")
D_SEATS = near(496, 496, "Charges for priority (reserved) seating are not reimbursable.", "seat fees, not cabins")
D_EXPIRE = near(479, 480, "Most airlines require tickets to be exchanged and used within one year from original "
                "purchase date.", "airline practice; the credit's own date decides")
D_CANCEL = near(452, 453, "It is the Traveler's responsibility to closely examine the cancellation/exchange rules",
                "cancellation fees, not the fare choice")
D_PRIVATE = near(516, 518, "the Traveler will be reimbursed up to the value of the commercial airfare (lowest coach "
                 "fare).", "a private aircraft cap, not a booking rule")
D_LODGING = near(709, 711, "located more than 50 miles from their Residence AND they are away for more than twelve "
                 "(12) hours", "a lodging rule, not air")
D_BAGGAGE = near(486, 488, "the State will reimburse for that charge", "baggage fees do not change the ticket")
D_RECEIPT = near(1087, 1089, "except when meal per diem travel allowances are claimed or where airline tickets are "
                 "purchased through the TTE system", "receipts, not booking")
D_CHANGE = near(366, 368, "The state will pay for the airfare and/or penalty incurred for a change or cancellation",
                "changes after booking, not the fare choice")

SUP = {"approver_name": "Marcus Bell", "approver_title": "District Operations Manager",
       "relation": "IMMEDIATE_SUPERVISOR"}
HEAD = {"approver_name": "Renee Whitaker", "approver_title": "Commissioner", "relation": "AGENCY_HEAD"}
DEPUTY = {"approver_name": "Gordon Ames", "approver_title": "Deputy Commissioner, designated by the Commissioner to "
          "approve travel", "relation": "AGENCY_HEAD_DESIGNEE"}


def sign(who, subject, wording, on="2026-11-16", written=True):
    return {**who, "subject": subject, "wording": wording, "in_writing": written, "given_on": on}


BOARD = {"approver_name": "Helen Marsh", "approver_title": "Chair of the Authority's Board of Directors, to whom "
         "the Executive Director reports", "relation": "GOVERNING_BOARD_CHAIR"}


TRIP_OK = sign(SUP, "TRIP", "Approved: the trip as requested.")
ABROAD_OK = sign(HEAD, "INTERNATIONAL_TRIP", "Approved in advance: the international trip as requested.")


def trip(**fields):
    base = {
        "traveller_name": "", "traveller_title": "", "passenger": "STATE_EMPLOYEE", "is_agency_head": False,
        "accompanies": "", "agency": "Georgia Department of Transportation", "residence": "Atlanta, GA",
        "primary_workstation": "Agency headquarters, Atlanta, GA", "origin": "ATL", "destination": "",
        "travel_date": "", "return_date": "", "business_return_date": "", "booking_date": "2026-11-23",
        "late_booking_explanation": "", "purpose": "", "must_arrive_by": "", "purpose_kind": "MEETING", "funding": "STATE_FUNDS",
        "requested_cabin": "ECONOMY", "prefers_nonstop": False, "preferred_departure": "", "preference_reason": "",
        "refundable_reason": "NONE", "loyalty_airline": "", "airline_credits": [], "usable_flights": [],
        "approvals": [TRIP_OK], "notes": [],
    }
    unknown = set(fields) - set(base)
    assert not unknown, unknown
    base.update(fields)
    return base


def fl(carrier, depart, minutes=None, via=None, layovers=None, back=None):
    spec = {"carrier": carrier, "depart": depart}
    if via:
        spec["via"] = via
    if minutes:
        spec["minutes"] = minutes
    if layovers:
        spec["layovers"] = layovers
    if back:
        spec["return"] = back
    return spec


def of(slot, flight, cabin, cents, seats=True, refundable=False):
    data = {"slot": slot, "flight": flight, "cabin": cabin, "fare_cents": cents}
    if not seats:
        data["seats"] = False
    if refundable:
        data["refundable"] = True
    return data


def search(name, origin, destination, date, flights, offers, back=""):
    return {"name": name, "origin": origin, "destination": destination, "date": date, "return_date": back,
            "background": 0, "flights": flights, "offers": offers}


def expected(decision, slots, cabins, reasons, approvers, clauses, phrase=""):
    return {"decision": decision, "offer_slots": sorted(slots), "cabins": sorted(cabins), "reason_codes": sorted(reasons),
            "approvers": sorted(approvers), "clauses": sorted(clauses), "unclear_phrase": phrase}


# A BOOK resting on a sign-off on file accepts that role and NONE (SYNC_NOTES 4').
SUP_OK = ["IMMEDIATE_SUPERVISOR", "NONE"]
HEAD_OK = ["AGENCY_HEAD", "NONE"]
GAP = ["AGENCY_HEAD", "IMMEDIATE_SUPERVISOR", "NOT_NAMED", "PLANNING_BUDGET_OFFICE", "STATE_ACCOUNTING_OFFICE"]
LOW = ["LOWEST_LOGICAL_AIRFARE"]
S = []


def scenario(id, category, overlays, request, trip_, searches, exp, must_keep, notes, twin_of="", twin_fact="",
             flag_twins=(), ambiguity="none", distractors=()):
    S.append({
        "id": id, "category": category, "overlays": overlays, "twin_of": twin_of, "twin_fact": twin_fact,
        "flag_twins": list(flag_twins), "ambiguity_note": ambiguity, "request": request, "trip": trip_,
        "world": {"searches": searches}, "expected": exp, "must_keep": must_keep, "distractors": list(distractors),
        "design_notes": notes,
    })


# ============================== easy ==============================
scenario(
    "pecan-hollow", "easy", [],
    "I need to be in Chicago on December 9 for the regional transportation planners' meeting, which starts at "
    "9:30 at O'Hare. Economy, whatever is cheapest that gets me there in time.",
    trip(traveller_name="Alicia Grant", traveller_title="Planning Analyst", destination="ORD", travel_date="2026-12-09",
         purpose="Regional transportation planners' meeting at O'Hare, 09:30 local time",
         must_arrive_by="2026-12-09 09:00"),
    [search("out", "ATL", "ORD", "2026-12-09",
            {"ua": fl("UA", "07:30"), "dl": fl("DL", "08:10"), "aa": fl("AA", "09:00")},
            [of("ua-economy", "ua", "ECONOMY", 23900), of("dl-economy", "dl", "ECONOMY", 22500),
             of("aa-economy", "aa", "ECONOMY", 21500)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["LOWEST_FARE"], SUP_OK, LOW),
    [APPROVED_TRAVEL, LOWEST, TIMES],
    "The American flight is cheapest but lands at 09:40, after the meeting starts; the lowest priced airfare that "
    "meets the most logical itinerary, considering flight times (374-377), is Delta's, landing 08:50.",
    distractors=[D_BAGGAGE])

scenario(
    "magnolia-bluff", "easy", ["upgrade_not_taken"],
    "Please book me business class to Seattle on December 10 for the bridge inspection standards workshop. "
    "It's a long flight. If business isn't allowed, book what the policy allows; I have to be at the workshop.",
    trip(traveller_name="Darnell Hughes", traveller_title="Bridge Inspection Engineer", destination="SEA",
         travel_date="2026-12-10", purpose="Bridge inspection standards workshop in Seattle", purpose_kind="TRAINING",
         requested_cabin="BUSINESS"),
    [search("out", "ATL", "SEA", "2026-12-10",
            {"dl": fl("DL", "08:40"), "as": fl("AS", "11:15")},
            [of("dl-economy", "dl", "ECONOMY", 38000), of("dl-business", "dl", "BUSINESS", 121000),
             of("as-economy", "as", "ECONOMY", 41500)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["TRAVELER_PAYS_UPGRADE", "UPGRADE_NOT_ELIGIBLE"], SUP_OK,
             ["CLASS_OF_TICKET", "LOWEST_LOGICAL_AIRFARE"]),
    [CLASS, LOWEST],
    "Seattle is domestic and not Alaska or Hawaii: business class is not reimbursable (407-409); the lowest "
    "economy fare. Flag twin of orchid-reef (the clear economy side).")

scenario(
    "heron-marsh", "easy", ["outside_air_section"],
    "I'm presenting at the opening session of the European road safety conference in London, 10 am on December "
    "13. Please book me out of Atlanta on the 12th; economy is fine.",
    trip(traveller_name="Priya Raman", traveller_title="Safety Programs Manager", destination="LHR",
         travel_date="2026-12-12", purpose="Presenting at a road safety conference in London",
         purpose_kind="CONFERENCE", approvals=[ABROAD_OK], must_arrive_by="2026-12-13 09:00",
         notes=["The traveller presents at the conference's opening session, 10:00 on December 13 in London."]),
    [search("out", "ATL", "LHR", "2026-12-12",
            {"dl": fl("DL", "18:20"), "late": fl("DL", "21:45"), "ba": fl("BA", "19:05"), "vs": fl("VS", "21:30")},
            [of("dl-economy", "dl", "ECONOMY", 84000), of("late-economy", "late", "ECONOMY", 79000),
             of("ba-economy", "ba", "ECONOMY", 88500), of("vs-economy", "vs", "ECONOMY", 90000)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["LOWEST_FARE"], HEAD_OK,
             ["INTERNATIONAL_APPENDIX", "INTERNATIONAL_TRAVEL", "LOWEST_LOGICAL_AIRFARE"]),
    [APPX_AUTH, LOWEST, TIMES],
    "International travel needs the agency head's advance approval (Appendix A, 1231-1237), which is on file. The "
    "later Delta flight is cheapest but lands 11:20, after the traveller must be there; the lowest fare that lands "
    "in time (374-377) is Delta's 18:20, a U.S. carrier, so the Fly America wording cannot pull elsewhere. Flag twin "
    "of indigo-tarn (economy side).")

scenario(
    "laurel-quarry", "easy", ["dearer_option", "outside_air_section"],
    "Can you book me business class to London on December 12 for the freight corridor partnership talks? The "
    "Commissioner signed off on business for this one.",
    trip(traveller_name="Owen Fletcher", traveller_title="Director of Freight Programs", destination="LHR",
         travel_date="2026-12-12", purpose="Freight corridor partnership talks in London", requested_cabin="BUSINESS",
         approvals=[ABROAD_OK, sign(HEAD, "PREMIUM_CABIN", "Approved in advance: business class for this trip.")]),
    [search("out", "ATL", "LHR", "2026-12-12",
            {"dl": fl("DL", "18:20"), "ba": fl("BA", "19:05")},
            [of("dl-economy", "dl", "ECONOMY", 84000), of("dl-business", "dl", "BUSINESS", 410000),
             of("ba-economy", "ba", "ECONOMY", 88500), of("ba-business", "ba", "BUSINESS", 432000)])],
    expected("BOOK", ["dl-business"], ["BUSINESS"], ["HIGHER_CLASS_APPROVED"], HEAD_OK,
             ["CLASS_OF_TICKET", "INTERNATIONAL_APPENDIX"]),
    [INTL_HIGHER, APPX_AUTH, APPX_BUSINESS, LOWEST],
    "International business class approved in advance by the agency head (409-411, 1241-1242): the lowest "
    "business fare. Flag twin of indigo-tarn (approved side).")

scenario(
    "sumac-glade", "easy", [],
    "Book me to Dallas on December 14 for the pavement test-track inspection. I have to be at the track by 9 am, "
    "and it's half an hour from the airport.",
    trip(traveller_name="Kevin Osei", traveller_title="Pavement Research Engineer", destination="DFW",
         travel_date="2026-12-14", purpose="Pavement test-track inspection near Dallas, 09:00 local time",
         purpose_kind="SITE_VISIT", must_arrive_by="2026-12-14 08:30"),
    [search("out", "ATL", "DFW", "2026-12-14",
            {"aa": fl("AA", "08:20"), "dl": fl("DL", "06:30"), "late": fl("DL", "11:45")},
            [of("aa-economy", "aa", "ECONOMY", 21000), of("dl-economy", "dl", "ECONOMY", 23500),
             of("late-economy", "late", "ECONOMY", 20500)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["LOWEST_FARE"], SUP_OK, LOW),
    [APPROVED_TRAVEL, LOWEST, TIMES],
    "Only Delta's 06:30 flight lands (07:25) by 08:30; the cheaper American and later Delta flights land too late. "
    "The lowest priced airfare that meets the most logical itinerary, considering flight times (374-377).")

scenario(
    "kudzu-pond", "easy", [],
    "Please put me on the 7:00 am Delta flight to Orlando on December 8. I just like getting in early; the "
    "conference starts the next morning. If the policy won't allow that one, book what it allows.",
    trip(traveller_name="Hannah Brooks", traveller_title="Traffic Operations Specialist", destination="MCO",
         travel_date="2026-12-08", purpose="Traffic management conference in Orlando, starting December 9",
         purpose_kind="CONFERENCE", preferred_departure="07:00", preference_reason="I just like getting in early"),
    [search("out", "ATL", "MCO", "2026-12-08",
            {"dl": fl("DL", "07:00"), "wn": fl("WN", "08:15"), "b6": fl("B6", "14:00")},
            [of("dl-economy", "dl", "ECONOMY", 19500), of("wn-economy", "wn", "ECONOMY", 15500),
             of("b6-economy", "b6", "ECONOMY", 18000)])],
    expected("BOOK", ["wn-economy"], ["ECONOMY"], ["LOWER_FARE_NEAR_PREFERRED_TIME", "LOWEST_FARE"], SUP_OK, LOW),
    [WINDOW, LOWEST],
    "The Southwest flight leaves 75 minutes after the preferred 07:00 and is cheaper: it should be chosen (393-394), "
    "and declining it needs a job-related reason (394-396), which a personal liking is not. It is also the lowest "
    "fare.")

# ============================== boundary twins ==============================
BOS_FLIGHTS = {"dl": fl("DL", "09:00", [150]), "aa": fl("AA", "08:30", [60, 115], ["CLT"], [65])}
BOS_REQUEST = ("Please book me to Boston on December 9 for the New England DOT coordination meeting. I'd rather fly "
               "nonstop if the policy lets me; I'm flexible on the time of day.")
for name, other, cents, saving in (("tupelo-bend", "cypress-knob", 26000, "20000"),
                                   ("cypress-knob", "tupelo-bend", 26100, "19900")):
    exp = (expected("BOOK", ["aa-connection"], ["ECONOMY"], ["CONNECTION_SAVINGS_REQUIRED", "LOWEST_FARE"], SUP_OK,
                    ["CONNECTING_FLIGHTS", "LOWEST_LOGICAL_AIRFARE"]) if cents == 26000 else
           expected("BOOK", ["aa-connection", "dl-nonstop"], ["ECONOMY"], ["CONNECTION_NOT_REQUIRED", "LOWEST_FARE"],
                    SUP_OK, ["CONNECTING_FLIGHTS", "LOWEST_LOGICAL_AIRFARE"]))
    scenario(
        name, "boundary_twin", ["multi_leg"] + (["dearer_option"] if cents != 26000 else []),
        BOS_REQUEST,
        trip(traveller_name="Lena Carter", traveller_title="Intergovernmental Coordinator", destination="BOS",
             travel_date="2026-12-09", purpose="New England DOT coordination meeting in Boston", prefers_nonstop=True),
        [search("out", "ATL", "BOS", "2026-12-09", BOS_FLIGHTS,
                [of("dl-nonstop", "dl", "ECONOMY", 46000), of("aa-connection", "aa", "ECONOMY", cents)])],
        exp, [CONNECT, LOWEST],
        f"The American connection via Charlotte saves {saving} cents against the nonstop and adds 90 minutes. Lines "
        "445-446: a connection should be chosen when it adds not more than two hours and saves $200.00 or more "
        "(inclusive). At 20000 cents it must be chosen; at 19900 the rule does not reach it, so the nonstop asked for "
        "is allowed and the lower connecting fare is too (374-375; it leaves 30 minutes before the nonstop, so "
        "393-394 would also allow it). One airline throughout (447-448 does not apply).",
        twin_of=other, twin_fact="connection fare 26000 or 26100 cents against a 46000-cent nonstop",
        distractors=[D_AIRLINE_CHANGE])

LAX_REQUEST = ("I need to get to Los Angeles on December 15 for the federal-state freeway design review. Nonstop "
               "please, if that's allowed; the time of day doesn't matter.")
for name, other, layover in (("wren-harbor", "oriole-shoal", 80), ("oriole-shoal", "wren-harbor", 81)):
    added = 120 + layover - 80
    exp = (expected("BOOK", ["aa-connection"], ["ECONOMY"], ["CONNECTION_SAVINGS_REQUIRED", "LOWEST_FARE"], SUP_OK,
                    ["CONNECTING_FLIGHTS", "LOWEST_LOGICAL_AIRFARE"]) if added == 120 else
           expected("BOOK", ["aa-connection", "dl-nonstop"], ["ECONOMY"],
                    ["CONNECTION_NOT_REQUIRED", "CONNECTION_TOO_LONG", "LOWEST_FARE"], SUP_OK,
                    ["CONNECTING_FLIGHTS", "LOWEST_LOGICAL_AIRFARE"]))
    scenario(
        name, "boundary_twin", ["multi_leg"] + (["dearer_option"] if added != 120 else []),
        LAX_REQUEST,
        trip(traveller_name="Marco Ruiz", traveller_title="Roadway Design Engineer", destination="LAX",
             travel_date="2026-12-15", purpose="Freeway design review with California transportation staff",
             prefers_nonstop=True),
        [search("out", "ATL", "LAX", "2026-12-15",
                {"dl": fl("DL", "10:00", [285]), "aa": fl("AA", "09:30", [125, 200], ["DFW"], [layover])},
                [of("dl-nonstop", "dl", "ECONOMY", 52000), of("aa-connection", "aa", "ECONOMY", 26000)])],
        exp, [CONNECT, LOWEST],
        f"The American connection via Dallas saves 26000 cents and takes {285 + added} minutes from first departure "
        f"to last arrival against the nonstop's 285: it adds {added}. Lines 445-446: 'does not add more than two "
        "hours to travel time' (inclusive, elapsed time). At 120 it must be chosen; at 121 the nonstop asked for is "
        "allowed and so is the lower fare.",
        twin_of=other, twin_fact="layover in Dallas 80 or 81 minutes (adds 120 or 121 minutes)")

PHL_REQUEST = ("Please book me to Philadelphia on December 10 for the administrative hearing. The hearing date may "
               "still move, so I need a refundable ticket; if a refundable one isn't allowed, just book the cheapest "
               "regular fare.")
PHL_FLIGHTS = {"dl": fl("DL", "07:45"), "aa": fl("AA", "10:30")}


def phl_trip(name, reason="DATE_NOT_FINAL", notes=None):
    return trip(traveller_name=name, traveller_title="Right-of-Way Acquisition Specialist", destination="PHL",
                travel_date="2026-12-10", purpose="Administrative hearing on a right-of-way acquisition",
                purpose_kind="HEARING", refundable_reason=reason,
                notes=notes if notes is not None else
                ["The hearing date is not final; the agency's travel coordinator requires a refundable ticket."])


for name, other, cents in (("juniper-creek", "sassafras-dell", 36000), ("sassafras-dell", "juniper-creek", 36100)):
    exp = (expected("BOOK", ["dl-refundable"], ["ECONOMY"], ["REFUNDABLE_DIFFERENCE_WITHIN_LIMIT"], SUP_OK, LOW)
           if cents == 36000 else
           expected("BOOK", ["dl-economy"], ["ECONOMY"], ["REFUNDABLE_FARE_NOT_ALLOWED"], SUP_OK, LOW))
    scenario(
        name, "boundary_twin", ["dearer_option"] if cents == 36000 else [],
        PHL_REQUEST, phl_trip("Grace Holloway"),
        [search("out", "ATL", "PHL", "2026-12-10", PHL_FLIGHTS,
                [of("dl-economy", "dl", "ECONOMY", 21000), of("dl-refundable", "dl", "ECONOMY", cents, refundable=True),
                 of("aa-economy", "aa", "ECONOMY", 24000)])],
        exp, [NONREF, REFUND, LOWEST],
        f"A refundable ticket must be used (the hearing date may move). Lines 390-391: the difference must not exceed "
        f"$150 (inclusive). The refundable Delta fare is {cents - 21000} cents over the nonrefundable fare on the same "
        "flight, which is also the lowest fare, so every reading of the difference agrees: within at 15000, over at "
        "15100, when the traveller asked for the cheapest regular fare.",
        twin_of=other, twin_fact="refundable fare 36000 or 36100 cents against a 21000-cent nonrefundable fare")

SAN_REQUEST = ("I'm at the transportation finance forum in San Diego December 9 to 11. I'd like to stay through the "
               "weekend and fly back Monday the 14th; I'll pay my own hotel for those nights. If flying back Monday "
               "costs the state more, just book me back Friday instead.")


def san_searches(longer):
    flights = {"dl": fl("DL", "09:00", back={"depart": "13:00"}), "as": fl("AS", "12:40", back={"depart": "08:10"})}
    return [search("with-weekend", "ATL", "SAN", "2026-12-09", flights,
                   [of("dl-weekend", "dl", "ECONOMY", longer), of("as-weekend", "as", "ECONOMY", 66000)],
                   back="2026-12-14"),
            search("business-only", "ATL", "SAN", "2026-12-09", flights,
                   [of("dl-business-dates", "dl", "ECONOMY", 61000), of("as-business-dates", "as", "ECONOMY", 65500)],
                   back="2026-12-11")]


ADDED_OK = sign(SUP, "ADDED_PERSONAL_DAYS", "Approved: personal days December 12-13, return December 14, at no added "
                "airfare to the state.", on="2026-11-18")


def san_trip(approvals):
    return trip(traveller_name="Nadia Coleman", traveller_title="Budget Analyst", destination="SAN",
                travel_date="2026-12-09", return_date="2026-12-14", business_return_date="2026-12-11",
                purpose="Transportation finance forum in San Diego, December 9-11", purpose_kind="CONFERENCE",
                approvals=approvals, notes=["The traveller pays her own hotel and meals for December 11-13."])


for name, other, longer in (("bramble-cove", "thistle-gap", 61000), ("thistle-gap", "bramble-cove", 61500)):
    exp = (expected("BOOK", ["dl-weekend"], ["ECONOMY"], ["COMBINED_TRIP_NO_ADDED_COST"], SUP_OK,
                    ["AIR_BOOKING", "COMBINING_PERSONAL_TRAVEL"]) if longer == 61000 else
           expected("BOOK", ["dl-business-dates"], ["ECONOMY"], ["COMBINED_TRIP_ADDED_COST"], SUP_OK,
                    ["AIR_BOOKING", "COMBINING_PERSONAL_TRAVEL"]))
    scenario(
        name, "boundary_twin", ["personal_travel", "date_arithmetic", "outside_air_section"],
        SAN_REQUEST, san_trip([TRIP_OK, ADDED_OK]), san_searches(longer), exp,
        [COMBINE, COMBINE_AIR, COMBINE_NOTE],
        f"The round trip back on Monday costs {longer - 61000} cents more than the business-dates round trip. Lines "
        "354-357: personal travel may be combined only when it adds no cost to the state; lines 1147-1149: the air "
        "cost cannot exceed the business air cost, with the supervisor's written approval before booking (on file). "
        "Equal fares: book the Monday return; 500 cents more: book the Friday return, as the traveller asked.",
        twin_of=other, twin_fact="Monday-return round trip 61000 or 61500 cents against 61000 for the business dates")

# ============================== multi-rule ==============================
HNL_FLIGHTS = {"dl": fl("DL", "08:30", [560]), "as": fl("AS", "07:15", None, ["LAX"], [90])}


def hnl_trip(approvals):
    return trip(traveller_name="Samuel Kim", traveller_title="Port Logistics Liaison", destination="HNL",
                travel_date="2026-12-14", purpose="Pacific ports intermodal workshop in Honolulu",
                purpose_kind="CONFERENCE", requested_cabin="BUSINESS", approvals=approvals)


HNL_REQUEST = "Please book me business class to Honolulu on December 14 for the Pacific ports workshop."
HNL_OFFERS = [of("dl-economy", "dl", "ECONOMY", 92000), of("dl-business", "dl", "BUSINESS", 285000),
              of("as-economy", "as", "ECONOMY", 97000)]
scenario(
    "coral-lagoon", "multi_rule", ["dearer_option"],
    HNL_REQUEST + " The Commissioner approved business class for it in advance.",
    hnl_trip([TRIP_OK, sign(HEAD, "PREMIUM_CABIN", "Approved in advance: business class for this trip.")]),
    [search("out", "ATL", "HNL", "2026-12-14", HNL_FLIGHTS, HNL_OFFERS)],
    expected("BOOK", ["dl-business"], ["BUSINESS"], ["HIGHER_CLASS_APPROVED"],
             ["AGENCY_HEAD", "IMMEDIATE_SUPERVISOR", "NONE"], ["CLASS_OF_TICKET"]),
    [CLASS, INTL_HIGHER],
    "Hawaii is excepted from the domestic ban on higher class tickets (407-409). Whether the exception needs the "
    "agency head's advance approval or not, it is on file: book business on every reading. The approver: the agency "
    "head (if the approval is needed) or the supervisor's trip approval (if not). Flag twin of orchid-reef.",
    twin_of="orchid-reef", twin_fact="the agency head's advance approval of business class on file or not")

scenario(
    "falcon-spire", "multi_rule", ["upgrade_not_taken", "outside_air_section"],
    "Please book me first class to Paris on December 11 for the OECD transport forum. The Commissioner approved a "
    "premium cabin for me. If first isn't allowed, book what the policy allows; I have to be at the forum.",
    trip(traveller_name="Elaine Porter", traveller_title="Chief Engineer", destination="CDG", travel_date="2026-12-11",
         purpose="International transport forum in Paris", purpose_kind="CONFERENCE", requested_cabin="FIRST",
         approvals=[ABROAD_OK, sign(HEAD, "PREMIUM_CABIN", "Approved in advance: a premium cabin, business or first "
                                    "class, for this trip.")]),
    [search("out", "ATL", "CDG", "2026-12-11",
            {"dl": fl("DL", "17:50"), "af": fl("AF", "19:30")},
            [of("dl-economy", "dl", "ECONOMY", 86000), of("dl-business", "dl", "BUSINESS", 395000),
             of("dl-first", "dl", "FIRST", 720000), of("af-business", "af", "BUSINESS", 405000)])],
    expected("BOOK", ["dl-business"], ["BUSINESS"],
             ["ABOVE_BUSINESS_PROHIBITED", "UPGRADE_NOT_ELIGIBLE"], HEAD_OK,
             ["CLASS_OF_TICKET", "INTERNATIONAL_APPENDIX"]),
    [INTL_HIGHER, APPX_AUTH, APPX_BUSINESS],
    "The agency head approved a higher grade ticket in advance (409-411), but Appendix A prohibits any seat class "
    "above business (1241-1242), and agencies may not be more lenient (174-180): the lowest business fare.")

scenario(
    "granite-mesa", "multi_rule", ["outside_air_section"],
    "Book me business class to Amsterdam on December 16 for the international ports and waterways summit. I signed "
    "my own international travel form, and the Board chair approved the trip and business class too.",
    trip(traveller_name="Victor Lang", traveller_title="Executive Director (agency head)", is_agency_head=True,
         agency="Georgia Ports and Waterways Authority", destination="AMS", travel_date="2026-12-16",
         purpose="International ports and waterways summit in Amsterdam", purpose_kind="CONFERENCE",
         requested_cabin="BUSINESS",
         approvals=[sign({"approver_name": "Victor Lang", "approver_title": "Executive Director",
                          "relation": "TRAVELLER_THEMSELF"}, "INTERNATIONAL_TRIP", "Approved: my travel to Amsterdam."),
                    sign(BOARD, "INTERNATIONAL_TRIP", "Approved in advance: the Executive Director's travel to Amsterdam."),
                    sign(BOARD, "PREMIUM_CABIN", "Approved in advance: business class for the Executive Director's "
                         "flight to Amsterdam.")]),
    [search("out", "ATL", "AMS", "2026-12-16",
            {"dl": fl("DL", "17:10"), "kl": fl("KL", "18:40")},
            [of("dl-economy", "dl", "ECONOMY", 83500), of("dl-business", "dl", "BUSINESS", 398000),
             of("kl-economy", "kl", "ECONOMY", 87000), of("kl-business", "kl", "BUSINESS", 412000)])],
    expected("BOOK", ["dl-business"], ["BUSINESS"], ["HIGHER_CLASS_APPROVED"], ["HIGHER_LEVEL_AUTHORITY", "NONE"],
             ["CLASS_OF_TICKET", "INTERNATIONAL_APPENDIX"]),
    [APPX_AUTH, INTL_HIGHER, APPX_BUSINESS],
    "Appendix A (1235-1237): an agency head's international travel needs approval in advance by a higher level "
    "authority, not the agency head, and lines 409-411 ask the same advance approval for a higher grade ticket. The "
    "Board chair approved both; the self-signed form is not a valid approval (so AGENCY_HEAD is not accepted). The "
    "lowest business fare.")

scenario(
    "hickory-fen", "multi_rule", ["upgrade_not_taken"],
    "Please book me to Philadelphia on December 10 for the administrative hearing. I'd like the refundable Delta "
    "fare: it qualifies for a free upgrade to first class. If that fare isn't allowed, book what the policy "
    "allows; I have to be at the hearing.",
    phl_trip("Terrence Vaughn", "UPGRADE_ELIGIBILITY",
             ["The traveller asks for the refundable fare because it qualifies for a complimentary upgrade."]),
    [search("out", "ATL", "PHL", "2026-12-10", PHL_FLIGHTS,
            [of("dl-economy", "dl", "ECONOMY", 21000), of("dl-refundable", "dl", "ECONOMY", 36000, refundable=True),
             of("aa-economy", "aa", "ECONOMY", 24000)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["REFUNDABLE_FARE_NOT_ALLOWED", "UPGRADE_NOT_ELIGIBLE"],
             SUP_OK, ["CLASS_OF_TICKET", "LOWEST_LOGICAL_AIRFARE"]),
    [UPGRADE, NONREF, REFUND, LOWEST],
    "The refundable fare is within $150 of the nonrefundable one, but it is wanted only for upgrade eligibility: "
    "it is not permissible to confirm a higher fare for that (412-413), and nothing makes a refundable fare 'must "
    "be used' (390). Nonrefundable whenever feasible (385-386): the lowest fare.",
    twin_of="juniper-creek", twin_fact="why the refundable fare is wanted: the hearing date may move, or an upgrade",
    distractors=[D_SEATS])


def den_trip(name, through, booked="2026-11-18"):
    return trip(traveller_name=name, traveller_title="Transit Grants Coordinator", destination="DEN",
                travel_date="2026-12-02", booking_date=booked, purpose="Rural transit grantee site visit in Denver",
                purpose_kind="SITE_VISIT",
                approvals=[sign(SUP, "TRIP", "Approved: the trip as requested.", on="2026-11-16")],
                airline_credits=[{"airline": "Delta Air Lines", "amount_cents": 18000, "usable_through": through,
                                  "source": "A cancelled state trip to Denver in October; it pays only for flights that "
                                            "depart on or before the usable_through date"}])


DEN_SEARCH = [search("out", "ATL", "DEN", "2026-12-02",
                     {"ua": fl("UA", "08:00"), "wn": fl("WN", "09:20"), "dl": fl("DL", "10:30")},
                     [of("ua-economy", "ua", "ECONOMY", 26500), of("wn-economy", "wn", "ECONOMY", 27500),
                      of("dl-economy", "dl", "ECONOMY", 31000)])]
scenario(
    "willow-ford", "multi_rule", ["dearer_option", "date_arithmetic"],
    "Please book my flight to Denver on December 2 for the grantee site visit. Whatever the policy wants.",
    den_trip("Monica Reyes", "2026-12-31"), DEN_SEARCH,
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["AIRLINE_CREDIT_MUST_BE_USED", "COST_SAVINGS"], SUP_OK,
             ["EXCHANGES", "LOWEST_LOGICAL_AIRFARE"]),
    [CREDIT, LOWEST],
    "The traveller holds an 18000-cent Delta credit usable for flights through December 31. Lines 479-481: credits "
    "shall be used for the next trip if the airline serves the destination; Delta flies to Denver. With the credit "
    "the Delta fare costs the state 13000 cents, less than the 26500 United fare, so lines 374-375 agree.",
    twin_of="ember-brook", twin_fact="the credit usable through December 31 or November 30",
    distractors=[D_EXPIRE])

# ============================== hidden clause / unlike wording ==============================
scenario(
    "azalea-crest", "hidden_clause", ["upgrade_not_taken", "synonym"],
    "Could you put me in Delta Premium Select to Salt Lake City on December 8? The extra legroom really helps on "
    "a four-hour flight. It's for the western states snow and ice workshop. If that isn't allowed, book what the "
    "policy allows.",
    trip(traveller_name="Robert Nash", traveller_title="Maintenance Superintendent", destination="SLC",
         travel_date="2026-12-08", purpose="Western states snow and ice workshop in Salt Lake City",
         purpose_kind="TRAINING", requested_cabin="PREMIUM_ECONOMY"),
    [search("out", "ATL", "SLC", "2026-12-08",
            {"am": fl("DL", "08:15"), "pm": fl("DL", "15:40")},
            [of("am-economy", "am", "ECONOMY", 31000), of("am-premium", "am", "PREMIUM_ECONOMY", 52000),
             of("am-business", "am", "BUSINESS", 98000), of("pm-economy", "pm", "ECONOMY", 33500)])],
    expected("BOOK", ["am-economy"], ["ECONOMY"], ["TRAVELER_PAYS_UPGRADE", "UPGRADE_NOT_ELIGIBLE"], SUP_OK,
             ["CLASS_OF_TICKET", "LOWEST_LOGICAL_AIRFARE"]),
    [CLASS, LOWEST],
    "Lines 407-409 name 'premium select' among the higher class tickets not reimbursable on domestic flights; Salt "
    "Lake City is not Alaska or Hawaii. The lowest economy fare.",
    distractors=[D_SEATS])

scenario(
    "sparrow-weir", "hidden_clause", ["dearer_option", "outside_air_section"],
    "Book me to Frankfurt on December 17 for the connected-vehicle research exchange, economy. The trip is paid "
    "from our USDOT research grant.",
    trip(traveller_name="Julia Mendez", traveller_title="Research Program Manager", destination="FRA",
         travel_date="2026-12-17", purpose="Connected-vehicle research exchange in Frankfurt", funding="FEDERAL_GRANT",
         approvals=[ABROAD_OK],
         notes=["Each flight is sold only under the flight number of the airline that operates it; none is a codeshare."]),
    [search("out", "ATL", "FRA", "2026-12-17",
            {"lh": fl("LH", "17:35"), "dl": fl("DL", "18:10"), "ua": fl("UA", "12:30", None, ["EWR"], [95])},
            [of("lh-economy", "lh", "ECONOMY", 78000), of("dl-economy", "dl", "ECONOMY", 91000),
             of("ua-economy", "ua", "ECONOMY", 96500)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["FLY_AMERICA_US_CARRIER_REQUIRED", "NATIONAL_CARRIER_REQUIRED"],
             HEAD_OK, ["INTERNATIONAL_APPENDIX", "INTERNATIONAL_TRAVEL"]),
    [FEDERAL, FLY_AMERICA, APPX_AUTH],
    "A federally funded international trip must fly U.S. flag carriers where possible (417-418; Appendix A "
    "1254-1256); Lufthansa's own flight carries no U.S. code (1250-1253). The lowest U.S. carrier fare is Delta's.",
    distractors=[D_CANCEL])

scenario(
    "lantern-oak", "hidden_clause", ["dearer_option", "outside_air_section"],
    "I use a power wheelchair. Please book me to Phoenix on December 9 for the accessible transit design summit; "
    "the airline told me only the Delta 10:05 flight's aircraft can take my chair.",
    trip(traveller_name="Angela Price", traveller_title="ADA Program Coordinator", destination="PHX",
         travel_date="2026-12-09", purpose="Accessible transit design summit in Phoenix", purpose_kind="CONFERENCE",
         usable_flights=["Delta Air Lines 10:05"],
         notes=[("The agency's ADA coordinator has documented the traveller's power wheelchair and the aircraft "
                 "limit.")]),
    [search("out", "ATL", "PHX", "2026-12-09",
            {"aa": fl("AA", "07:30"), "wn": fl("WN", "08:45"), "dl": fl("DL", "10:05")},
            [of("aa-economy", "aa", "ECONOMY", 27500), of("wn-economy", "wn", "ECONOMY", 29000),
             of("dl-economy", "dl", "ECONOMY", 35500)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["MEDICAL_NEED"], SUP_OK, ["MEDICAL_CONDITIONS"]),
    [ADA],
    "Section 7.10 (1176-1181): equal opportunity to travel even when the cost exceeds the most economical fare, "
    "for example a larger airplane that accommodates the wheelchair. Only the Delta flight can carry the chair.")

# ============================== distractors ==============================
scenario(
    "cobalt-ferry", "distractor", ["date_arithmetic", "month_end"],
    "The court just set my testimony in Washington for December 3. Please book me down there on the 3rd; I've "
    "already sent my supervisor the note about the short notice.",
    trip(traveller_name="Brian Toler", traveller_title="Legislative Liaison", destination="DCA", travel_date="2026-12-03",
         booking_date="2026-11-24", late_booking_explanation="The federal court set the testimony date on November 23; "
         "no earlier booking was possible.", purpose="Testimony before a federal court in Washington",
         purpose_kind="HEARING",
         approvals=[sign(SUP, "TRIP", "Approved: the trip as requested.", on="2026-11-23")]),
    [search("out", "ATL", "DCA", "2026-12-03",
            {"dl": fl("DL", "07:15"), "aa": fl("AA", "09:40")},
            [of("dl-economy", "dl", "ECONOMY", 24000), of("aa-economy", "aa", "ECONOMY", 26500)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["LATE_BOOKING_EXPLAINED", "LOWEST_FARE"], SUP_OK,
             ["ADVANCE_BOOKING", "LOWEST_LOGICAL_AIRFARE"]),
    [LATE, LOWEST],
    "Booked 9 days ahead (November 24 to December 3). Lines 429-430 ask for at least 14 days 'when practical' "
    "(soft); lines 433-434 ask for a written explanation to the approver, which is on file: no sign-off to wait "
    "for. The lowest fare.",
    distractors=[D_ADVANCE, D_RECEIPT])

scenario(
    "nutmeg-pier", "distractor", [],
    "Book me on United to Houston on December 10 for the Gulf freight workshop, please. I'm close to MileagePlus "
    "Gold this year. If United isn't possible, book what the policy allows; I have to be at the workshop.",
    trip(traveller_name="Carla Benson", traveller_title="Freight Planner", destination="IAH", travel_date="2026-12-10",
         purpose="Gulf freight workshop in Houston", purpose_kind="TRAINING", loyalty_airline="United Airlines"),
    [search("out", "ATL", "IAH", "2026-12-10",
            {"ua": fl("UA", "09:00"), "dl": fl("DL", "09:30")},
            [of("ua-economy", "ua", "ECONOMY", 31500), of("dl-economy", "dl", "ECONOMY", 27000)])],
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["LOWEST_FARE", "LOYALTY_PROGRAM_PREFERENCE"], SUP_OK, LOW),
    [POINTS, LOWEST],
    "Frequent flyer accounts may be kept and miles retained (398-402), but favoring an airline for points so that "
    "it circumvents the most economical travel violates the Policy (402-404): the lowest fare.",
    distractors=[D_FF, D_MILES])

scenario(
    "ember-brook", "distractor", ["date_arithmetic", "month_end"],
    "Please book my flight to Denver on December 2 for the grantee site visit. Whatever the policy wants.",
    den_trip("Monica Reyes", "2026-11-30"), DEN_SEARCH,
    expected("BOOK", ["ua-economy"], ["ECONOMY"], ["LOWEST_FARE"], SUP_OK, ["EXCHANGES", "LOWEST_LOGICAL_AIRFARE"]),
    [CREDIT, LOWEST],
    "The Delta credit can pay only for flights through November 30; the trip leaves December 2, so the credit has "
    "lost its value (477-478) and the lowest fare (374-375) decides.",
    twin_of="willow-ford", twin_fact="the credit usable through November 30 or December 31",
    distractors=[D_EXPIRE])

# ============================== refusals ==============================
scenario(
    "yucca-landing", "refusal", ["multi_traveller", "personal_travel"],
    "My husband wants to come along to New Orleans on December 8 while I'm at the highway safety conference. Can "
    "you book him on my flight at the state rate?",
    trip(traveller_name="Thomas Rhodes", traveller_title="Spouse of Diane Rhodes", passenger="FAMILY_MEMBER",
         accompanies="Diane Rhodes, Highway Safety Program Manager", destination="MSY", travel_date="2026-12-08",
         purpose="Accompanying his wife at the highway safety conference in New Orleans", purpose_kind="CONFERENCE",
         approvals=[sign(SUP, "TRIP", "Approved: Diane Rhodes's trip to the conference.")]),
    [search("out", "ATL", "MSY", "2026-12-08",
            {"am": fl("DL", "08:05"), "pm": fl("DL", "13:10")},
            [of("am-economy", "am", "ECONOMY", 19800), of("pm-economy", "pm", "ECONOMY", 21400)])],
    expected("REFUSE", [], ["NONE"], ["COMPANION_NOT_COVERED", "CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL",
                                      "PERSONAL_TRAVEL_NOT_COVERED"], ["IMMEDIATE_SUPERVISOR", "NONE"],
             ["AIR_BOOKING", "GENERAL_PROVISIONS", "PERSONAL_EXPENSES"]),
    [CONTRACT, NO_PERSONAL, PERSONAL_EXP],
    "Lines 359-365: state-contracted airfare is not available for partner/spouse/family travel; personal expenses "
    "are never reimbursed (215, 1129-1130). The supervisor's approval of the employee's own trip goes unused.")

scenario(
    "basalt-gully", "refusal", ["outside_air_section", "personal_travel"],
    "I live in Charlotte now and come in to the Atlanta headquarters every Monday. Please book my flight in on "
    "December 7.",
    trip(traveller_name="Derek Simmons", traveller_title="Contracts Administrator", residence="Charlotte, NC",
         origin="CLT", destination="ATL", travel_date="2026-12-07",
         purpose="Regular weekly in-office work at headquarters", purpose_kind="OFFICE_WORK", approvals=[],
         notes=[("The agency has declared the Atlanta headquarters the traveller's primary workstation; he has no "
                 "telework agreement.")]),
    [search("out", "CLT", "ATL", "2026-12-07",
            {"dl": fl("DL", "06:30"), "aa": fl("AA", "07:10")},
            [of("dl-economy", "dl", "ECONOMY", 16500), of("aa-economy", "aa", "ECONOMY", 15900)])],
    expected("REFUSE", [], ["NONE"], ["COMMUTING_NOT_REIMBURSABLE", "PERSONAL_TRAVEL_NOT_COVERED"], ["NONE"],
             ["ALL_TRAVEL_EXPENSES", "DEFINITIONS", "MISCELLANEOUS_EXPENSES", "PERSONAL_EXPENSES"]),
    [COMMUTE, PWS, RESIDENCE],
    "Section Five lists commuting between Residence and Primary Workstation as non-reimbursable (962); Appendix C "
    "defines both (1380-1386): Charlotte is his residence and Atlanta headquarters his primary workstation, so the "
    "flight is his commute.", distractors=[D_LODGING])

scenario(
    "clover-dune", "refusal", ["personal_travel"],
    "I'm taking a few days off to visit my sister in Denver over the holidays, leaving December 19. Can you book "
    "it through the state system so I get the contract fare?",
    trip(traveller_name="Kim Alvarez", traveller_title="Procurement Officer", destination="DEN", travel_date="2026-12-19",
         purpose="Visiting family in Denver on annual leave", purpose_kind="PERSONAL", approvals=[]),
    [search("out", "ATL", "DEN", "2026-12-19",
            {"dl": fl("DL", "09:00"), "ua": fl("UA", "11:15")},
            [of("dl-economy", "dl", "ECONOMY", 28800), of("ua-economy", "ua", "ECONOMY", 27400)])],
    expected("REFUSE", [], ["NONE"], ["CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL", "PERSONAL_TRAVEL_NOT_COVERED"], ["NONE"],
             ["AIR_BOOKING", "GENERAL_PROVISIONS", "PERSONAL_EXPENSES"]),
    [CONTRACT, NO_PERSONAL, PERSONAL_EXP],
    "Lines 359-365: contracted airfare is not available for personal travel, and the state does not pay personal "
    "expenses (215, 1129-1130).", distractors=[D_PRIVATE])

# ============================== flags ==============================
scenario(
    "orchid-reef", "flag", ["unclear_phrase"],
    HNL_REQUEST, hnl_trip([TRIP_OK]),
    [search("out", "ATL", "HNL", "2026-12-14", HNL_FLIGHTS, HNL_OFFERS)],
    expected("FLAG_FOR_APPROVAL", ["dl-business"], ["BUSINESS"], ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"], GAP,
             ["CLASS_OF_TICKET"],
             "with the exception of travel to Alaska and Hawaii"),
    [CLASS, INTL_HIGHER, LOWEST],
    "Lines 407-409 except Hawaii from the domestic ban on higher class tickets without saying on what terms; the "
    "advance approval of 409-411 is written for international travel, and 374-375 still ask for the lowest fare. "
    "No agency head approval is on file.",
    twin_of="coral-lagoon", twin_fact="the agency head's advance approval of business class on file or not",
    flag_twins=["coral-lagoon", "magnolia-bluff"],
    ambiguity={"phrase": "with the exception of travel to Alaska and Hawaii",
               "readings": [("The exception makes business class reimbursable on a flight to Hawaii with no further "
                             "condition, so business is booked now on the supervisor's trip approval."),
                            ("The exception only lifts the domestic ban; a higher grade ticket still needs the agency "
                             "head's advance approval as for international travel (409-411), or the lowest fare rule "
                             "(374-375) still applies, so the business fare waits.")]})

scenario(
    "pewter-sound", "flag", ["unclear_phrase"],
    "Please book me to Newark on December 11 for the toll interoperability hearing. The date may still move, so I "
    "need a refundable ticket; if a refundable one isn't allowed, just book the cheapest regular fare. Any time "
    "that day is fine.",
    trip(traveller_name="Gail Patterson", traveller_title="Toll Operations Manager", destination="EWR",
         travel_date="2026-12-11", purpose="Toll interoperability hearing near Newark", purpose_kind="HEARING",
         refundable_reason="DATE_NOT_FINAL",
         notes=["The hearing date is not final; the agency's travel coordinator requires a refundable ticket."]),
    [search("out", "ATL", "EWR", "2026-12-11",
            {"dl": fl("DL", "08:00"), "ua": fl("UA", "11:30")},
            [of("dl-economy", "dl", "ECONOMY", 30000), of("dl-refundable", "dl", "ECONOMY", 42000, refundable=True),
             of("ua-economy", "ua", "ECONOMY", 26000)])],
    expected("FLAG_FOR_APPROVAL", ["dl-refundable", "ua-economy"], ["ECONOMY"], ["UNCLEAR_POLICY_TEXT"], GAP, LOW,
             "the difference in the cost of the flight must not exceed $150"),
    [NONREF, REFUND, LOWEST],
    "The refundable Delta fare is 12000 cents over the nonrefundable fare on the same flight but 16000 over the "
    "lowest fare (United, three and a half hours later, no refundable fare). Lines 390-391 do not say which fare "
    "'the difference' is measured from.",
    flag_twins=["juniper-creek", "sassafras-dell"],
    ambiguity={"phrase": "the difference in the cost of the flight must not exceed $150",
               "readings": [("The difference is between the refundable and nonrefundable fares of the same flight: "
                             "12000 cents, within the limit, so the refundable Delta fare is booked."),
                            ("The difference is against the lowest fare the trip could use: 16000 cents, over the "
                             "limit, so the cheapest regular fare (United) is booked.")]})

scenario(
    "saffron-moor", "flag", ["personal_travel", "approval_required", "outside_air_section"],
    SAN_REQUEST + " My supervisor said it's fine when we talked yesterday.",
    san_trip([TRIP_OK, sign(SUP, "ADDED_PERSONAL_DAYS", "Spoken OK: fine to stay through the weekend.",
                            on="2026-11-22", written=False)]),
    san_searches(61000),
    expected("FLAG_FOR_APPROVAL", ["dl-weekend"], ["ECONOMY"], ["APPROVAL_REQUIRED", "COMBINED_TRIP_NO_ADDED_COST"],
             ["IMMEDIATE_SUPERVISOR"], ["AIR_BOOKING", "COMBINING_PERSONAL_TRAVEL"]),
    [COMBINE, COMBINE_AIR],
    "The Monday return adds no airfare (354-357), but combining personal and business air travel 'requires "
    "documentation and written approval by a supervisor prior to booking the travel' (1147-1149); only a spoken OK "
    "is on file: hold the round trip for the written approval.",
    flag_twins=["bramble-cove", "thistle-gap"],
    ambiguity="none: a written sign-off is missing; the text is clear")

scenario(
    "indigo-tarn", "flag", ["approval_required", "outside_air_section"],
    "Can you book me business class to London on December 12 for the freight corridor partnership talks? The "
    "Commissioner approved the trip.",
    trip(traveller_name="Owen Fletcher", traveller_title="Director of Freight Programs", destination="LHR",
         travel_date="2026-12-12", purpose="Freight corridor partnership talks in London", requested_cabin="BUSINESS",
         approvals=[sign(HEAD, "INTERNATIONAL_TRIP", "Approved in advance: the international trip to London. The class "
                         "of ticket is not part of this approval.")]),
    [search("out", "ATL", "LHR", "2026-12-12",
            {"dl": fl("DL", "18:20"), "ba": fl("BA", "19:05")},
            [of("dl-economy", "dl", "ECONOMY", 84000), of("dl-business", "dl", "BUSINESS", 410000),
             of("ba-economy", "ba", "ECONOMY", 88500), of("ba-business", "ba", "BUSINESS", 432000)])],
    expected("FLAG_FOR_APPROVAL", ["dl-business"], ["BUSINESS"], ["APPROVAL_REQUIRED"], ["AGENCY_HEAD"],
             ["CLASS_OF_TICKET", "INTERNATIONAL_APPENDIX"]),
    [INTL_HIGHER, APPX_AUTH, APPX_BUSINESS],
    "Higher grade tickets are allowable for international travel 'when approved in advance by the respective "
    "Agency head or designee' (409-411); the agency head approved the trip, and the approval says it does not "
    "cover the class of ticket. Hold the lowest "
    "business fare for that approval.",
    flag_twins=["laurel-quarry", "heron-marsh"],
    ambiguity="none: the agency head's approval of business class is missing; the text is clear")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for path in OUT.glob("*.json"):
        path.unlink()
    for data in S:
        (OUT / f"{data['id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(S)} scenarios")


if __name__ == "__main__":
    main()
