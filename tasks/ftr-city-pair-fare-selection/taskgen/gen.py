"""Builds tasks/ftr-city-pair-fare-selection from the student's scenarios. Run from the worktree: python3 gen.py

Copies the student's verifier/rules.py and world.py (relative imports made absolute) and fares.py, writes per case the
travel authorization as the travel system prints it (travel_authorization.txt, without the traveler's note, which
the message quotes, and without the derived travel-status minutes and days) and the City Pair awards file
(city_pairs.csv, the student's snapshot of GSA's file), the use cases and verifiers. Checks that each verifier's
EXPECTED is the student's oracle on the student's own fixtures, and that every plausible mistake changes a case."""

import csv
import importlib
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/ftr-city-pair-fare-selection"
OUT = Path.cwd() / "tasks/ftr-city-pair-fare-selection"
DATA = SUB / "src/plugin/data"
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
for name in ("rules", "world"):
    text = (SUB / f"verifier/{name}.py").read_text(encoding="utf-8")
    (OUT / f"verifiers/{name}.py").write_text(re.sub(r"^from \.(\w+) import", r"from \1 import", text, flags=re.M),
                                              encoding="utf-8")
shutil.copy(HERE / "fares.py", OUT / "verifiers/fares.py")
shutil.copy(DATA / "airports.json", OUT / "verifiers/airports.json")
sys.path.insert(0, str(OUT / "verifiers"))
import fares  # noqa: E402
import rules  # noqa: E402
import world  # noqa: E402

CASES = {
    "001": ("denver-aquifer-panel", "Can you price Samuel Okoro's Denver trip for the authorization? His note says: "
            "\"Aquifer panel in Denver, most of the week. Sagebrush Air has a $96 public fare but its late arrival adds "
            "about twenty dollars of extra costs, so the difference is a wash and I would rather just fly United, the "
            "contract carrier.\" His travel authorization is in this folder and I've attached the City Pair award "
            "rows we use."),
    "002": ("tokyo-standards-session", "Mei-Lin Chang is going to Tokyo for the standards session and wrote: "
            "\"Standards session in Tokyo via Chicago. Fourteen hours of travel is a long day, so business class please. "
            "Failing that, premium economy, which GSA surely sells on a route this long.\" Her travel authorization and the City "
            "Pair rows are attached. What fare do we book, and what's her M&IE?"),
    "003": ("chicago-review", "Priya Raman from Region 5 sent this with her travel request: \"Hi, I'm presenting our "
            "Great Lakes grant review at EPA headquarters Monday through Wednesday. Please put me on the cheap government "
            "_CA fare out of O'Hare. A colleague says BWI is four dollars cheaper than National, but the meetings are "
            "right off the Metro from DCA, so National please. And how much will I get for meals?\" Her travel authorization and "
            "the awards file are in this folder."),
    "004": ("catania-port-visit", "Luis Ferreira needs his Sigonella trip priced. From his request: \"Port-infrastructure "
            "inspection near Sigonella. Last fiscal year I flew United for $555 on the government fare, so the same again "
            "please, it's cheaper. Premium economy if I'm allowed it on a trip this long.\" His travel authorization and our "
            "City Pair award rows are here."),
    "005": ("boulder-calibration-check", "Owen Patel's day trip to Boulder needs pricing. He asked: \"Quick Boulder day "
            "trip for a calibration check. I'll be gone a full 12 hours door to door, so I should get the 75% "
            "first-and-last-day meal rate, right?\" His travel authorization and the City Pair rows are attached."),
}

VERIFIER = '''"""Use case {n} of ftr-city-pair-fare-selection: the student's scenario {sid}."""

from fares import check as check_answer
from fares import solve

EXPECTED = solve("{n}")


def check(run):
    return check_answer(run, EXPECTED)
'''

TRAVELER = {"federal_civilian": "Federal civilian employee", "dc_courts": "District of Columbia Courts employee",
            "contractor": "Contractor", "dc_government": "District of Columbia government employee"}
REQUESTED = {"economy": "Economy", "premium_economy": "Premium economy", "business": "Business", "first": "First"}


def money(cents):
    return f"${cents // 100:,}.{cents % 100:02d}"


def form(request):
    """The travel authorization as the travel system prints it."""
    traveler, per_diem, offer = request["traveler"], request["per_diem"], request["public_fare_offer"]
    flights = [f"Flight {k}: {s['flight']} {s['origin']} {s['depart_local'].replace('T', ' ')} to {s['destination']} "
               f"{s['arrive_local'].replace('T', ' ')}, {s['in_air_minutes']} minutes in the air"
               for k, s in enumerate(request["segments"], 1)]
    minutes = request["scheduled_journey_minutes"]
    rate = "none listed (outside the continental US)" if per_diem["mie_rate_cents"] is None else (
        f"{money(per_diem['mie_rate_cents'])} per day")
    quote = "none" if offer is None else (
        f"{offer['carrier_name'].removesuffix(' (fictional)')} ({offer['carrier']}), {money(offer['fare_cents'])} one way, "
        f"{'government travelers only' if offer['restricted_to_government'] else 'open to the general public'}, "
        f"adds {money(offer['added_trip_costs_cents'])} of other trip costs")
    lines = [
        "TRAVEL AUTHORIZATION", "",
        f"Traveler: {traveler['name']}", f"Traveler ID: {traveler['traveler_id']}", f"Organization: {traveler['agency']}",
        f"Traveler type: {TRAVELER[traveler['employer_type']]}", "",
        "TRIP", f"Travel status begins: {per_diem['travel_status_start_local'].replace('T', ' ')}",
        f"Travel status ends: {per_diem['travel_status_end_local'].replace('T', ' ')}",
        f"TDY location: {per_diem['location']}", f"M&IE rate: {rate}", "",
        "AIR RESERVATION, ONE WAY OUTBOUND", f"From: {request['origin']['code']}, {request['origin']['city']}",
        f"To: {request['destination']['code']}, {request['destination']['city']}", *flights,
        f"Scheduled journey time: {minutes // 60}h {minutes % 60:02d}m ({minutes} minutes), stops and changes of planes included",
        f"Requested cabin: {REQUESTED[request['requested_cabin']]}",
        f"Capacity-controlled (_CA) seats: {'available' if request['ca_seats_available'] else 'not available'}",
        f"Public fare quote: {quote}", "",
    ]
    return "\n".join(lines)


student_world = world.load_world(DATA)
snapshot = json.loads((DATA / "city_pairs.json").read_text(encoding="utf-8"))
for n, (sid, prompt) in CASES.items():
    scenario = world.load_scenario(DATA, sid)
    request = rules.trip_request(student_world, scenario)
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    (folder / "travel_authorization.txt").write_text(form(request), encoding="utf-8")
    with open(folder / "city_pairs.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=snapshot["columns"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(snapshot["rows"])
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, sid=sid), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {"travel_authorization.txt": f"use-cases/files/{n}/travel_authorization.txt", "city_pairs.csv": f"use-cases/files/{n}/city_pairs.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    # The case's world and scenario give the student's own oracle answer.
    case_world, case_scenario = fares.load(n)
    assert case_scenario["per_diem"]["travel_status_minutes"] == scenario["per_diem"]["travel_status_minutes"], n
    assert case_scenario["per_diem"]["calendar_days"] == scenario["per_diem"]["calendar_days"], n
    assert rules.oracle(case_world, case_scenario) == rules.oracle(student_world, scenario), n
    verifier = importlib.import_module(f"verifier_{n}")
    print(n, sid, verifier.EXPECTED)


# The plausible mistakes, each a change to one rule; each must change some case's answer.
def with_rule(name, value, case):
    saved = getattr(rules, name)
    setattr(rules, name, value)
    try:
        return fares.solve(case)
    except (ValueError, KeyError, TypeError) as error:
        return [f"fails: {error}"]
    finally:
        setattr(rules, name, saved)


original = {name: getattr(rules, name) for name in ("BUSINESS_OVER", "NO_MIE_AT_MOST", "in_effect", "economy_fare",
                                                   "exception_c_applies", "mie_cents", "lookup_codes", "cabin_fare")}
MISTAKES = {
    "14 hours exactly counted as over 14 hours": ("BUSINESS_OVER", 839),
    "12 hours exactly counted as over 12 hours": ("NO_MIE_AT_MOST", 719),
    "an award outside its dates counted": ("in_effect", lambda award, date: True),
    "a _CA of 0 read as a fare, not as none": ("economy_fare", lambda award, seats: (
        "_CA", award["ca_fare_cents"] or 0) if seats else ("YCA", award["yca_fare_cents"])),
    "the traveler's preference for the contract carrier followed": ("exception_c_applies", lambda offer, booking: False),
    "every day at the full M&IE rate": ("mie_cents", lambda rate, minutes, days: 0 if minutes <= 720 else rate * days),
    "the cheapest Washington airport's pair taken": ("lookup_codes", lambda w, s: ("BWI", w["airports"][s["origin"]][
        "code"]) if "DCA" in (s["origin"], s["destination"]) else original["lookup_codes"](w, s)),
    "no step down: the cabin with no fare becomes economy at YCA": ("cabin_fare", lambda award, cabin, seats: (
        original["cabin_fare"](award, cabin, seats) or ("YCA", award["yca_fare_cents"]))),
}
caught = {}
for mistake, (name, value) in MISTAKES.items():
    caught[mistake] = [n for n in CASES if with_rule(name, value, n) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught[mistake]}")
    assert caught[mistake], mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
