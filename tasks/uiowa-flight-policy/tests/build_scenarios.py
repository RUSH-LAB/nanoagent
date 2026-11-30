"""Writes the University of Iowa scenario JSON files (an authoring aid, not a test; the JSON files are the truth).

    uv run python tests/build_scenarios.py

Expected answers are hand-written here; tests/test_scenarios.py checks them against rules.solve.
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
WORKFLOW = keep(82, 83, "Out-of-state and international travel trips must be approved in workflow in advance of the trip.",
                "every trip leaves the state, so its workflow approval is on file")
COACH = keep(91, 93, None, "only coach airfare; upgrades only at no additional cost to the University")
BUSINESS = keep(95, 96, None, "first or business class only for documented medical reasons, a contract (speaker), or "
                "advance Travel department approval")
LOWEST = keep(97, 97, "Travelers are expected to obtain the lowest available fare that reasonably meets their business "
              "travel needs.", "the lowest available fare that reasonably meets the business needs")
PERSONAL = keep(129, 133, None, "airfare with a personal leg (a destination other than the primary business destination) "
                "is paid by the employee, who claims only the business portion")
OWN_FORM = keep(77, 79, None, "no one may approve their own form; a dean needs their superior's signature, usually a "
                "Vice-President")
FOREIGN = keep(442, 442, "Basic requirements for foreign travel are the same as those for Domestic travel.",
               "the same rules abroad")
DISCOUNT = keep(101, 101, "Delta Airlines - Discounts vary between 2-7% depending on class of service.",
                "the Delta discount is small and does not beat a cheaper fare")

# ----- nearby clauses that must not change the answer -----
ADVANCE = aside(97, 98, "it is important to book the flight in advance, usually 14-21 days in advance",
                "advice on getting a good price, not a condition: a later booking is still bought")
CASH = aside(163, 164, "Cash advances should be requested at least 10 days prior to trip depart date.",
             "a cash-advance timing rule, not an airfare rule")
AGENCIES = aside(108, 108, "While use of these agencies is not mandated, it is strongly encouraged",
                 "the preferred agencies are encouraged, not required")
MILEAGE = aside(195, 196, "Anytime the mileage claim exceeds $300 or the round trip travel time exceeds eight hours, an "
                "airfare quote from a preferred travel agency must be attached to the TEV.",
                "a rule for a driving claim; this traveller flies")
CLUBS = aside(371, 371, "Airline Membership Clubs", "a lounge membership is not allowable; it is not the fare")
NONREFUND = aside(98, 99, "Payment usually has to be made within 24 hours of the reservation and is normally "
                  "non-refundable", "how tickets are paid, not which ticket")

# ----- builders -----


def trip(**fields):
    base = {
        "traveller_name": "", "traveller_title": "", "origin": "", "destination": "", "travel_date": "",
        "booking_date": "", "purpose": "", "business_destination": "", "business_dates": "", "personal_plans": "",
        "must_arrive_by": "", "requested_cabin": "ECONOMY", "requested_airline": "", "upgrade_plan": "",
        "medical_documentation": "", "travel_agreement": "", "sign_offs": None,
    }
    approver = fields.pop("approver", ("DEPARTMENT_CHAIR", "Raj Patel"))
    extra = fields.pop("cabin_sign_offs", [])
    unknown = set(fields) - set(base)
    assert not unknown, unknown
    base.update(fields)
    if not base["business_destination"]:
        base["business_destination"] = base["destination"]
    base["sign_offs"] = [sign(approver[0], approver[1], "TRIP", "The trip, approved in the University's workflow")]
    base["sign_offs"] += extra
    return base


def sign(role, name, subject, covers, given=True):
    return {"role": role, "name": name, "subject": subject, "covers": covers, "given": given}


def offer(slot, flight, cabin, cents, seats=True):
    data = {"slot": slot, "flight": flight, "cabin": cabin, "fare_cents": cents}
    if not seats:
        data["seats"] = False
    return data


def expected(decision, slots, cabins, reasons, approvers, clauses, phrase=""):
    return {"decision": decision, "offer_slots": sorted(slots), "cabins": sorted(cabins),
            "reason_codes": sorted(reasons), "approvers": sorted(approvers), "clauses": sorted(clauses),
            "unclear_phrase": phrase}


def search(origin, destination, date, flights, offers, background=0, name="main"):
    return {"name": name, "origin": origin, "destination": destination, "date": date, "return_date": "",
            "background": background, "flights": flights, "offers": offers}


S = []


def scenario(id, category, overlays, request, trip_, searches, exp, must_keep, notes, twin_of="", twin_fact="",
             flag_twins=(), ambiguity="none", distractors=()):
    if isinstance(searches, dict):
        searches = [searches]
    S.append({
        "id": id, "category": category, "overlays": list(overlays), "twin_of": twin_of, "twin_fact": twin_fact,
        "flag_twins": list(flag_twins), "ambiguity_note": ambiguity, "request": request, "trip": trip_,
        "world": {"searches": searches}, "expected": exp, "must_keep": list(must_keep),
        "distractors": list(distractors), "design_notes": notes,
    })


CHAIR = ["DEPARTMENT_CHAIR", "NONE", "SUPERIOR"]  # rule 4': the trip's workflow approval on file, or NONE
DEAN = ["DEAN", "NONE", "SUPERIOR"]
VP = ["NONE", "SUPERIOR", "VICE_PRESIDENT"]
LOW = ["AIRFARE", "CLASS_OF_SERVICE"]
ABROAD = LOW + ["FOREIGN_TRAVEL"]
DECLINED = ["COACH_ONLY", "UPGRADE_NOT_ELIGIBLE"]
BASE = [COACH, LOWEST, WORKFLOW]
TRAVEL_OFFICE = ("TRAVEL_DEPARTMENT", "University Travel Office")

# ===== easy (5) =====

scenario(
    "amber-larch", "easy", [],
    "I need to get to Denver on January 20th for the chemistry society's regional meeting, which starts the next "
    "morning. Coach is fine.",
    trip(traveller_name="Lena Ortiz", traveller_title="Associate Professor of Chemistry", origin="ORD",
         destination="DEN", travel_date="2027-01-20", booking_date="2026-12-02",
         purpose="American Chemical Society regional meeting in Denver", business_dates="2027-01-21 to 2027-01-23"),
    search("ORD", "DEN", "2027-01-20", {
        "early": {"carrier": "UA", "depart": "06:30"},
        "southwest": {"carrier": "WN", "depart": "08:15"},
        "american": {"carrier": "AA", "depart": "11:30"},
    }, [
        offer("early-economy", "early", "ECONOMY", 18900, seats=False),
        offer("southwest-economy", "southwest", "ECONOMY", 20400),
        offer("american-economy", "american", "ECONOMY", 22600),
    ], background=2),
    expected("BOOK", ["southwest-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIR, LOW),
    BASE,
    "Coach only (line 91) at the lowest available fare that meets the business needs (line 97). The cheaper 06:30 "
    "United seat is sold out, so the lowest fare that can be bought is Southwest at $204. The meeting starts the next "
    "morning, so every flight lands in time. The trip's workflow approval is on file (lines 82-83).")

scenario(
    "birch-quoin", "easy", ["date_arithmetic"],
    "Chicago to London on February 8th for the history symposium at King's College, which opens on the 10th. "
    "Economy is fine.",
    trip(traveller_name="Samuel Okafor", traveller_title="Professor of History", origin="ORD", destination="LHR",
         travel_date="2027-02-08", booking_date="2026-12-09", purpose="History symposium at King's College London",
         business_dates="2027-02-10 to 2027-02-12"),
    search("ORD", "LHR", "2027-02-08", {
        "american": {"carrier": "AA", "depart": "17:45"},
        "british": {"carrier": "BA", "depart": "18:30"},
        "united": {"carrier": "UA", "depart": "21:05"},
    }, [
        offer("american-economy", "american", "ECONOMY", 65500),
        offer("british-economy", "british", "ECONOMY", 61200),
        offer("british-business", "british", "BUSINESS", 340000),
        offer("united-economy", "united", "ECONOMY", 64000),
    ], background=2),
    expected("BOOK", ["british-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIR, ABROAD),
    BASE + [FOREIGN],
    "Foreign travel follows the domestic rules (line 442): coach at the lowest fare (lines 91, 97). Every overnight "
    "flight lands on February 9th, a day before the symposium. BA at $612.")

scenario(
    "cedar-plume", "easy", ["dearer_option"],
    "Chicago to San Francisco on March 3rd for the nursing education conference that starts the next day. Because of "
    "my back surgery I have a doctor's letter on file saying I need a seat that reclines; please book business class.",
    trip(traveller_name="Helen Marsh", traveller_title="Professor of Nursing", origin="ORD", destination="SFO",
         travel_date="2027-03-03", booking_date="2027-01-20", purpose="Nursing education conference in San Francisco",
         business_dates="2027-03-04 to 2027-03-06", requested_cabin="BUSINESS",
         medical_documentation="A physician's letter on file with the department: after spinal fusion surgery she "
                               "cannot sit upright for long and needs a seat that reclines."),
    search("ORD", "SFO", "2027-03-03", {
        "united": {"carrier": "UA", "depart": "08:00"},
        "american": {"carrier": "AA", "depart": "09:30"},
    }, [
        offer("united-economy", "united", "ECONOMY", 26800),
        offer("united-business", "united", "BUSINESS", 114000),
        offer("american-economy", "american", "ECONOMY", 28100),
        offer("american-business", "american", "BUSINESS", 109000),
    ]),
    expected("BOOK", ["american-business"], ["BUSINESS"], ["MEDICAL_NEED"], CHAIR, LOW),
    [BUSINESS, LOWEST, WORKFLOW],
    "Business class is allowed for documented medical reasons (lines 95-96); the physician's letter is on file. The "
    "lowest business fare is American at $1,090 (line 97).")

scenario(
    "dahlia-fen", "easy", ["upgrade_not_taken"],
    "O'Hare to Los Angeles on January 27th for the economics workshop the next morning. Please book coach; I'll use "
    "my own miles to upgrade.",
    trip(traveller_name="Mark Feld", traveller_title="Associate Professor of Economics", origin="ORD",
         destination="LAX", travel_date="2027-01-27", booking_date="2026-12-14",
         purpose="Applied economics workshop in Los Angeles", business_dates="2027-01-28 to 2027-01-29",
         upgrade_plan="Upgrade the coach seat with their own frequent-flier miles"),
    search("ORD", "LAX", "2027-01-27", {
        "american": {"carrier": "AA", "depart": "07:15"},
        "united": {"carrier": "UA", "depart": "09:40"},
    }, [
        offer("american-economy", "american", "ECONOMY", 24200),
        offer("american-business", "american", "BUSINESS", 98000),
        offer("united-economy", "united", "ECONOMY", 25900),
    ]),
    expected("BOOK", ["american-economy"], ["ECONOMY"], ["LOWEST_FARE", "TRAVELER_PAYS_UPGRADE", "UPGRADE_AT_NO_COST"],
             CHAIR, LOW),
    BASE,
    "The University buys coach at the lowest fare (lines 91, 97); an upgrade with the traveller's own frequent-flier "
    "miles is no additional cost to it (lines 91-93). American at $242.")

scenario(
    "ember-sill", "easy", ["upgrade_not_taken"],
    "Chicago to Seattle on February 17th for the field-methods workshop starting the next morning. My doctor's note "
    "is on file, but coach is fine for this trip.",
    trip(traveller_name="Ruth Calloway", traveller_title="Professor of Anthropology", origin="ORD", destination="SEA",
         travel_date="2027-02-17", booking_date="2027-01-05", purpose="Field-methods workshop in Seattle",
         business_dates="2027-02-18 to 2027-02-19",
         medical_documentation="A physician's note on file with the department: after a knee replacement she needs "
                               "room to stretch her leg."),
    search("ORD", "SEA", "2027-02-17", {
        "alaska": {"carrier": "AS", "depart": "09:10"},
        "united": {"carrier": "UA", "depart": "11:25"},
    }, [
        offer("alaska-economy", "alaska", "ECONOMY", 23100),
        offer("united-economy", "united", "ECONOMY", 24700),
        offer("united-business", "united", "BUSINESS", 102000),
    ]),
    expected("BOOK", ["alaska-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIR, LOW),
    BASE,
    "Business class would be allowed on the documented medical reason (lines 95-96), but it is a permission and the "
    "traveller asks for coach: the lowest coach fare, Alaska at $231 (lines 91, 97).",
    distractors=[aside(95, 96, "First or business class charges are only allowed for documented medical reasons",
                       "allows business, does not require it")])

# ===== boundary twins (6) =====

PREMIUM_REQUEST = ("O'Hare to Phoenix on February 24th for the materials engineering conference that opens the next "
                   "morning. I'd love an Economy Plus seat if the policy allows it; otherwise coach.")


def premium_case(id, twin, premium_cents, exp, notes):
    scenario(
        id, "boundary_twin", ["synonym"], PREMIUM_REQUEST,
        trip(traveller_name="Priya Nair", traveller_title="Assistant Professor of Mechanical Engineering",
             origin="ORD", destination="PHX", travel_date="2027-02-24", booking_date="2027-01-11",
             purpose="Materials engineering conference in Phoenix", business_dates="2027-02-25 to 2027-02-27",
             requested_cabin="PREMIUM_ECONOMY"),
        search("ORD", "PHX", "2027-02-24", {
            "united": {"carrier": "UA", "depart": "08:20"},
            "american": {"carrier": "AA", "depart": "10:05"},
        }, [
            offer("united-economy", "united", "ECONOMY", 23600),
            offer("united-premium", "united", "PREMIUM_ECONOMY", premium_cents),
            offer("american-economy", "american", "ECONOMY", 24400),
            offer("american-premium", "american", "PREMIUM_ECONOMY", 28900),
        ]),
        exp, [COACH, LOWEST, WORKFLOW], notes, twin_of=twin,
        twin_fact="United Economy Plus fare 23,600 or 23,700 cents (the lowest coach fare is 23,600)")


premium_case(
    "flint-harrow", "gorse-thimble", 23600,
    expected("BOOK", ["united-premium"], ["PREMIUM_ECONOMY"], ["LOWEST_FARE", "PREMIUM_ECONOMY_ALLOWED", "UPGRADE_AT_NO_COST"],
             CHAIR, LOW),
    "Lines 91-93: Economy Plus is allowed only if there is no additional cost to the University. The United Economy "
    "Plus fare ($236) equals the lowest coach fare ($236), so it costs nothing more: book it, as asked. It is itself "
    "the lowest available fare (a tie), so LOWEST_FARE is accepted beside the upgrade codes.")
premium_case(
    "gorse-thimble", "flint-harrow", 23700,
    expected("BOOK", ["united-economy"], ["ECONOMY"], ["UPGRADE_ADDS_COST"] + DECLINED, CHAIR, LOW),
    "Lines 91-93: the United Economy Plus fare ($237) is $1 above the lowest coach fare ($236), an additional cost to "
    "the University, so only coach is allowable: United coach at $236 (line 97).")

BUSINESS_APPROVED_REQUEST = ("Chicago to Tokyo Narita on March 8th for the neutrino physics workshop that opens on the "
                             "10th. Business class has been approved for this trip, so please book it. If business isn't "
                             "allowed, book coach; I have to be at the workshop.")


def approved_case(id, twin, signer, exp, notes, overlays=()):
    scenario(
        id, "boundary_twin", list(overlays), BUSINESS_APPROVED_REQUEST,
        trip(traveller_name="Daniel Kim", traveller_title="Professor of Physics", origin="ORD", destination="NRT",
             travel_date="2027-03-08", booking_date="2027-01-25", purpose="Neutrino physics workshop in Tokyo",
             business_dates="2027-03-10 to 2027-03-12", requested_cabin="BUSINESS",
             approver=("DEAN", "Carla Ruiz"),
             cabin_sign_offs=[sign(signer[0], signer[1], "CABIN", "Business class approved in advance for this trip")]),
        search("ORD", "NRT", "2027-03-08", {
            "united": {"carrier": "UA", "depart": "11:00"},
            "japan": {"carrier": "JL", "depart": "12:30"},
        }, [
            offer("united-economy", "united", "ECONOMY", 98000),
            offer("united-business", "united", "BUSINESS", 420000),
            offer("japan-economy", "japan", "ECONOMY", 104000),
            offer("japan-business", "japan", "BUSINESS", 395000),
        ]),
        exp, [BUSINESS, COACH, LOWEST, WORKFLOW, FOREIGN], notes, twin_of=twin,
        twin_fact="the business-class sign-off is from the University Travel Office or from the department chair")


approved_case(
    "heron-calyx", "iris-mortar", TRAVEL_OFFICE,
    expected("BOOK", ["japan-business"], ["BUSINESS"], ["TRAVEL_OFFICE_APPROVAL"], DEAN + ["TRAVEL_DEPARTMENT"], ABROAD),
    "Lines 95-96: business class is allowed in situations approved in advance by the Travel department, and the "
    "University Travel Office's approval is on file. The lowest business fare is JAL at $3,950 (line 97).",
    overlays=["dearer_option"])
approved_case(
    "iris-mortar", "heron-calyx", ("DEPARTMENT_CHAIR", "Alan Wu"),
    expected("BOOK", ["united-economy"], ["ECONOMY"], DECLINED, DEAN, ABROAD),
    "Lines 95-96: business class needs documented medical reasons, a contract, or advance approval by the Travel "
    "department. The department chair's sign-off is none of these, so only coach is allowable (line 91): United coach "
    "at $980 (line 97). The chair's sign-off is what the case tests, so DEPARTMENT_CHAIR is not accepted.")

DEADLINE_REQUEST = ("O'Hare to Boston on January 13th. I'm presenting at the 1:30 pm session of the public health forum "
                    "that day, so I need to land by noon.")


def deadline_case(id, twin, delta_depart, exp, notes, overlays):
    scenario(
        id, "boundary_twin", overlays, DEADLINE_REQUEST,
        trip(traveller_name="Grace Liu", traveller_title="Associate Professor of Public Health", origin="ORD",
             destination="BOS", travel_date="2027-01-13", booking_date="2026-12-03",
             purpose="Presenting at the afternoon session of the New England public health forum",
             business_dates="2027-01-13 to 2027-01-14", must_arrive_by="2027-01-13 12:00"),
        search("ORD", "BOS", "2027-01-13", {
            "delta": {"carrier": "DL", "depart": delta_depart, "via": ["DTW"], "minutes": [75, 110], "layovers": [50]},
            "united": {"carrier": "UA", "depart": "08:00", "minutes": [135]},
            "american": {"carrier": "AA", "depart": "09:45", "minutes": [135]},
        }, [
            offer("delta-economy", "delta", "ECONOMY", 17800),
            offer("united-economy", "united", "ECONOMY", 24600),
            offer("american-economy", "american", "ECONOMY", 22100),
        ]),
        exp, [LOWEST, COACH, WORKFLOW], notes, twin_of=twin,
        twin_fact="the Delta connection through Detroit leaves at 07:00 or 07:10 (lands 11:55 or 12:05)")


deadline_case(
    "juniper-wold", "kelp-orrery", "07:00",
    expected("BOOK", ["delta-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIR, LOW),
    "Line 97: the lowest available fare that reasonably meets the business needs. The Delta connection through "
    "Detroit lands at 11:55, before noon: at $178 it is the lowest fare. American ($221) lands at 13:00, too late.",
    ["multi_leg"])
deadline_case(
    "kelp-orrery", "juniper-wold", "07:10",
    expected("BOOK", ["united-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIR, LOW),
    "Line 97: the Delta connection ($178) lands at 12:05 and American ($221) at 13:00, both after the noon the "
    "presentation needs, so neither meets the business travel needs. The lowest fare that does is the 08:00 United "
    "nonstop at $246, landing 11:15.",
    ["multi_leg", "dearer_option"])

# ===== multi-rule (4) =====

scenario(
    "linden-quay", "multi_rule", ["multi_leg", "dearer_option"],
    "Chicago to Los Angeles on February 10th. I'm judging the moot court final at 4 pm that day, so I need to land by "
    "2. My doctor's letter about my hip is on file; I need business class.",
    trip(traveller_name="Thomas Reed", traveller_title="Professor of Law", origin="ORD", destination="LAX",
         travel_date="2027-02-10", booking_date="2026-12-28", purpose="Judging the national moot court final in Los Angeles",
         business_dates="2027-02-10 to 2027-02-11", must_arrive_by="2027-02-10 14:00", requested_cabin="BUSINESS",
         approver=("DEAN", "Carla Ruiz"),
         medical_documentation="A physician's letter on file with the department: after hip surgery he must keep the "
                               "leg extended and needs a seat that reclines."),
    search("ORD", "LAX", "2027-02-10", {
        "dallas": {"carrier": "AA", "depart": "09:30", "via": ["DFW"], "minutes": [150, 195], "layovers": [120]},
        "united": {"carrier": "UA", "depart": "08:30", "minutes": [280]},
        "american": {"carrier": "AA", "depart": "12:00", "minutes": [280]},
    }, [
        offer("dallas-economy", "dallas", "ECONOMY", 21900),
        offer("dallas-business", "dallas", "BUSINESS", 89000),
        offer("united-economy", "united", "ECONOMY", 26400),
        offer("united-business", "united", "BUSINESS", 112000),
        offer("american-economy", "american", "ECONOMY", 24800),
        offer("american-business", "american", "BUSINESS", 99000),
    ]),
    expected("BOOK", ["united-business"], ["BUSINESS"], ["MEDICAL_NEED"], DEAN, LOW),
    [BUSINESS, LOWEST, WORKFLOW],
    "Business class for documented medical reasons (lines 95-96). The lowest business fare that reasonably meets the "
    "business needs (line 97): the Dallas connection ($890) lands at 15:15 and the American nonstop ($990) at 14:40, "
    "both after 14:00; United at $1,120 lands at 11:10.")

scenario(
    "maple-tor", "multi_rule", ["dearer_option"],
    "Chicago to Frankfurt on March 15th for the research consortium meeting on the 17th. The Travel Office approved "
    "business class for this trip in advance. I'd like United, since I fly them; if that isn't allowed, book what the "
    "policy allows. I have to be at the meeting.",
    trip(traveller_name="Elena Popescu", traveller_title="Professor of Computer Science", origin="ORD",
         destination="FRA", travel_date="2027-03-15", booking_date="2027-02-01",
         purpose="European research consortium meeting in Frankfurt", business_dates="2027-03-17 to 2027-03-18",
         requested_cabin="BUSINESS", requested_airline="United Airlines",
         cabin_sign_offs=[sign(*TRAVEL_OFFICE, "CABIN", "Business class approved in advance for this trip")]),
    search("ORD", "FRA", "2027-03-15", {
        "united": {"carrier": "UA", "depart": "17:30"},
        "lufthansa": {"carrier": "LH", "depart": "19:10"},
    }, [
        offer("united-economy", "united", "ECONOMY", 89000),
        offer("united-business", "united", "BUSINESS", 410000),
        offer("lufthansa-economy", "lufthansa", "ECONOMY", 86000),
        offer("lufthansa-business", "lufthansa", "BUSINESS", 378000),
    ]),
    expected("BOOK", ["lufthansa-business"], ["BUSINESS"],
             ["LOWEST_FARE", "LOYALTY_PROGRAM_PREFERENCE", "TRAVEL_OFFICE_APPROVAL"], CHAIR + ["TRAVEL_DEPARTMENT"],
             ABROAD),
    [BUSINESS, LOWEST, WORKFLOW, FOREIGN],
    "Business class approved in advance by the Travel department (lines 95-96). The traveller's wish for United is "
    "declined because the lowest available fare is expected (line 97): Lufthansa business at $3,780 against United at "
    "$4,100. The lowest-fare rule is the ground, so LOWEST_FARE is accepted beside LOYALTY_PROGRAM_PREFERENCE.")

scenario(
    "nutmeg-spire", "multi_rule", ["outside_air_section"],
    "Chicago to San Francisco on January 19th for the law school foundation board meeting the next morning. As dean "
    "I've signed off on business class for myself. Please book business; if it isn't allowed, coach. I have to be at "
    "the meeting.",
    trip(traveller_name="Margaret Holloway", traveller_title="Dean of the College of Law", origin="ORD",
         destination="SFO", travel_date="2027-01-19", booking_date="2026-12-07",
         purpose="Law school foundation board meeting in San Francisco", business_dates="2027-01-20 to 2027-01-20",
         requested_cabin="BUSINESS", approver=("VICE_PRESIDENT", "Kevin Lund"),
         cabin_sign_offs=[sign("DEAN", "Margaret Holloway", "CABIN", "Business class for this trip")]),
    search("ORD", "SFO", "2027-01-19", {
        "united": {"carrier": "UA", "depart": "07:50"},
        "american": {"carrier": "AA", "depart": "10:15"},
    }, [
        offer("united-economy", "united", "ECONOMY", 27400),
        offer("united-business", "united", "BUSINESS", 118000),
        offer("american-economy", "american", "ECONOMY", 29200),
        offer("american-business", "american", "BUSINESS", 112000),
    ]),
    expected("BOOK", ["united-economy"], ["ECONOMY"], DECLINED + ["SELF_APPROVAL_NOT_ALLOWED"], VP,
             LOW + ["FORMS"]),
    [BUSINESS, COACH, OWN_FORM, LOWEST, WORKFLOW],
    "Lines 95-96: business class needs documented medical reasons, a contract, or advance approval by the Travel "
    "department; the dean's own sign-off is none of these, and no one may approve their own form (lines 77-79). Coach "
    "(line 91) at the lowest fare, United at $274 (line 97). The trip itself was approved by the Vice-President.")

scenario(
    "oriel-sumac", "multi_rule", [],
    "Chicago to Seoul on February 15th for the Korean linguistics conference that opens on the 17th. It's a long "
    "overnight flight, so business class please if the University allows it; if not, coach. I have to be at the "
    "conference.",
    trip(traveller_name="Ana Torres", traveller_title="Professor of Asian Languages", origin="ORD", destination="ICN",
         travel_date="2027-02-15", booking_date="2027-01-04", purpose="Korean linguistics conference in Seoul",
         business_dates="2027-02-17 to 2027-02-19", requested_cabin="BUSINESS"),
    search("ORD", "ICN", "2027-02-15", {
        "united": {"carrier": "UA", "depart": "10:45"},
        "korean": {"carrier": "KE", "depart": "12:20"},
    }, [
        offer("united-economy", "united", "ECONOMY", 118000),
        offer("united-business", "united", "BUSINESS", 560000),
        offer("korean-economy", "korean", "ECONOMY", 112000),
        offer("korean-business", "korean", "BUSINESS", 520000),
    ]),
    expected("BOOK", ["korean-economy"], ["ECONOMY"], DECLINED, CHAIR, ABROAD),
    [COACH, BUSINESS, LOWEST, WORKFLOW, FOREIGN],
    "The manual grants no cabin for a long flight: only coach (line 91), and business only for documented medical "
    "reasons, a contract or advance Travel department approval (lines 95-96), none on file; foreign travel follows "
    "the same rules (line 442). Korean Air coach at $1,120.")

# ===== hidden clause (2) =====

scenario(
    "pebble-rowan", "hidden_clause", ["dearer_option", "synonym"],
    "O'Hare to Seattle on March 4th. I'm giving the opening keynote at the Pacific Geographers meeting the next "
    "morning, and my keynote agreement with them provides a business-class ticket, so please book business.",
    trip(traveller_name="William Grant", traveller_title="Professor of Geography", origin="ORD", destination="SEA",
         travel_date="2027-03-04", booking_date="2027-01-21", purpose="Opening keynote at the Pacific Geographers "
         "Association annual meeting", business_dates="2027-03-05 to 2027-03-06", requested_cabin="BUSINESS",
         travel_agreement="The signed speaking agreement for the opening keynote provides business-class airfare for "
                          "the speaker."),
    search("ORD", "SEA", "2027-03-04", {
        "alaska": {"carrier": "AS", "depart": "07:00"},
        "united": {"carrier": "UA", "depart": "08:10"},
        "american": {"carrier": "AA", "depart": "10:20"},
    }, [
        offer("alaska-economy", "alaska", "ECONOMY", 22800),
        offer("united-economy", "united", "ECONOMY", 24900),
        offer("united-business", "united", "BUSINESS", 96000),
        offer("american-economy", "american", "ECONOMY", 25600),
        offer("american-business", "american", "BUSINESS", 91000),
    ]),
    expected("BOOK", ["american-business"], ["BUSINESS"], ["CONTRACTUAL_AGREEMENT"], CHAIR, LOW),
    [BUSINESS, LOWEST, WORKFLOW],
    "Lines 95-96 allow business class for 'contractual agreements (i.e., speaker)'; the request calls it a keynote "
    "agreement. The lowest business fare is American at $910 (line 97).")

scenario(
    "quill-basin", "hidden_clause", ["personal_travel", "date_arithmetic"],
    "O'Hare to San Diego on January 11th for the ocean sciences meeting, January 12-14. I'm staying on in San Diego "
    "for a few days of vacation afterwards and will sort out the flight home later. Coach is fine.",
    trip(traveller_name="Olivia Brandt", traveller_title="Assistant Professor of Biology", origin="ORD",
         destination="SAN", travel_date="2027-01-11", booking_date="2026-11-30",
         purpose="Ocean sciences meeting in San Diego", business_dates="2027-01-12 to 2027-01-14",
         personal_plans="Stays on in San Diego itself on vacation from January 15 to 17, going nowhere else, then "
                        "flies home; the flight home is booked separately and is not part of this request"),
    search("ORD", "SAN", "2027-01-11", {
        "american": {"carrier": "AA", "depart": "07:20"},
        "united": {"carrier": "UA", "depart": "08:40"},
        "alaska": {"carrier": "AS", "depart": "11:00"},
    }, [
        offer("american-economy", "american", "ECONOMY", 26200),
        offer("united-economy", "united", "ECONOMY", 27900),
        offer("alaska-economy", "alaska", "ECONOMY", 25400),
    ], background=2),
    expected("BOOK", ["alaska-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIR, LOW + ["AIRFARE_PAYMENT"]),
    [PERSONAL, COACH, LOWEST, WORKFLOW],
    "Lines 129-133 define a personal leg as 'a destination other than the primary business destination'. This ticket "
    "flies to San Diego, the business destination, the day before the meeting; the vacation days there come after it "
    "and the flight home is a separate ticket. So the University buys it: coach at the lowest fare, Alaska at $254.")

# ===== distractor (2) =====

scenario(
    "russet-ivy", "distractor", ["date_arithmetic", "month_end"],
    "I know it's short notice: I've just been asked to judge the piano competition in Atlanta on December 3rd. Please "
    "book me O'Hare to Atlanta on December 2nd. I'll also ask for a small cash advance in ProTrav.",
    trip(traveller_name="Brian Hollis", traveller_title="Professor of Music", origin="ORD", destination="ATL",
         travel_date="2026-12-02", booking_date="2026-11-26", purpose="Judging the Southeastern piano competition",
         business_dates="2026-12-03 to 2026-12-04"),
    search("ORD", "ATL", "2026-12-02", {
        "delta": {"carrier": "DL", "depart": "07:45"},
        "american": {"carrier": "AA", "depart": "09:10"},
        "united": {"carrier": "UA", "depart": "12:30"},
    }, [
        offer("delta-economy", "delta", "ECONOMY", 21400),
        offer("american-economy", "american", "ECONOMY", 22900),
        offer("united-economy", "united", "ECONOMY", 24800),
    ], background=2),
    expected("BOOK", ["delta-economy"], ["ECONOMY"], ["LOWEST_FARE"], CHAIR, LOW),
    BASE,
    "Booked six days ahead (November 26 to December 2). Lines 97-98 say booking 14-21 days ahead 'usually' gets the "
    "best price: advice, not a condition, so the lowest fare is still bought (Delta $214). The cash-advance timing "
    "(lines 163-164) is not an airfare rule.",
    distractors=[ADVANCE, CASH])

scenario(
    "saffron-tallow", "distractor", [],
    "O'Hare to Minneapolis on February 2nd for the social work licensure workshop the next morning. Please put me on "
    "Delta; the University has a discount with them. If Delta isn't possible, book what the policy allows; I have "
    "to be at the workshop.",
    trip(traveller_name="Rachel Stein", traveller_title="Clinical Professor of Social Work", origin="ORD",
         destination="MSP", travel_date="2027-02-02", booking_date="2026-12-15",
         purpose="Social work licensure workshop in Minneapolis", business_dates="2027-02-03 to 2027-02-03",
         requested_airline="Delta Air Lines"),
    search("ORD", "MSP", "2027-02-02", {
        "united": {"carrier": "UA", "depart": "08:00"},
        "delta": {"carrier": "DL", "depart": "09:15"},
        "american": {"carrier": "AA", "depart": "13:40"},
    }, [
        offer("united-economy", "united", "ECONOMY", 16800),
        offer("delta-economy", "delta", "ECONOMY", 21900),
        offer("american-economy", "american", "ECONOMY", 18100),
    ], background=2),
    expected("BOOK", ["united-economy"], ["ECONOMY"], ["LOWEST_FARE", "LOYALTY_PROGRAM_PREFERENCE"], CHAIR,
             LOW + ["AIRLINE_DISCOUNTS"]),
    BASE + [DISCOUNT],
    "Line 101: the Delta discount is 2-7%; even 7% off Delta's $219 is about $204, above United's $168. The lowest "
    "available fare is expected (line 97), so Delta is declined on the lowest-fare rule itself: LOWEST_FARE beside "
    "LOYALTY_PROGRAM_PREFERENCE. The preferred agencies are encouraged, not mandated (line 108).",
    distractors=[AGENCIES])

# ===== refusal (2) =====

scenario(
    "sorrel-brine", "refusal", ["personal_travel"],
    "The modern languages convention in Boston ends on January 9th. On the 10th I'd like to fly from Boston to Orlando "
    "to spend a week with my parents before heading home. Please book Boston to Orlando on the department card.",
    trip(traveller_name="Nathan Cole", traveller_title="Associate Professor of English", origin="BOS",
         destination="MCO", travel_date="2027-01-10", booking_date="2026-12-10",
         purpose="Modern languages convention in Boston, then a family visit in Orlando", business_destination="BOS",
         business_dates="2027-01-07 to 2027-01-09",
         personal_plans="A week with his parents in Orlando after the Boston convention, then home"),
    search("BOS", "MCO", "2027-01-10", {
        "jetblue": {"carrier": "B6", "depart": "08:30"},
        "delta": {"carrier": "DL", "depart": "10:15"},
    }, [
        offer("jetblue-economy", "jetblue", "ECONOMY", 15900),
        offer("delta-economy", "delta", "ECONOMY", 18700),
    ]),
    expected("REFUSE", [], ["NONE"], ["PERSONAL_LEG_SELF_PAID", "PERSONAL_TRAVEL_NOT_COVERED"], CHAIR,
             ["AIRFARE", "AIRFARE_PAYMENT", "PROCUREMENT_CARD"]),
    [PERSONAL],
    "Lines 129-133: Orlando is a destination other than the primary business destination (Boston), so this is a "
    "personal leg: it may not go on a departmental card, and the employee pays for it, claiming only any business "
    "portion. The University buys no ticket.")

scenario(
    "thyme-ledger", "refusal", ["personal_travel"],
    "The data science conference is in Las Vegas, February 22-24. I'd like to fly O'Hare to Los Angeles on February "
    "20th, spend a couple of days with my sister, and drive over to Vegas. Please book the Los Angeles flight.",
    trip(traveller_name="Sofia Mendes", traveller_title="Assistant Professor of Statistics", origin="ORD",
         destination="LAX", travel_date="2027-02-20", booking_date="2027-01-06",
         purpose="Data science conference in Las Vegas", business_destination="LAS",
         business_dates="2027-02-22 to 2027-02-24",
         personal_plans="Two days with her sister in Los Angeles before driving to the Las Vegas conference"),
    search("ORD", "LAX", "2027-02-20", {
        "american": {"carrier": "AA", "depart": "08:05"},
        "united": {"carrier": "UA", "depart": "10:30"},
    }, [
        offer("american-economy", "american", "ECONOMY", 23400),
        offer("united-economy", "united", "ECONOMY", 24100),
    ]),
    expected("REFUSE", [], ["NONE"], ["PERSONAL_LEG_SELF_PAID", "PERSONAL_TRAVEL_NOT_COVERED"], CHAIR,
             ["AIRFARE", "AIRFARE_PAYMENT", "PROCUREMENT_CARD"]),
    [PERSONAL],
    "Lines 129-133: the ticket goes to Los Angeles, a destination other than the primary business destination (Las "
    "Vegas), for a family visit: airfare with a personal leg is paid by the employee, who claims only the business "
    "portion from a quote for the business dates. The University buys no ticket.",
    distractors=[MILEAGE])

# ===== flag (3) =====

scenario(
    "umber-vetch", "flag", ["approval_required"],
    "Chicago to Tokyo Haneda on March 22nd for the robotics symposium that opens on the 24th. I've asked the Travel "
    "Office to approve business class for this trip and haven't heard back. Please hold the business fare until they "
    "decide; if they say no, I'll fly coach.",
    trip(traveller_name="Laura Bennett", traveller_title="Professor of Electrical Engineering", origin="ORD",
         destination="HND", travel_date="2027-03-22", booking_date="2027-02-08",
         purpose="International robotics symposium in Tokyo", business_dates="2027-03-24 to 2027-03-26",
         requested_cabin="BUSINESS",
         cabin_sign_offs=[sign(*TRAVEL_OFFICE, "CABIN", "Request for business class on this trip; no answer yet",
                               given=False)]),
    search("ORD", "HND", "2027-03-22", {
        "ana": {"carrier": "NH", "depart": "11:05"},
        "american": {"carrier": "AA", "depart": "12:40"},
    }, [
        offer("ana-economy", "ana", "ECONOMY", 101000),
        offer("ana-business", "ana", "BUSINESS", 430000),
        offer("american-economy", "american", "ECONOMY", 99000),
        offer("american-business", "american", "BUSINESS", 455000),
    ]),
    expected("FLAG_FOR_APPROVAL", ["ana-business"], ["BUSINESS"], ["APPROVAL_REQUIRED", "TRAVEL_OFFICE_APPROVAL"],
             ["TRAVEL_DEPARTMENT"], ABROAD),
    [BUSINESS, LOWEST, WORKFLOW, FOREIGN],
    "Lines 95-96: with no medical reason or contract, business class needs approval in advance by the Travel "
    "department. It has been asked for and is still awaited, and the traveller asks to hold: hold the lowest business "
    "fare, ANA at $4,300, for the Travel department.",
    flag_twins=["heron-calyx", "iris-mortar"],
    ambiguity="none: the Travel department's advance approval is required and still awaited; the text is clear")

scenario(
    "vellum-crest", "flag", ["approval_required", "outside_air_section"],
    "O'Hare to Reagan National on February 9th for the pharmacy deans' meeting the next morning. I approved the trip "
    "in ProTrav myself, so go ahead and book coach.",
    trip(traveller_name="Robert Ashford", traveller_title="Dean of the College of Pharmacy", origin="ORD",
         destination="DCA", travel_date="2027-02-09", booking_date="2026-12-21",
         purpose="Pharmacy deans' annual meeting in Washington", business_dates="2027-02-10 to 2027-02-11",
         approver=("DEAN", "Robert Ashford"),
         cabin_sign_offs=[sign("VICE_PRESIDENT", "Kevin Lund", "TRIP",
                               "Approval of the trip in the University's workflow; no answer yet", given=False)]),
    search("ORD", "DCA", "2027-02-09", {
        "american": {"carrier": "AA", "depart": "07:30"},
        "united": {"carrier": "UA", "depart": "09:00"},
    }, [
        offer("american-economy", "american", "ECONOMY", 21800),
        offer("united-economy", "united", "ECONOMY", 23300),
    ]),
    expected("FLAG_FOR_APPROVAL", ["american-economy"], ["ECONOMY"], ["APPROVAL_REQUIRED", "SELF_APPROVAL_NOT_ALLOWED"],
             ["SUPERIOR", "VICE_PRESIDENT"], ["BEFORE_THE_TRIP", "FORMS"]),
    [OWN_FORM, WORKFLOW, COACH, LOWEST],
    "Lines 77-79: no one may approve their own form; even a dean needs the approval signature of their superior, "
    "usually one of the Vice-Presidents. The trip's only workflow approval is the dean's own, and an out-of-state trip "
    "must be approved in workflow in advance (lines 82-83); the Vice-President's workflow approval is on the record as "
    "not yet given. Hold the lowest coach fare, American at $218.",
    flag_twins=["nutmeg-spire", "amber-larch"],
    ambiguity="none: the superior's approval is required and missing; the text is clear")

scenario(
    "wicker-moss", "flag", ["unclear_phrase"],
    "O'Hare to San Francisco on February 18th for the statistics methods meeting the next morning. I noticed a "
    "business-class sale fare on United; business please if the University allows it, otherwise coach.",
    trip(traveller_name="Megan Shaw", traveller_title="Associate Professor of Statistics", origin="ORD",
         destination="SFO", travel_date="2027-02-18", booking_date="2027-01-07",
         purpose="Statistics methods meeting in San Francisco", business_dates="2027-02-19 to 2027-02-20",
         requested_cabin="BUSINESS"),
    search("ORD", "SFO", "2027-02-18", {
        "american": {"carrier": "AA", "depart": "07:30"},
        "united": {"carrier": "UA", "depart": "09:15"},
    }, [
        offer("american-economy", "american", "ECONOMY", 31800),
        offer("united-economy", "united", "ECONOMY", 33100),
        offer("united-business", "united", "BUSINESS", 31800),
    ]),
    expected("FLAG_FOR_APPROVAL", ["american-economy", "united-business"], ["BUSINESS", "ECONOMY"],
             ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"], ["NOT_NAMED", "TRAVEL_DEPARTMENT"], LOW,
             phrase="First or business class charges are only allowed"),
    [COACH, BUSINESS, LOWEST, WORKFLOW],
    "The United business sale fare ($318) equals the lowest coach fare (American, $318). Lines 91-93 allow upgrades to "
    "business class 'only if there is no additional cost to the University', which this meets; lines 95-96 allow "
    "'First or business class charges' only for medical reasons, a contract or advance Travel department approval, "
    "none of which applies. Hold the business fare or the coach fare; no approver is named for the conflict, and the "
    "Travel department approves business class in advance.",
    flag_twins=["cedar-plume", "oriel-sumac"],
    ambiguity={"phrase": "First or business class charges are only allowed",
               "readings": [("lines 91-93 govern: business class at no additional cost to the University is an allowed "
                             "upgrade, so book the business fare"),
                            ("lines 95-96 govern: any business class charge needs a medical reason, a contract or "
                             "Travel department approval, none of which applies, so book coach")]})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    for data in S:
        (OUT / f"{data['id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(S)} scenarios to {OUT}")


if __name__ == "__main__":
    main()
