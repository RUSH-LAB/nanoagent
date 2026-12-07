"""Builds tasks/sfc-travel-preapproval from five of the student's audit scenarios. Run from the worktree: python3 gen.py

Each case attaches the booking tool's export of the scenario's same-day options (search_results.csv, one row per flight
of each option and cabin sold), and the travel desk's message gives the booked flights and cabin, the booking day, the bags and
the traveler's own words. The student's verifier/rules.py and world.py (their one relative import made plain) give each
answer; each verifier's FACTS also holds the endpoints' records from the student's airports.json. Then checks the
answers match the student's tests/cases and that every plausible mistake changes some case's answer. Every case's dates
move with the run ("dates": "relative"): the booking is made today, the scenarios' booking day (BOOKED), and the
export's, the message's and the FACTS' other dates are written counted from it (the shared benchmark/taskgen/relate.py)."""

import copy
import csv
import hashlib
import importlib
import io
import json
import shutil
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "benchmark/taskgen"), str(Path.cwd() / "benchmark")]
import rundate  # noqa: E402
from relate import dated_source, relative  # noqa: E402

BOOKED = date(2026, 11, 2)  # every scenario's booking day: the run's date
rundate.today = BOOKED
SUB = Path.cwd() / "submissions/sfc-travel-preapproval"
OUT = Path.cwd() / "tasks/sfc-travel-preapproval"
DATA = SUB / "src/plugin/data"
WORLD = {name: json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
         for name in ("airports", "carriers", "segments", "itineraries", "travelers")}
AIRPORTS = {a["code"]: a for a in WORLD["airports"]}
CARRIERS = {c["code"]: c["name"] for c in WORLD["carriers"]}
SEGMENTS = {s["segment_id"]: s for s in WORLD["segments"]}
TRAVELERS = {t["traveler_id"]: t for t in WORLD["travelers"]}
CABIN_NAMES = {"economy": "Economy", "premium_economy": "Premium Economy", "business": "Business", "first": "First"}

CASES = {
    "001": ("portland-docs-sprint",
            "Can you check this booking before I file it? Wren Takahashi, our documentation lead in Boston, booked "
            "{flight} today for the docs sprint in Portland, checking one bag. Their note: "
            "\"{words}\" The booking tool's results for that day are attached. Does it need any written pre-approval?"),
    "002": ("honolulu-security-workshop",
            "Expense audit question. Our security lead booked {flight} today for the crypto workshop "
            "in Honolulu, with one checked bag, and wrote this: \"{words}\" The same-day options from the booking "
            "tool are attached. Which pre-approvals, if any, does this booking need?"),
    "003": ("san-juan-outreach",
            "Booked today: {flight}, for the school outreach week in San Juan, one checked bag. The "
            "traveler says: \"{words}\" Search results attached. What pre-approvals does it need?"),
    "004": ("geneva-licensing-hearing",
            "This one came in today, already booked: {flight}, three checked bags. The "
            "traveler's message: \"{words}\" The booking tool's results for that day are attached. What does it need "
            "before we can sign off, and how many of the bags do we reimburse?"),
    "005": ("chicago-foundation-briefing",
            "Can you audit this booking? {flight_cap}, booked today for a funder briefing in Chicago, carry-on "
            "only. From the traveler: \"{words}\" The day's search results are attached."),
}
# The dates in the traveler's own words, as placeholders counted from the booking day.
WORDS = {"November 13": "{{+11d|%B %-d}}", "December 3": "{{+31d|%B %-d}}"}
VERIFIER = '''"""Use case {n} of sfc-travel-preapproval: the student's {scenario} audit."""

from booking import check as check_answer
from booking import dated, solve

# What the travel desk's message says about the booking, with the endpoints' records from the student's airports.json.
FACTS = {facts}
EXPECTED = solve("{n}", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
'''


def option_id(scenario, itinerary_id, cabin):
    digest = hashlib.sha256(f"sfc:{scenario}:{itinerary_id}:{cabin}".encode()).hexdigest().upper()
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    text = "".join(alphabet[int(digest[2 * k:2 * k + 2], 16) % len(alphabet)] for k in range(8))
    return f"{text[:4]}-{text[4:]}"


shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("verifier_*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/world.py", OUT / "verifiers/world.py")
text = (SUB / "verifier/rules.py").read_text(encoding="utf-8")
assert text.count("from .world import") == 1
(OUT / "verifiers/rules.py").write_text(text.replace("from .world import", "from world import"), encoding="utf-8")
shutil.copy(HERE / "booking.py", OUT / "verifiers/booking.py")
sys.path.insert(0, str(OUT / "verifiers"))
import rules  # noqa: E402
import world  # noqa: E402

student_world = world.load_world(DATA)
for n, (name, prompt) in CASES.items():
    scenario = world.load_scenario(DATA, name)
    same_day = rules.same_day(student_world, scenario)
    rows = []
    for itinerary in same_day:
        segments = [SEGMENTS[s] for s in itinerary["segment_ids"]]
        for cabin, fare in itinerary["fares_cents"].items():
            if fare is None:
                continue
            for s in segments:
                rows.append([option_id(name, itinerary["itinerary_id"], cabin), CARRIERS[s["marketing_carrier"]],
                             CABIN_NAMES[cabin], f"{fare / 100:.2f}", "Available", "No", "Outbound", s["flight"],
                             s["origin"], s["depart_local"].replace("T", " "), s["destination"],
                             s["arrive_local"].replace("T", " "),
                             f"{s['in_air_minutes'] // 60}h {s['in_air_minutes'] % 60:02d}m"])
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    assert scenario["booking_date"] == BOOKED.isoformat(), n
    file = io.StringIO()
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction",
                     "Flight", "From", "Departs", "To", "Arrives", "Duration"])
    writer.writerows(rows)
    (folder / "search_results.csv").write_text(relative(file.getvalue(), BOOKED), encoding="utf-8")
    chosen = student_world["itineraries"][scenario["chosen_itinerary_id"]]
    flights = [SEGMENTS[s] for s in chosen["segment_ids"]]
    via = " and ".join(AIRPORTS[f["destination"]]["city"] for f in flights[:-1])
    flight = (f"the {flights[0]['depart_local'][11:16].lstrip('0')} {CARRIERS[flights[0]['marketing_carrier']]} "
              f"{'via ' + via if via else 'nonstop'} ({' and '.join(f['flight'] for f in flights)}) in "
              f"{CABIN_NAMES[scenario['chosen_cabin']].lower()}")
    facts = {"origin": scenario["origin"], "destination": scenario["destination"],
             "booking_date": scenario["booking_date"], "departure_date": scenario["departure_date"],
             "booked_flights": [f["flight"] for f in flights],
             "booked_cabin": scenario["chosen_cabin"], "checked_bags": scenario["checked_bags"],
             "airports": {code: AIRPORTS[code] for code in (scenario["origin"], scenario["destination"])}}
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, scenario=name, facts=dated_source(repr(facts), BOOKED)),
                                                     encoding="utf-8")
    words = scenario["request_text"].replace("; ", " — ")
    for said, placeholder in WORDS.items():
        words = words.replace(said, placeholder)
    (OUT / f"use-cases/{n}.json").write_text(json.dumps({
        "prompt": prompt.format(flight=flight, flight_cap=flight[0].upper() + flight[1:], words=words),
        "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
        "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}, indent=2) + "\n", encoding="utf-8")
    verifier = importlib.import_module(f"verifier_{n}")
    key = json.loads((SUB / f"tests/cases/{name}.json").read_text(encoding="utf-8"))["expected"]
    import booking  # noqa: E402

    assert verifier.EXPECTED[:-1] == ([f"Pre-approval: {booking.NAMES[c]}" for c in key["required_preauthorizations"]]
                                      or ["Pre-approval: none"]), n
    assert verifier.EXPECTED[-1].endswith({"zero": "0", "one": "1"}[key["reimbursable_checked_bags"]]), n
    print(n, verifier.EXPECTED)


# The plausible mistakes; each must change some case's answer.
def answer(n, facts_change=None, rules_change=None, bags_as_asked=False):
    verifier = importlib.import_module(f"verifier_{n}")
    facts = copy.deepcopy(verifier.FACTS)
    if facts_change:
        facts_change(facts)
    saved = {k: getattr(rules, k) for k in ("DOMESTIC_CAP", "INTERNATIONAL_CAP", "MIN_ADVANCE_DAYS", "LOW_FARE_BAND",
                                             "MAX_LOGICAL_CONNECTIONS")}
    if rules_change:
        for k, v in rules_change.items():
            setattr(rules, k, v)
    try:
        lines = booking.solve(n, facts)
    finally:
        for k, v in saved.items():
            setattr(rules, k, v)
    if bags_as_asked:
        lines[-1] = f"Reimbursable checked bags: {facts['checked_bags']}"
    return lines


def continental(facts):
    for record in facts["airports"].values():
        record["us_50_states_dc"] = record["continental_us"]


def by_country(facts):
    for record in facts["airports"].values():
        record["us_50_states_dc"] = record["country"] in ("US", "PR")


MISTAKES = {
    "domestic read as the continental US": {"facts_change": continental},
    "domestic read as any US airport, Puerto Rico included": {"facts_change": by_country},
    "a fare at the cap counted as over it": {"rules_change": {"DOMESTIC_CAP": 74999, "INTERNATIONAL_CAP": 149999}},
    "14 days ahead counted as too few": {"rules_change": {"MIN_ADVANCE_DAYS": 15}},
    "exactly $200 over counted as outside the band": {"rules_change": {"LOW_FARE_BAND": 19999}},
    "a fare with two connections allowed to set the lowest logical fare": {"rules_change": {"MAX_LOGICAL_CONNECTIONS": 9}},
    "every checked bag reimbursed": {"bags_as_asked": True},
}
for mistake, change in MISTAKES.items():
    caught = [n for n in CASES if answer(n, **change) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
