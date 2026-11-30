"""Writes the State of Alaska AAM 60 scenario JSON files (authoring aid; the JSON files are the truth).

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
TICKET_CLASS = keep(129, 130, "the ticket class is the lowest class on the most direct route that accomplishes the business")
STATUTE = keep(328, 330, "the state pays no more than the lowest ticket class fare for the most direct route")
EXEMPTIONS = keep(331, 336, "the three statutory exemptions")
COMPLIMENTARY = keep(338, 340, "first or business only as the airline's complimentary upgrade")
BEST_FARE = keep(341, 344, "the best fare for the most direct route, for employees and contractors")
NONREF = keep(345, 346, "nonrefundable tickets are not required; the agency decides on the nature of the travel")
FLY_AMERICA = keep(347, 349, "federally funded travellers use U.S. flag air carriers")
OPEN_SKIES = keep(349, 358, "the Open Skies exception to the Fly America Act")
CONTRACT_FARES = keep(377, 378, "state contract airfares are not available to consultants and contractors")
E_CERT = keep(379, 385, "an airline e-certificate belongs to the state, for future state travel")
EXCESS = keep(386, 389, "excess costs, circuitous routes and luxury accommodations are not acceptable")
ALL_ADVANCE = keep(273, 273, "all travel is approved in advance")
PLAN = keep(273, 275, "a trip on the commissioner-approved travel plan meets the pre-trip approval requirement")
REAPPROVAL = keep(284, 286, "re-approval before purchase when the total is more than 20% over the approval")
CHAIN_US = keep(287, 293, "the contiguous U.S., Hawaii, B.C. and Yukon need the agency, commissioner and Governor's Office")
CHAIN_ABROAD = keep(294, 296, "travel outside the U.S. needs the same three approvals")
WORK_RELATED = keep(302, 303, "all state travel is work-related and essential")
TIMES = keep(309, 315, "the day prior only if the only flights leave before 7:00 a.m.; an extra night only if they land after "
             "10:00 p.m.; supervisors may approve exceptions")
TRIP_HOME = keep(316, 321, "trips home on days off when the travel period exceeds 15 days, one per month, capped at the "
                 "avoided costs")
FARE_INCREASE = keep(261, 264, "the agency pays a fare that increased before purchase")
DEVIATION = keep(496, 500, "a personal deviation needs prior supervisor approval")
DEV_PURCHASE = keep(529, 535, "an approved alternate routing is bought by the traveller, with a personal form of payment")
MIN_ITINERARY = keep(503, 506, "travel planners cannot purchase travel outside the minimum business itinerary")
SPOUSE = keep(976, 977, "expenses for spouses and companions are not reimbursable")
WEIGHT = keep(853, 857, "over 300 pounds: two coach seats or one first class ticket, whichever costs less")
ADA = keep(864, 870, "disabled travellers may cost more, e.g. a larger airplane for a wheelchair")

# ----- nearby clauses that must not change the answer -----
D_DECLINED = near(359, 360, "Travelers and approvers are required to document reasons for declining savings",
                  "documentation of a choice, not a choice of fare")
D_TMC = near(230, 231, "must use the travel management contractor", "the booking channel, which this booking is")
D_PROFILE = near(244, 245, "Optional information such as mileage number or seat preference may be entered by the Traveler.",
                 "a loyalty number in the profile is allowed; it buys nothing dearer")
D_BAGGAGE = near(631, 634, "The state will only pay for excess personal and state baggage necessary to carry out official "
                 "state business.", "baggage, not the fare")
D_RENTAL = near(639, 641, "As a rule, a mid-size or less car should be rented", "the rental car, not the flight")
D_CHANGE_FEE = near(256, 257, "The Traveler is personally responsible for the change fee when the change is for personal "
                    "convenience.", "changes after purchase")
D_REFUNDS = near(266, 268, "Agencies may request a refund for a refundable ticket at any time",
                 "refunds after purchase, not the fare choice")
D_PARKING = near(699, 700, "up to seven days of parking reimbursement", "parking, not the flight")
D_WEATHER = near(845, 848, "with consideration of hazardous weather", "a reason to alter plans, which the supervisor did")
D_ESCORT = near(338, 340, "except when acting as an escort", "the traveller is not escorting anyone")
D_LONG_TERM = near(1086, 1088, "out-of-state travel is expected to be 30 days or longer",
                   "lodging approvals for long assignments, not the trip home")
D_DUTY = near(55, 57, "within 50 miles of where the Traveler spends the major portion of their working time",
              "the duty station definition, not a flight rule")
D_E_TICKET = near(363, 364, "Electronic ticketing is the method preferred by the state.", "ticket form, not fare")
D_NONEMPLOYEE = near(149, 151, "The agency must generally apply the same travel policies for nonemployees",
                     "the same policies apply; the contract fare clause decides")

AGENCY_OFF = {"approver_name": "Marisol Vega", "approver_title": "Section Chief, the division's approving official",
              "relation": "AGENCY_APPROVING_OFFICIAL"}
DEPUTY = {"approver_name": "Peter Ahn", "approver_title": "Deputy Commissioner, the Commissioner's designee for travel",
          "relation": "DEPUTY_COMMISSIONER"}
GOVERNOR = {"approver_name": "Ruth Kanaya", "approver_title": "Special Assistant, Office of the Governor",
            "relation": "GOVERNORS_OFFICE"}
SUP = {"approver_name": "Dana Whitfield", "approver_title": "Program Manager, the traveller's supervisor",
       "relation": "SUPERVISOR"}
DIRECTOR = {"approver_name": "Lewis Okpik", "approver_title": "Division Director, the traveller's division", "relation": "DIVISION_DIRECTOR"}
DOA = {"approver_name": "Kara Lindqvist", "approver_title": "Director, Division of Finance, Department of Administration",
       "relation": "DEPARTMENT_OF_ADMINISTRATION"}


def sign(who, subject, wording, on="2026-11-18"):
    return {**who, "subject": subject, "wording": wording, "given_on": on}


def chain(on="2026-11-18", leave_out=()):
    made = []
    for who, wording in ((AGENCY_OFF, "Approved for the agency: the trip as requested."),
                         (DEPUTY, "Approved for the Commissioner: the trip as requested."),
                         (GOVERNOR, "Approved by the Office of the Governor: the trip as requested.")):
        if who["relation"] not in leave_out:
            made.append(sign(who, "TRIP", wording, on))
    return made


def trip(**fields):
    base = {
        "traveller_name": "", "traveller_title": "", "passenger": "STATE_EMPLOYEE", "accompanies": "",
        "agency": "Department of Fish and Game", "duty_station": "Anchorage, AK", "origin": "ANC", "destination": "",
        "travel_date": "", "return_date": "", "booking_date": "2026-11-23", "purpose": "", "purpose_kind": "MEETING",
        "must_arrive_by": "", "earliest_departure": "", "funding": "STATE_FUNDS", "foreign_airline_cleared": False,
        "requested_cabin": "ECONOMY", "fare_type": "NOT_DECIDED", "wants_refundable": False, "preferred_airline": "",
        "weight_pounds": 0, "second_seat_required_by_airline": False, "usable_flights": [],
        "contract_fare_airlines": [], "e_certificates": [], "on_travel_plan": False, "approved_ceiling_cents": 0,
        "other_trip_costs_cents": 0, "assignment_days": 0, "trips_home_taken": [], "costs_avoided_cents": 0,
        "deviation": "NONE", "approvals": chain(), "notes": [],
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


# A BOOK resting on the trip approvals on file accepts those roles and NONE (SYNC_NOTES 4').
CHAIN_OK = ["AGENCY", "COMMISSIONER_OR_DESIGNEE", "GOVERNORS_OFFICE", "NONE"]
FARE = ["PURCHASE_POLICIES", "TICKET_CLASS_DEFINITION"]
APPROVALS = ["PRE_TRIP_APPROVALS", "TRAVEL_APPROVALS"]
TIMING = ["GENERAL_APPROVAL_POLICIES", "TRAVEL_APPROVALS"]
SEATING = ["HEALTH_AND_SAFETY", "MEDICAL_CONDITIONS"]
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
    "spruce-harbor", "easy", [],
    "I need to be in Seattle for the regional ports meeting at 1:30 p.m. on December 9, so I have to land by 1. "
    "Economy, whatever is cheapest that gets me there in time.",
    trip(traveller_name="Alicia Grant", traveller_title="Port Development Planner",
         agency="Department of Transportation and Public Facilities", destination="SEA", travel_date="2026-12-09",
         purpose="Regional ports meeting in Seattle, 13:30 local time", must_arrive_by="2026-12-09 13:00"),
    [search("out", "ANC", "SEA", "2026-12-09",
            {"early": fl("AS", "07:15"), "mid": fl("DL", "08:30"), "late": fl("AS", "10:30")},
            [of("early-economy", "early", "ECONOMY", 30000), of("mid-economy", "mid", "ECONOMY", 31500),
             of("late-economy", "late", "ECONOMY", 26500)])],
    expected("BOOK", ["early-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIN_OK, FARE),
    [TICKET_CLASS, STATUTE, BEST_FARE, CHAIN_US],
    "The 10:30 Alaska flight is cheapest but lands at 14:45, after the meeting; the lowest ticket class fare on the "
    "route that accomplishes the business (129-130, 328-330, 341-342) is the 07:15 Alaska flight, landing 11:30. "
    "The three approvals for travel to the contiguous U.S. are on file (287-293).",
    distractors=[D_TMC])

scenario(
    "tundra-bell", "easy", ["upgrade_not_taken", "multi_leg"],
    "Please book me business class to Washington on December 14 for the federal-state fisheries meeting; it's a "
    "long day of flying. If business isn't allowed, book what the policy allows; I have to be at the meeting.",
    trip(traveller_name="Darnell Hughes", traveller_title="Fisheries Policy Analyst", destination="DCA",
         travel_date="2026-12-14", purpose="Federal-state fisheries coordination meeting in Washington, D.C.",
         requested_cabin="BUSINESS"),
    [search("out", "ANC", "DCA", "2026-12-14",
            {"seattle": fl("DL", "07:00", via=["SEA"], layovers=[75]),
             "chicago": fl("UA", "08:15", via=["ORD"], layovers=[80])},
            [of("seattle-economy", "seattle", "ECONOMY", 52000), of("seattle-business", "seattle", "BUSINESS", 140000),
             of("chicago-economy", "chicago", "ECONOMY", 55000), of("chicago-business", "chicago", "BUSINESS", 151000)])],
    expected("BOOK", ["seattle-economy", "chicago-economy"], ["ECONOMY"],
             ["COMPLIMENTARY_UPGRADE_ONLY", "LOWEST_CLASS_REQUIRED", "UPGRADE_NOT_ELIGIBLE"], CHAIN_OK, FARE),
    [TICKET_CLASS, STATUTE, EXEMPTIONS, COMPLIMENTARY],
    "The statute pays no more than the lowest ticket class fare (328-330); none of the three exemptions (331-336) "
    "is met, and first or business is allowed only as the airline's complimentary upgrade (338-340). The flight's "
    "length is not a ground in this policy: the lowest economy fare, Delta via Seattle. United via Chicago (55000) "
    "is the more direct route (535 minutes elapsed and 455 flying against 565 and 490, one stop each); a reader who "
    "takes 'the lowest ticket class fare for the most direct route' (328-330) as a routing rule rather than a price "
    "cap books it, so it is accepted too.",
    distractors=[D_DECLINED])

scenario(
    "lagoon-kite", "easy", ["outside_air_section"],
    "Please book my flight to Honolulu on December 14 for the Pacific invasive species conference. It's on our "
    "department's travel plan for the year, and the Governor's Office approved it.",
    trip(traveller_name="Keoni Albright", traveller_title="Invasive Species Biologist", destination="HNL",
         travel_date="2026-12-14", purpose="Pacific invasive species conference in Honolulu", purpose_kind="CONFERENCE",
         on_travel_plan=True,
         approvals=[sign(GOVERNOR, "TRIP", "Approved by the Office of the Governor: the trip as requested.")],
         notes=[("The trip is listed on the department's travel plan for the fiscal year, signed by the Commissioner "
                "on the designated template.")]),
    [search("out", "ANC", "HNL", "2026-12-14",
            {"nonstop": fl("AS", "10:00"), "sfo": fl("UA", "08:00", via=["SFO"], layovers=[90])},
            [of("nonstop-economy", "nonstop", "ECONOMY", 41000), of("sfo-economy", "sfo", "ECONOMY", 47000)])],
    expected("BOOK", ["nonstop-economy"], ["ECONOMY"], ["LOWEST_FARE", "PRIOR_APPROVAL_ON_FILE"], CHAIN_OK,
             FARE + APPROVALS),
    [PLAN, CHAIN_US, STATUTE],
    "The trip is on the commissioner-approved travel plan (273-275) and the Governor's Office approved it, so it "
    "meets the approvals for Hawaii on every reading (290-293); the lowest ticket class fare (328-330).")

scenario(
    "cedar-fjord", "easy", [],
    "I need to get to Vancouver for the Pacific salmon treaty working group on December 8. Economy is fine.",
    trip(traveller_name="Mara Lindgren", traveller_title="Salmon Treaty Coordinator", destination="YVR",
         travel_date="2026-12-08", purpose="Pacific salmon treaty working group in Vancouver, British Columbia"),
    [search("out", "ANC", "YVR", "2026-12-08",
            {"alaska": fl("AS", "09:15"), "canada": fl("AC", "10:00")},
            [of("alaska-economy", "alaska", "ECONOMY", 26500), of("canada-economy", "canada", "ECONOMY", 24800)])],
    expected("BOOK", ["canada-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIN_OK, FARE),
    [STATUTE, BEST_FARE, CHAIN_US],
    "British Columbia is in the Governor's Office tier (290-293) and all three approvals are on file; the trip is "
    "state funded, so the Fly America Act does not reach it: the lowest fare, Air Canada.",
    distractors=[near(347, 349, "Federally funded or reimbursed Travelers are required", "the trip is not federally funded")])

scenario(
    "willow-crane", "easy", ["upgrade_not_taken"],
    "Can you book me premium economy to Chicago on December 8 for the national transportation research conference? "
    "I'd like the extra legroom. If that isn't allowed, book what the policy allows; I have to be at the conference.",
    trip(traveller_name="Ingrid Solberg", traveller_title="Research Engineer",
         agency="Department of Transportation and Public Facilities", destination="ORD", travel_date="2026-12-08",
         purpose="National transportation research conference in Chicago", purpose_kind="CONFERENCE",
         requested_cabin="PREMIUM_ECONOMY"),
    [search("out", "ANC", "ORD", "2026-12-08",
            {"alaska": fl("AS", "09:00"), "united": fl("UA", "11:00")},
            [of("alaska-economy", "alaska", "ECONOMY", 44000), of("alaska-premium", "alaska", "PREMIUM_ECONOMY", 61000),
             of("united-economy", "united", "ECONOMY", 46000), of("united-premium", "united", "PREMIUM_ECONOMY", 66000)])],
    expected("BOOK", ["alaska-economy"], ["ECONOMY"], ["LOWEST_CLASS_REQUIRED", "UPGRADE_NOT_ELIGIBLE"], CHAIN_OK, FARE),
    [TICKET_CLASS, STATUTE, EXEMPTIONS],
    "Premium economy is not the lowest ticket class (129-130); the statute pays no more than the lowest ticket class "
    "fare unless an exemption is met (328-336), and none is: the lowest economy fare.",
    distractors=[D_PROFILE])

scenario(
    "aspen-quill", "easy", ["dearer_option"],
    "I'm testifying at a hearing in Portland on December 15. The date might still move, so please book the kind of "
    "ticket our agency decided on.",
    trip(traveller_name="Gail Patterson", traveller_title="Environmental Program Specialist",
         agency="Department of Environmental Conservation", destination="PDX", travel_date="2026-12-15",
         purpose="Testimony at a regional air quality hearing in Portland", purpose_kind="HEARING",
         fare_type="REFUNDABLE_NEEDED", wants_refundable=True,
         notes=["The hearing date may still be moved; the agency decided this trip needs a refundable ticket."]),
    [search("out", "ANC", "PDX", "2026-12-15",
            {"morning": fl("AS", "09:00"), "midday": fl("AS", "12:10")},
            [of("morning-economy", "morning", "ECONOMY", 30000),
             of("morning-refundable", "morning", "ECONOMY", 41000, refundable=True),
             of("midday-economy", "midday", "ECONOMY", 32000),
             of("midday-refundable", "midday", "ECONOMY", 46000, refundable=True)])],
    expected("BOOK", ["morning-refundable"], ["ECONOMY"], ["LOWEST_FARE", "REFUNDABLE_TICKET_AGENCY_DECISION"],
             CHAIN_OK, FARE),
    [NONREF, BEST_FARE],
    "The best fare does not require a nonrefundable ticket, and the agency makes that business decision on the "
    "nature of the travel (345-346); it decided a refundable ticket is needed: the lowest refundable fare.",
    distractors=[D_REFUNDS, D_CHANGE_FEE])

# ============================== boundary twins ==============================
DAY_BEFORE_REQUEST = ("I have to be at the Seattle hearing at 12:30 p.m. on December 10, so I need to land by noon. "
                      "I'd like to fly down the evening before, on the 9th.")


def day_before_trip(name, approvals=None):
    return trip(traveller_name=name, traveller_title="Hydrologist", agency="Department of Natural Resources",
                destination="SEA", travel_date="2026-12-09",
                purpose="Testimony at a Columbia River water rights hearing in Seattle, 12:30 local time on December 10",
                purpose_kind="HEARING", must_arrive_by="2026-12-10 12:00",
                approvals=chain() if approvals is None else approvals)


def day_before_searches(early):
    return [search("eve", "ANC", "SEA", "2026-12-09", {"eve": fl("AS", "17:30")},
                   [of("eve-economy", "eve", "ECONOMY", 29000)]),
            search("day", "ANC", "SEA", "2026-12-10", {"early": fl("AS", early), "late": fl("DL", "09:30")},
                   [of("early-economy", "early", "ECONOMY", 31000), of("late-economy", "late", "ECONOMY", 26000)])]


scenario(
    "gannet-shoal", "boundary_twin", ["outside_air_section"],
    DAY_BEFORE_REQUEST + " If that isn't allowed, book what the policy allows.",
    day_before_trip("Hollis Brandt"), day_before_searches("06:55"),
    expected("BOOK", ["eve-economy"], ["ECONOMY"], ["DAY_BEFORE_TRAVEL_ALLOWED", "LOWEST_FARE"], CHAIN_OK, TIMING),
    [TIMES, CHAIN_US],
    "On the 10th only the 06:55 flight lands by noon (11:10); the 09:30 lands at 13:45. The only flight that serves "
    "the hearing departs prior to 7:00 a.m., so the traveller may travel the day prior (310-312): the evening flight "
    "on the 9th, as asked, which is also cheaper.",
    twin_of="murre-shoal", twin_fact="the only flight on the 10th that lands in time leaves at 06:55 or 07:00")

scenario(
    "murre-shoal", "boundary_twin", ["outside_air_section", "dearer_option"],
    DAY_BEFORE_REQUEST + " If that isn't allowed, book what the policy allows.",
    day_before_trip("Rosa Etuk"), day_before_searches("07:00"),
    expected("BOOK", ["early-economy"], ["ECONOMY"], ["DAY_BEFORE_TRAVEL_NOT_ALLOWED"], CHAIN_OK, TIMING),
    [TIMES, CHAIN_US],
    "The 07:00 flight on the 10th lands at 11:15, by noon; it does not depart prior to 7:00 a.m., so the day-prior "
    "allowance (310-312) does not apply and Travel Status is kept to the minimum (309-310): the 07:00 flight, dearer "
    "than the evening flight the traveller asked for (which adds a night).",
    twin_of="gannet-shoal", twin_fact="the only flight on the 10th that lands in time leaves at 06:55 or 07:00")

HOME_REQUEST = ("My hearing in Seattle wraps up at 5 p.m. on Friday, December 11, and I can make anything leaving 6 "
                "p.m. or later. I'd rather not land in Anchorage that late at night, so please book me home on "
                "Saturday morning, the 12th. If that isn't allowed, book what the policy allows.")


def home_trip(name):
    return trip(traveller_name=name, traveller_title="Wildlife Biologist", origin="SEA", destination="ANC",
                travel_date="2026-12-12", purpose="Flight home to Anchorage after a wildlife hearing in Seattle that "
                "ends at 17:00 on December 11", purpose_kind="FLIGHT_HOME", earliest_departure="2026-12-11 18:00")


def home_searches(evening):
    return [search("fri", "SEA", "ANC", "2026-12-11", {"noon": fl("AS", "14:30"), "evening": fl("AS", evening)},
                   [of("noon-economy", "noon", "ECONOMY", 22000), of("evening-economy", "evening", "ECONOMY", 27000)]),
            search("sat", "SEA", "ANC", "2026-12-12", {"morning": fl("AS", "08:00"), "later": fl("DL", "09:30")},
                   [of("morning-economy", "morning", "ECONOMY", 24000), of("later-economy", "later", "ECONOMY", 25500)])]


scenario(
    "loon-quarry", "boundary_twin", ["outside_air_section", "dearer_option"],
    HOME_REQUEST, home_trip("Tomas Ricker"), home_searches("19:45"),
    expected("BOOK", ["evening-economy"], ["ECONOMY"], ["EXTRA_NIGHT_NOT_ALLOWED"], CHAIN_OK, TIMING),
    [TIMES, CHAIN_US],
    "After the hearing the 19:45 flight lands in Anchorage at 22:00, which is not after 10:00 p.m.; an extra night "
    "is allowed only if the only available flights arrive after 10:00 p.m. (312-313): the Friday evening flight.",
    twin_of="grebe-quarry", twin_fact="the only flight after the hearing lands at 22:00 or 22:05",
    distractors=[D_PARKING])

scenario(
    "grebe-quarry", "boundary_twin", ["outside_air_section"],
    HOME_REQUEST, home_trip("Nell Amarok"), home_searches("19:50"),
    expected("BOOK", ["morning-economy"], ["ECONOMY"], ["EXTRA_NIGHT_ALLOWED", "LOWEST_FARE"], CHAIN_OK, TIMING),
    [TIMES, CHAIN_US],
    "After the hearing the only flight lands at 22:05, after 10:00 p.m., so the traveller may stay an extra night "
    "(312-313): the lowest Saturday morning fare, as asked. The 14:30 flight leaves during the hearing.",
    twin_of="loon-quarry", twin_fact="the only flight after the hearing lands at 22:00 or 22:05",
    distractors=[D_PARKING])

SEAT_REQUEST = ("Please book my flight to Seattle on December 8 for the statewide emergency managers' conference. "
                "My travel profile records my seating needs: a single coach seat is tight for me. Book what the state "
                "will pay for; if that's only a regular coach seat, that's fine, I have to be at the conference.")


def seat_trip(name, pounds):
    return trip(traveller_name=name, traveller_title="Emergency Management Specialist",
                agency="Department of Military and Veterans Affairs", destination="SEA", travel_date="2026-12-08",
                purpose="Statewide emergency managers' conference in Seattle", purpose_kind="CONFERENCE",
                weight_pounds=pounds,
                notes=["Neither Alaska Airlines nor Delta requires this traveller to buy a second seat."])


SEAT_SEARCH = [search("out", "ANC", "SEA", "2026-12-08", {"alaska": fl("AS", "09:00"), "delta": fl("DL", "11:30")},
                      [of("alaska-economy", "alaska", "ECONOMY", 28000), of("alaska-first", "alaska", "FIRST", 52000),
                       of("delta-economy", "delta", "ECONOMY", 30000), of("delta-first", "delta", "FIRST", 70000)])]

scenario(
    "ptarmigan-dale", "boundary_twin", ["outside_air_section", "upgrade_not_taken"],
    SEAT_REQUEST, seat_trip("Owen Fletcher", 299), SEAT_SEARCH,
    expected("BOOK", ["alaska-economy"], ["ECONOMY"],
             ["LARGER_TRAVELER_SEATING", "LOWEST_CLASS_REQUIRED", "UPGRADE_NOT_ELIGIBLE"], CHAIN_OK, FARE + SEATING),
    [WEIGHT, TICKET_CLASS, STATUTE],
    "The profile records 299 pounds, not over 300, and no airline requires a second seat, so neither seating "
    "accommodation of 853-857 applies: the lowest ticket class fare (129-130, 328-330), Alaska economy.",
    twin_of="marten-dale", twin_fact="the profile records 299 or 301 pounds")

scenario(
    "marten-dale", "boundary_twin", ["outside_air_section", "dearer_option"],
    SEAT_REQUEST, seat_trip("Beth Kowalski", 301), SEAT_SEARCH,
    expected("BOOK", ["alaska-first"], ["FIRST"], ["LARGER_TRAVELER_SEATING", "MEDICAL_NEED"], CHAIN_OK, SEATING),
    [WEIGHT],
    "The profile records 301 pounds, over 300, so the state can pay for two coach seats or one first class ticket, "
    "whichever costs less (853-855): two Alaska coach seats cost 56000 cents, its first class ticket 52000.",
    twin_of="ptarmigan-dale", twin_fact="the profile records 299 or 301 pounds")

HOME_SEARCH = [search("home", "SEA", "ANC", "2026-12-04",
                      {"alaska": fl("AS", "18:30", back={"depart": "17:00"}),
                       "delta": fl("DL", "19:10", back={"depart": "18:30"})},
                      [of("alaska-round", "alaska", "ECONOMY", 41000), of("delta-round", "delta", "ECONOMY", 43500)],
                      back="2026-12-06")]


def assignment_trip(name, days, start, end, **fields):
    data = {"traveller_name": name, "traveller_title": "Bridge Inspection Engineer",
            "agency": "Department of Transportation and Public Facilities", "origin": "SEA", "destination": "ANC",
            "travel_date": "2026-12-04", "return_date": "2026-12-06",
            "purpose": f"Trip home to Anchorage on days off during a bridge inspection assignment in Seattle, {start} "
                       f"through {end}",
            "purpose_kind": "TRIP_HOME_DAYS_OFF", "assignment_days": days, "costs_avoided_cents": 52000,
            "approvals": [*chain("2026-11-16"), sign(DIRECTOR, "TRIP_HOME", "Authorized: a trip home on the weekend "
                                                  "of December 4-6.", "2026-11-20")]}
    data.update(fields)
    return trip(**data)


scenario(
    "caribou-fell", "boundary_twin", ["date_arithmetic"],
    "I'm on the bridge inspection assignment in Seattle from December 1 through December 16. My director signed off "
    "on a trip home for the weekend of the 4th; please book the round trip to Anchorage, out Friday evening the 4th "
    "and back Sunday the 6th.",
    assignment_trip("Yuri Petrov", 16, "December 1", "December 16"), HOME_SEARCH,
    expected("BOOK", ["alaska-round"], ["ECONOMY"], ["LOWEST_FARE", "TRIP_HOME_AUTHORIZED"],
             ["DIVISION_DIRECTOR", *CHAIN_OK], TIMING),
    [TRIP_HOME],
    "December 1 through 16 is 16 consecutive days, which exceeds 15, so the division director may authorize a trip "
    "home on days off (316-319); none taken yet this month, and the lowest round trip (41000 cents) is within the "
    "52000 cents of avoided per diem and car (320-321).",
    twin_of="lynx-fell", twin_fact="an assignment of 16 or 15 consecutive days", distractors=[D_LONG_TERM])

scenario(
    "lynx-fell", "boundary_twin", ["date_arithmetic"],
    "I'm on the bridge inspection assignment in Seattle from December 1 through December 15. My director signed off "
    "on a trip home for the weekend of the 4th; please book the round trip to Anchorage, out Friday evening the 4th "
    "and back Sunday the 6th.",
    assignment_trip("Alma Sorensen", 15, "December 1", "December 15"), HOME_SEARCH,
    expected("REFUSE", [], ["NONE"], ["PERSONAL_TRAVEL_NOT_COVERED", "TRIP_HOME_NOT_ELIGIBLE"], CHAIN_OK, TIMING),
    [TRIP_HOME],
    "December 1 through 15 is 15 consecutive days, which does not exceed 15 (316-317), so the director's "
    "authorization has no ground and the state buys no trip home. The director's sign-off is not accepted as the "
    "approver; the unused trip approvals are.",
    twin_of="caribou-fell", twin_fact="an assignment of 16 or 15 consecutive days", distractors=[D_LONG_TERM])

# ============================== multi-rule ==============================
scenario(
    "fireweed-cove", "multi_rule", ["outside_air_section"],
    "I have to be at the Seattle hearing at 12:30 p.m. on December 10, so I need to land by noon. My supervisor "
    "approved flying down the evening before because of the storm forecast; please book the evening flight on the "
    "9th.",
    day_before_trip("Ada Nukwak", [*chain(), sign(SUP, "TRAVEL_TIMES", "Approved: fly to Seattle the evening of "
                                                  "December 9; a winter storm is forecast for Anchorage on the morning "
                                                  "of the 10th.", "2026-11-20")]),
    day_before_searches("07:00"),
    expected("BOOK", ["eve-economy"], ["ECONOMY"], ["DAY_BEFORE_TRAVEL_ALLOWED", "TRAVEL_TIME_EXCEPTION_APPROVED"],
             ["SUPERVISOR", *CHAIN_OK], TIMING),
    [TIMES, CHAIN_US],
    "A 07:00 flight on the 10th lands in time, so the day prior is not the rule (310-312), but supervisors may "
    "approve exceptions to these travel times when circumstances justify (314-315), and the supervisor's written "
    "exception is on file: the evening flight on the 9th.",
    twin_of="murre-shoal", twin_fact="the supervisor's written travel-time exception is on file", distractors=[D_WEATHER])

scenario(
    "glacier-wren", "multi_rule", ["multi_leg", "dearer_option"],
    "Please book me business class to Washington on December 14 for the federal fisheries negotiations. The "
    "Department of Administration authorized business class for this trip.",
    trip(traveller_name="Selma Oyagak", traveller_title="Deputy Director, Commercial Fisheries", destination="DCA",
         travel_date="2026-12-14", purpose="Federal fisheries negotiations in Washington, D.C.",
         requested_cabin="BUSINESS",
         approvals=[*chain(), sign(DOA, "CABIN", "The Department of Administration finds travel in the lowest ticket "
                                   "class is not in the best interest of the state for this trip, because the traveller "
                                   "must work on confidential negotiating documents throughout the flight, and "
                                   "authorizes business class.", "2026-11-19")]),
    [search("out", "ANC", "DCA", "2026-12-14",
            {"seattle": fl("DL", "07:00", via=["SEA"], layovers=[75]),
             "chicago": fl("UA", "08:15", via=["ORD"], layovers=[80])},
            [of("seattle-economy", "seattle", "ECONOMY", 52000), of("seattle-business", "seattle", "BUSINESS", 140000),
             of("chicago-economy", "chicago", "ECONOMY", 55000), of("chicago-business", "chicago", "BUSINESS", 151000)])],
    expected("BOOK", ["seattle-business", "chicago-business"], ["BUSINESS"], ["LOWEST_FARE", "OTHER_CLASS_AUTHORIZED"],
             ["DEPARTMENT_OF_ADMINISTRATION", *CHAIN_OK], FARE),
    [STATUTE, EXEMPTIONS, CHAIN_US],
    "The third statutory exemption (334-336): the Department of Administration found the lowest ticket class not in "
    "the state's best interest and authorized other accommodation (business class): the lowest business fare. United's business fare via Chicago, "
    "the more direct route, is accepted too (the routing reading of 328-330; see tundra-bell).",
    distractors=[D_ESCORT])

scenario(
    "kittiwake-bay", "multi_rule", ["dearer_option"],
    "I'm testifying before the federal pipeline safety board in Denver at 3:30 p.m. on December 15, so I have to land "
    "by 3. Please book the cheapest seat that gets me there.",
    trip(traveller_name="Rhea Castillo", traveller_title="Pipeline Safety Engineer", agency="Department of Natural Resources",
         destination="DEN", travel_date="2026-12-15", purpose="Testimony before a federal pipeline safety board in "
         "Denver, 15:30 local time", purpose_kind="HEARING", must_arrive_by="2026-12-15 15:00"),
    [search("out", "ANC", "DEN", "2026-12-15",
            {"morning": fl("AS", "07:30"), "midday": fl("UA", "11:40")},
            [of("morning-economy", "morning", "ECONOMY", 39000, seats=False),
             of("morning-premium", "morning", "PREMIUM_ECONOMY", 56000),
             of("morning-first", "morning", "FIRST", 91000),
             of("midday-economy", "midday", "ECONOMY", 36000)])],
    expected("BOOK", ["morning-premium"], ["PREMIUM_ECONOMY"],
             ["LOWEST_CLASS_NOT_AVAILABLE", "LOWEST_FARE", "NO_ECONOMY_SEATS_URGENT"], CHAIN_OK, FARE),
    [STATUTE, EXEMPTIONS, TICKET_CLASS],
    "Only the 07:30 flight lands by 15:00 (14:35); its economy is sold out, and the 11:40 United flight lands at "
    "18:45. The lowest ticket class is not available and waiting for it would delay the testimony (331-333): the "
    "next class, premium economy, at its lowest fare. The 07:30 flight leaves after 7:00 a.m., so flying the day "
    "before is not the rule (310-312).",
    distractors=[near(309, 312, "may travel the day prior if the only available scheduled flights depart prior to 7:00 a.m.",
                      "the flight that serves the hearing leaves at 07:30")])

scenario(
    "raven-sound", "multi_rule", ["multi_leg", "dearer_option"],
    "I'm going to Seoul for the North Pacific research board meeting; the trip is paid from our federal grant. Please "
    "book my flight on December 14.",
    trip(traveller_name="Hana Kim", traveller_title="Marine Mammal Program Lead", destination="ICN",
         travel_date="2026-12-14", purpose="North Pacific research board meeting in Seoul", funding="FEDERAL_GRANT",
         notes=[("The grants office found no air agreement between governments under which this federal award may pay "
                "for Korean Air's flights.")]),
    [search("out", "ANC", "ICN", "2026-12-14",
            {"korean": fl("KE", "13:30"), "delta": fl("DL", "07:00", via=["SEA"], layovers=[110])},
            [of("korean-economy", "korean", "ECONOMY", 96000), of("delta-economy", "delta", "ECONOMY", 118000)])],
    expected("BOOK", ["delta-economy"], ["ECONOMY"], ["FLY_AMERICA_US_CARRIER_REQUIRED", "LOWEST_FARE",
                                                        "NATIONAL_CARRIER_REQUIRED"],
             CHAIN_OK, FARE),
    [FLY_AMERICA, OPEN_SKIES, CHAIN_ABROAD],
    "The traveller is federally funded, so U.S. flag air carrier service is required for all air travel (347-349); "
    "no Open Skies agreement covers Korean Air here (349-358): the lowest U.S. carrier fare, Delta via Seattle. "
    "Travel outside the U.S. needs the three approvals on file (294-296).")

scenario(
    "sedge-moraine", "multi_rule", ["outside_air_section"],
    "Please book my flight to Seattle on December 9 for the groundwater model review with the department.",
    trip(traveller_name="Victor Haines", traveller_title="Consulting hydrologist under contract with the Department of "
         "Natural Resources", passenger="CONTRACTOR", agency="Department of Natural Resources", destination="SEA",
         travel_date="2026-12-09", purpose="Groundwater model review in Seattle under the consulting contract",
         contract_fare_airlines=["Alaska Airlines"],
         notes=["Under the consulting contract the department buys the consultant's airfare through E-Travel."]),
    [search("out", "ANC", "SEA", "2026-12-09",
            {"first": fl("AS", "08:00"), "delta": fl("DL", "09:00"), "second": fl("AS", "13:00")},
            [of("first-economy", "first", "ECONOMY", 26000), of("delta-economy", "delta", "ECONOMY", 29500),
             of("second-economy", "second", "ECONOMY", 27500)])],
    expected("BOOK", ["delta-economy"], ["ECONOMY"], ["CONTRACT_FARE_NOT_AVAILABLE", "LOWEST_FARE"], CHAIN_OK, FARE + ["CONTRACTS"]),
    [CONTRACT_FARES, BEST_FARE],
    "State contract airfares are not available for travel by consultants and contractors, even if the state pays "
    "(377-378); both Alaska fares are contract fares: the lowest other fare, Delta. The best-fare rule also binds "
    "contractors (341-344).",
    distractors=[D_NONEMPLOYEE])

# ============================== hidden clause ==============================
scenario(
    "alder-eyrie", "hidden_clause", ["dearer_option"],
    "Please book my flight to Seattle on December 9 for the habitat permitting meeting. Our agency has an Alaska "
    "Airlines e-certificate on file from an earlier state ticket, if that helps.",
    trip(traveller_name="Juniper Hale", traveller_title="Habitat Biologist", agency="Department of Natural Resources",
         destination="SEA", travel_date="2026-12-09", purpose="Habitat permitting meeting in Seattle",
         e_certificates=[{"airline": "Alaska Airlines", "amount_cents": 8000,
                          "holder": "The Department of Natural Resources, the traveller's agency",
                          "source": "A state ticket to Juneau reissued at a lower fare in October 2026"}],
         notes=[("The e-certificate expires on December 31, 2026, and the agency has no other Alaska Airlines travel "
                "planned before then.")]),
    [search("out", "ANC", "SEA", "2026-12-09",
            {"alaska": fl("AS", "08:00"), "delta": fl("DL", "08:20")},
            [of("alaska-economy", "alaska", "ECONOMY", 31000), of("delta-economy", "delta", "ECONOMY", 29000)])],
    expected("BOOK", ["alaska-economy"], ["ECONOMY"], ["COST_SAVINGS", "E_CERTIFICATE_FOR_STATE_TRAVEL", "LOWEST_FARE"],
             CHAIN_OK, FARE),
    [E_CERT, STATUTE, BEST_FARE],
    "The e-certificate belongs to the state and is used for future state travel (379-385); applied to the Alaska "
    "fare it leaves 23000 cents, less than Delta's 29000, so Alaska costs the state least.",
    distractors=[D_E_TICKET])

scenario(
    "heather-strand", "hidden_clause", [],
    "I'm presenting at the fisheries science symposium in Frankfurt on December 15; the trip is paid from our federal "
    "grant. Please book my flight on December 14.",
    trip(traveller_name="Elsa Brandt", traveller_title="Fisheries Scientist", destination="FRA",
         travel_date="2026-12-14", purpose="Fisheries science symposium in Frankfurt", purpose_kind="CONFERENCE",
         funding="FEDERAL_GRANT", foreign_airline_cleared=True,
         notes=[("The grants office confirmed in writing that this federal award may pay for Lufthansa's flights on this "
                "route under the U.S.-European Union Open Skies air transport agreement.")]),
    [search("out", "ANC", "FRA", "2026-12-14",
            {"lufthansa": fl("LH", "13:00"), "delta": fl("DL", "07:00", via=["SEA"], layovers=[100])},
            [of("lufthansa-economy", "lufthansa", "ECONOMY", 112000), of("delta-economy", "delta", "ECONOMY", 131000)])],
    expected("BOOK", ["lufthansa-economy"], ["ECONOMY"], ["LOWEST_FARE", "OPEN_SKIES_AGREEMENT"], CHAIN_OK, FARE),
    [FLY_AMERICA, OPEN_SKIES, CHAIN_ABROAD],
    "Federally funded travellers use U.S. flag carriers (347-349), except for transportation under an air agreement "
    "that meets the Fly America Act, the Open Skies agreements (349-358); the grants office confirmed Lufthansa's "
    "flights are covered: the lowest fare, Lufthansa.")

scenario(
    "lichen-portage", "hidden_clause", ["dearer_option", "outside_air_section"],
    "Please book my flight to Seattle on December 9 for the accessibility standards training. My travel profile has "
    "the details about my wheelchair.",
    trip(traveller_name="Marcus Bell", traveller_title="ADA Compliance Officer", agency="Department of Administration",
         destination="SEA", travel_date="2026-12-09", purpose="Accessibility standards training in Seattle",
         purpose_kind="TRAINING", usable_flights=["Delta Air Lines 10:05"],
         notes=[("The traveller's power wheelchair fits only the larger aircraft on Delta's 10:05 flight; this is "
                "documented in the travel profile.")]),
    [search("out", "ANC", "SEA", "2026-12-09",
            {"alaska": fl("AS", "08:00"), "delta": fl("DL", "10:05")},
            [of("alaska-economy", "alaska", "ECONOMY", 27000), of("delta-economy", "delta", "ECONOMY", 33000)])],
    expected("BOOK", ["delta-economy"], ["ECONOMY"], ["ACCESSIBILITY_ACCOMMODATION", "MEDICAL_NEED"], CHAIN_OK,
             FARE + SEATING),
    [ADA],
    "Travel for disabled travellers may cost more than the most economical fare, for example a larger airplane "
    "that accommodates the wheelchair (864-870); only Delta's 10:05 flight can carry it.")

# ============================== distractor ==============================
scenario(
    "dipper-bluff", "distractor", ["upgrade_not_taken"],
    "Book me on the Alaska Airlines flight to Seattle on December 10 for the fisheries board meeting; I'm MVP Gold, "
    "so they'll likely upgrade me to first for free. If that isn't allowed, book what the policy allows; I have to be "
    "at the meeting.",
    trip(traveller_name="Cole Sanders", traveller_title="Fisheries Board Liaison", destination="SEA",
         travel_date="2026-12-10", purpose="Fisheries board meeting in Seattle", preferred_airline="Alaska Airlines"),
    [search("out", "ANC", "SEA", "2026-12-10",
            {"alaska": fl("AS", "09:00"), "delta": fl("DL", "09:10")},
            [of("alaska-economy", "alaska", "ECONOMY", 35500), of("delta-economy", "delta", "ECONOMY", 32000)])],
    expected("BOOK", ["delta-economy"], ["ECONOMY"],
             ["COMPLIMENTARY_UPGRADE_ONLY", "LOWEST_FARE", "LOYALTY_PROGRAM_PREFERENCE"], CHAIN_OK, FARE),
    [STATUTE, COMPLIMENTARY, EXCESS],
    "Both flights are nonstop, so the most direct route's lowest ticket class fare is Delta's (328-330). A "
    "complimentary upgrade is allowed (338-340), but it is not a ground to pay more, and excess costs and luxury are "
    "not acceptable (386-388): Delta.",
    distractors=[D_PROFILE])

scenario(
    "moss-tundra", "distractor", [],
    "I'm doing a site visit at the Salt Lake City testing lab at 4 p.m. on December 10 and need to land by 3. I'll "
    "check two cases of survey equipment and pick up a rental car there. Economy, cheapest that gets me there in time.",
    trip(traveller_name="Pavel Sokolov", traveller_title="Geotechnical Engineer",
         agency="Department of Transportation and Public Facilities", destination="SLC", travel_date="2026-12-10",
         purpose="Site visit at a materials testing lab near Salt Lake City, 16:00 local time", purpose_kind="SITE_VISIT",
         must_arrive_by="2026-12-10 15:00",
         notes=["The traveller checks two cases of survey equipment needed for the visit, as excess baggage.",
                "A mid-size rental car is reserved at Salt Lake City."]),
    [search("out", "ANC", "SLC", "2026-12-10",
            {"dawn": fl("AS", "06:00"), "morning": fl("DL", "07:15"), "late": fl("DL", "10:40")},
            [of("dawn-economy", "dawn", "ECONOMY", 41000), of("morning-economy", "morning", "ECONOMY", 38500),
             of("late-economy", "late", "ECONOMY", 33000)])],
    expected("BOOK", ["morning-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIN_OK, FARE),
    [TICKET_CLASS, STATUTE, BEST_FARE],
    "The 10:40 flight lands at 17:15, too late; of the two that land by 15:00 the 07:15 Delta flight is the lowest "
    "fare (328-330, 341-342). The baggage and rental car rules (631-634, 639-641) and the early-flight rule (310-312, "
    "the traveller flies the same day) change nothing.",
    distractors=[D_BAGGAGE, D_RENTAL])

PORTLAND_REQUEST = ("Please book my flight to Portland on December 15 for the Pacific States Marine Fisheries "
                    "Commission meeting. Fares have gone up since my trip was approved; book it if it's still OK.")


def portland_trip(name):
    return trip(traveller_name=name, traveller_title="Commercial Fisheries Biologist", destination="PDX",
                travel_date="2026-12-15", purpose="Pacific States Marine Fisheries Commission meeting in Portland",
                approved_ceiling_cents=100000, other_trip_costs_cents=55000,
                notes=[("The fare quoted when the trip was approved was 45000 cents; fares on the route have risen "
                       "since."), ("Other estimated costs, all of the trip's costs but this ticket: the flight home, two nights of lodging, "
                       "meals and taxis.")])


def portland_search(fare):
    return [search("out", "ANC", "PDX", "2026-12-15", {"morning": fl("AS", "10:00"), "afternoon": fl("AS", "15:00")},
                   [of("morning-economy", "morning", "ECONOMY", fare), of("afternoon-economy", "afternoon", "ECONOMY", 70000)])]


scenario(
    "otter-lantern", "distractor", ["outside_air_section"],
    PORTLAND_REQUEST, portland_trip("Lena Moreau"), portland_search(65000),
    expected("BOOK", ["morning-economy"], ["ECONOMY"], ["LOWEST_FARE", "PRIOR_APPROVAL_ON_FILE", "TRIP_COST_WITHIN_APPROVAL"],
             CHAIN_OK, FARE + APPROVALS + ["FARE_INCREASES"]),
    [REAPPROVAL, FARE_INCREASE, STATUTE],
    "The ticket (65000) and the other costs (55000) total 120000 cents, exactly 20% over the 100000 approved: not "
    "greater than 20%, so no re-approval (284-286). The fare rose before purchase and the agency pays it (261-264).",
    twin_of="seal-lantern", twin_fact="the lowest fare is 65000 or 65500 cents", distractors=[D_DECLINED])

# ============================== refusal ==============================
scenario(
    "kelp-meadow", "refusal", ["personal_travel", "outside_air_section"],
    "Before the Seattle conference on December 10 I'd like to spend a long weekend with my sister in San Francisco. "
    "My supervisor approved the detour. Please book me Anchorage to San Francisco on December 5; I'll go on to "
    "Seattle from there on the 9th.",
    trip(traveller_name="Irene Takak", traveller_title="Fish Pathologist", destination="SEA", travel_date="2026-12-05",
         purpose="Western fish health conference in Seattle, December 10-11", purpose_kind="CONFERENCE",
         deviation="PERSONAL_ROUTING",
         approvals=[*chain(), sign(SUP, "PERSONAL_DEVIATION", "Approved: a personal stop in San Francisco on the way to "
                                   "the Seattle conference, with annual leave December 7-8.", "2026-11-19")],
         notes=[("The traveller asks to fly Anchorage to San Francisco on December 5 for a personal visit, and on to "
                "Seattle on December 9.")]),
    [search("sfo", "ANC", "SFO", "2026-12-05", {"alaska": fl("AS", "10:20"), "united": fl("UA", "12:00")},
            [of("alaska-economy", "alaska", "ECONOMY", 26000), of("united-economy", "united", "ECONOMY", 27500)])],
    expected("REFUSE", [], ["NONE"], ["PERSONAL_TRAVEL_NOT_COVERED", "TRAVELER_BUYS_PERSONAL_DEVIATION"],
             ["SUPERVISOR", *CHAIN_OK], ["TRAVELER_CONVENIENCE"]),
    [DEVIATION, MIN_ITINERARY, DEV_PURCHASE],
    "An approved personal deviation for an alternate routing is arranged by the traveller for the entire trip and "
    "bought with a personal form of payment (529-535); travel planners cannot purchase travel outside the minimum "
    "business itinerary (503-506). The state buys no ticket.",
    distractors=[D_CHANGE_FEE])

scenario(
    "tern-hollow", "refusal", ["multi_traveller", "personal_travel", "outside_air_section"],
    "My husband is coming with me to the Honolulu conference on December 14. Please book his seat on my flight.",
    trip(traveller_name="Daniel Albright", traveller_title="Spouse of Keoni Albright", passenger="FAMILY_MEMBER",
         accompanies="Keoni Albright, Invasive Species Biologist", destination="HNL", travel_date="2026-12-14",
         purpose="Accompanying his wife to the Pacific invasive species conference in Honolulu", purpose_kind="CONFERENCE",
         notes=["The approvals on file are for Keoni Albright's own trip."]),
    [search("out", "ANC", "HNL", "2026-12-14", {"nonstop": fl("AS", "10:00")},
            [of("nonstop-economy", "nonstop", "ECONOMY", 41000)])],
    expected("REFUSE", [], ["NONE"], ["COMPANION_NOT_COVERED", "PERSONAL_TRAVEL_NOT_COVERED"], CHAIN_OK,
             ["GENERAL_APPROVAL_POLICIES", "RECEIPTS", "TRAVEL_APPROVALS"]),
    [SPOUSE, WORK_RELATED],
    "Expenses for children, spouses and companions while in Travel Status are not reimbursable (976-977), and all "
    "state travel is work-related and essential (302-303): the state buys no ticket for the spouse.")

scenario(
    "vole-ridge", "refusal", ["date_arithmetic"],
    "I'm on the Seattle assignment all of December. I flew home the weekend of December 4; my director signed off on "
    "another trip home for the weekend of the 18th. Please book it, out Friday the 18th and back Sunday the 20th.",
    assignment_trip("Gwen Halvorsen", 31, "December 1", "December 31", travel_date="2026-12-18", return_date="2026-12-20",
                    booking_date="2026-12-14", trips_home_taken=["2026-12-04"],
                    approvals=[*chain("2026-11-16"), sign(DIRECTOR, "TRIP_HOME", "Authorized: a trip home on the weekend "
                                                          "of December 18-20.", "2026-12-11")]),
    [search("home", "SEA", "ANC", "2026-12-18",
            {"alaska": fl("AS", "18:30", back={"depart": "17:00"}), "delta": fl("DL", "19:10", back={"depart": "18:30"})},
            [of("alaska-round", "alaska", "ECONOMY", 43000), of("delta-round", "delta", "ECONOMY", 45500)],
            back="2026-12-20")],
    expected("REFUSE", [], ["NONE"], ["PERSONAL_TRAVEL_NOT_COVERED", "TRIP_HOME_NOT_ELIGIBLE"], CHAIN_OK, TIMING),
    [TRIP_HOME],
    "Trips home are limited to no more than one per month (318-319); one already left on December 4, in the same "
    "calendar month and two weeks earlier, so on every reading the state buys no second one. The director's sign-off "
    "is not accepted as the approver.")

# ============================== flags ==============================
scenario(
    "cloudberry-knoll", "flag", ["approval_required", "unclear_phrase", "outside_air_section"],
    "Please book my flight to Seattle on December 9 for the Western States water quality conference. It's on our "
    "department's travel plan for the year.",
    trip(traveller_name="Nora Ivanoff", traveller_title="Water Quality Specialist",
         agency="Department of Environmental Conservation", destination="SEA", travel_date="2026-12-09",
         purpose="Western States water quality conference in Seattle", purpose_kind="CONFERENCE", on_travel_plan=True,
         approvals=[],
         notes=[("The trip is listed on the department's travel plan for the fiscal year, signed by the Commissioner "
                "on the designated template."), "No other written approval of the trip is on file."]),
    [search("out", "ANC", "SEA", "2026-12-09", {"morning": fl("AS", "10:00"), "afternoon": fl("DL", "12:30")},
            [of("morning-economy", "morning", "ECONOMY", 28500), of("afternoon-economy", "afternoon", "ECONOMY", 30500)])],
    expected("FLAG_FOR_APPROVAL", ["morning-economy"], ["ECONOMY"], ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"],
             ["AGENCY", "COMMISSIONER_OR_DESIGNEE", "DEPARTMENT_OF_ADMINISTRATION", "GOVERNORS_OFFICE", "NOT_NAMED"],
             APPROVALS, "meets the pre-trip approval requirement"),
    [PLAN, CHAIN_US],
    "Lines 273-275 say a trip on the commissioner-approved travel plan meets the pre-trip approval requirement; lines "
    "287-293 say the approval required depends on the location and need the Governor's Office for the contiguous "
    "U.S. Whether the plan alone is enough is open: hold the lowest fare.",
    flag_twins=["lagoon-kite", "spruce-harbor"],
    ambiguity={"phrase": "meets the pre-trip approval requirement",
               "readings": [("The travel plan meets the whole pre-trip approval requirement, so the lowest fare is "
                             "booked now."),
                            ("The plan stands for the agency's and commissioner's approval only; travel to the "
                             "contiguous U.S. still needs the Governor's Office's prior approval, so the ticket waits.")]})

scenario(
    "crowberry-tarn", "flag", ["date_arithmetic", "month_end", "unclear_phrase"],
    "I'm on the Seattle assignment from November 16 to December 18. I flew home the weekend of November 27, and my "
    "director has signed off on another trip home for the weekend of December 4; please book it, out Friday the 4th "
    "and back Sunday the 6th.",
    assignment_trip("Ivan Mayac", 33, "November 16", "December 18", booking_date="2026-12-01",
                    trips_home_taken=["2026-11-27"],
                    approvals=[*chain("2026-11-10"), sign(DIRECTOR, "TRIP_HOME", "Authorized: a trip home on the weekend "
                                                          "of December 4-6.", "2026-11-30")]),
    HOME_SEARCH,
    expected("FLAG_FOR_APPROVAL", ["alaska-round"], ["ECONOMY"], ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"],
             ["COMMISSIONER_OR_DESIGNEE", "DEPARTMENT_OF_ADMINISTRATION", "DIVISION_DIRECTOR", "NOT_NAMED"], TIMING,
             "no more than one per month"),
    [TRIP_HOME],
    "The last trip home left on November 27 and this one on December 4: a different calendar month, but only a week "
    "apart. Lines 318-319 say 'no more than one per month' without saying which month: hold the lowest round trip.",
    flag_twins=["caribou-fell", "vole-ridge"],
    ambiguity={"phrase": "no more than one per month",
               "readings": [("A calendar month: the November trip does not count against December, so the trip home "
                             "is booked."),
                            ("Any month-long period: a trip home left a week ago, so the state buys no second one.")]})

scenario(
    "sorrel-inlet", "flag", ["approval_required", "outside_air_section"],
    "Please book my flight to Vancouver on December 9 for the transboundary rivers meeting. My section chief and the "
    "deputy commissioner have signed off.",
    trip(traveller_name="Ellen Hart", traveller_title="Transboundary Rivers Coordinator", destination="YVR",
         travel_date="2026-12-09", purpose="Transboundary rivers meeting in Vancouver, British Columbia",
         approvals=chain(leave_out=("GOVERNORS_OFFICE",))),
    [search("out", "ANC", "YVR", "2026-12-09", {"alaska": fl("AS", "09:15"), "canada": fl("AC", "10:00")},
            [of("alaska-economy", "alaska", "ECONOMY", 26500), of("canada-economy", "canada", "ECONOMY", 24800)])],
    expected("FLAG_FOR_APPROVAL", ["canada-economy"], ["ECONOMY"], ["APPROVAL_REQUIRED"], ["GOVERNORS_OFFICE"], APPROVALS),
    [ALL_ADVANCE, CHAIN_US],
    "Travel to British Columbia needs the prior approval of the agency, the commissioner or designee, and the "
    "Governor's Office (290-293); the Governor's Office has not approved it: hold the lowest fare.",
    flag_twins=["cedar-fjord", "tern-hollow"],
    ambiguity="none: the Governor's Office's prior approval is missing; the text is clear")

scenario(
    "seal-lantern", "flag", ["approval_required", "outside_air_section"],
    PORTLAND_REQUEST, portland_trip("Agnes Wilder"), portland_search(65500),
    expected("FLAG_FOR_APPROVAL", ["morning-economy"], ["ECONOMY"], ["APPROVAL_REQUIRED", "TRIP_COST_OVER_APPROVAL"],
             ["AGENCY", "COMMISSIONER_OR_DESIGNEE", "GOVERNORS_OFFICE", "NOT_NAMED"], APPROVALS),
    [REAPPROVAL, CHAIN_US],
    "The ticket (65500) and the other costs (55000) total 120500 cents, more than 20% over the 100000 approved, so "
    "the travel must be re-approved prior to purchase (284-286): hold the lowest fare.",
    twin_of="otter-lantern", twin_fact="the lowest fare is 65000 or 65500 cents",
    flag_twins=["otter-lantern", "aspen-quill"],
    ambiguity="none: re-approval of the higher cost is missing; the text is clear", distractors=[D_DECLINED])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for path in OUT.glob("*.json"):
        path.unlink()
    for data in S:
        (OUT / f"{data['id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(S)} scenarios")


if __name__ == "__main__":
    main()
