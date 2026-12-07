"""Writes un-staff-air-travel-audit's five cases from the student's scenarios: each case's booking-tool export
(search_results.csv) from the student's world, its use case and verifier. Checks the audit read back from the export
equals the student's oracle on its own world, and prints the student's broken variants. Every case's dates move with
the run ("dates": "relative"): the prompts hold placeholders, and the export's dates and the FACTS' are written counted
from the day the certifying officer writes (TODAY, the run's date; the shared benchmark/taskgen/relate.py). Run from the repo root."""

import hashlib
import importlib
import json
import sys
from datetime import date
from pathlib import Path

SUB = Path("submissions/un-staff-air-travel-audit")
TASK = Path("tasks/un-staff-air-travel-audit")
sys.path[:0] = [str(TASK / "verifiers"), "benchmark", str(Path(__file__).resolve().parents[3] / "benchmark/taskgen")]
import audit  # noqa: E402
import rules  # noqa: E402
import rundate  # noqa: E402
from audit import LABELS  # noqa: E402
from relate import dated_source, relative  # noqa: E402
from world import load_scenario, load_world  # noqa: E402

DATA = SUB / "src/plugin/data"
WORLD = load_world(DATA)

CASES = {
    "001": ("geneva-statistics-briefing", "a 121-minute connection counts as 120, so 659 minutes and economy",
            "Travel request to certify. Mekdes Alemu, a P-4 statistician in ECA's Statistics Division in Addis Ababa, "
            "is going to Geneva on official business to brief the Statistical Commission's bureau, flying out on "
            "{{+26d|%B %-d}}. She submitted the request on {{-2d|%B %-d}} and the ticket will be issued on "
            "{{+6d|%B %-d}}. She has "
            "proposed business class on Taurus Anatolia T6 702 to Istanbul, connecting to T6 1919 to Geneva. Her "
            "justification: \"Addis to Istanbul is just under five hours, the connection is two hours and a minute, "
            "then four hours to Geneva. That adds up to eleven hours of travel, so I've proposed business.\" The "
            "booking tool's options for the {{+26d|%o}} are attached. Does this comply?"),
    "002": ("mogadishu-field-mission", "a 721-minute night in Doha splits the journey into two short parts",
            "Forwarding a request I need to sign off. Pierre Lambert (P-5, DPPA Horn of Africa Team, Geneva) is joining "
            "a political mission assessment in Mogadishu on official business. He wants business class on Dune Pearl "
            "D5 96 Geneva to Doha on {{+19d|%B %-d}}, overnight in Doha, then D5 1271 to Mogadishu the next morning. "
            "Request submitted {{-10d|%B %-d}}, arrangements finalised {{-2d|%B %-d}}. In his words: \"Counting the night in Doha it's a "
            "23-hour journey, which is twice the eleven hours in the rules, so business all the way, please.\" What "
            "the booking tool found for {{+19d|%B %-d}} is attached. Is he entitled to it, and is anything else wrong?"),
    "003": ("new-york-hlpf-panel", "business is entitled on the 940-minute nonstop, but the request went in 20 days "
            "ahead", "can you audit Aisha Bello's trip? UN-Habitat, P-3 in Nairobi, official business, she's speaking "
            "on a panel at UN Headquarters in New York. Business on the Aurora Atlantic A4 52 nonstop from Nairobi to JFK on "
            "{{+17d|%B %-d}}. Her request went in on {{-3d|%B %-d}} and the ticket is being issued today. booking tool options attached"),
    "004": ("nairobi-procurement-clinic", "an instructor on training travel follows the staff rule, so business, "
            "but the Meridian Gulf fare is not the cheapest allowed",
            "Hi, I'd like a second opinion before I approve this one. Beatrix Hoffmann from UNIDO Procurement Services "
            "in Vienna is the instructor for the procurement certification clinic at the Nairobi campus, so it's "
            "travel for a learning and development course, but she's teaching it, not attending. She's proposed "
            "business on Meridian Gulf M8 130 Vienna to Dubai, connecting to M8 727 to Nairobi, on {{+24d|%B %-d}}. "
            "Request submitted {{-11d|%B %-d}}, ticket issued {{-1d|%B %-d}}. She writes: \"Flying through Dubai is a twelve-hour-plus "
            "day, so business, and I prefer Meridian Gulf for the lie-flat seat. The Doha routing is a bit cheaper, "
            "but it's twenty minutes shorter, so same difference, surely.\" The search results for {{+24d|%B %-d}} "
            "are attached. Is the trip compliant?"),
    "005": ("amman-refugee-briefing", "the Istanbul connection is 239 minutes slower than the nonstop, still under "
            "four hours, and the cheapest allowed",
            "Ingrid Solberg (UNHCR Division of International Protection, P-4, Geneva) is briefing partners on the "
            "regional refugee response plan in Amman, official business. She's booked economy on Taurus Anatolia T6 "
            "1922 Geneva to Istanbul and T6 812 on to Amman, on {{+19d|%B %-d}}. She submitted the request on {{-11d|%B %-d}} and "
            "the ticket was issued {{-1d|%B %-d}}. She asks: \"Our office manager says a connection that adds about four hours is "
            "never allowed, so do I have to switch to the nonstop?\" The options for the {{+19d|%o}} from the booking tool "
            "are attached. Is her trip compliant?"),
}

# The day each case's message is written (the run's date), from which its dates are counted.
TODAY = {"001": date(2027, 10, 13), "002": date(2027, 4, 14), "003": date(2027, 6, 25), "004": date(2027, 9, 10),
         "005": date(2027, 5, 5)}


def code(text):
    digest = hashlib.sha256(text.encode()).hexdigest().upper()
    letters = "".join(chr(65 + int(c, 16) % 26) for c in digest[:8])
    return f"{letters[:4]}-{letters[4:]}"


def export(facts):
    rows = ["Option,Airline,Cabin,Fare (USD),Flight,From,Departs,To,Arrives,Duration"]
    pool = sorted(rules.candidates(WORLD, facts), key=lambda it: rules.itinerary_segments(WORLD, it)[0]["depart_local"])
    for itinerary in pool:
        for cabin in ("economy", "business"):
            option = code(itinerary["itinerary_id"] + cabin + facts["scenario"])
            for seg in rules.itinerary_segments(WORLD, itinerary):
                carrier = WORLD["carriers"][seg["marketing_carrier"]]["name"]
                rows.append(",".join([option, carrier, cabin.title(), f"{itinerary['fares_cents'][cabin] / 100:.2f}",
                                      seg["flight"], seg["origin"], seg["depart_local"].replace("T", " "),
                                      seg["destination"], seg["arrive_local"].replace("T", " "),
                                      f"{seg['in_air_minutes'] // 60}h {seg['in_air_minutes'] % 60:02d}m"]))
    return "\n".join(rows) + "\n"


VERIFIER = '''"""Use case {case} of un-staff-air-travel-audit: {what}."""

from audit import check_answer, dated, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario({args})
EXPECTED = expected("{case}", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (sid, what, prompt) in CASES.items():
    facts = load_scenario(DATA, sid)
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "search_results.csv").write_text(relative(export(facts), TODAY[case]), encoding="utf-8")
    flights = [s["flight"] for s in rules.itinerary_segments(WORLD, WORLD["itineraries"][facts["proposed_itinerary_id"]])]
    args = (f'"{facts["traveler_category"]}", "{facts["trip_purpose"]}", "{facts["origin"]}", "{facts["destination"]}", '
            f'"{facts["departure_date"]}", "{facts["request_date"]}", "{facts["booking_date"]}", {json.dumps(flights)}, '
            f'"{facts["proposed_cabin"]}"')
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "dates": "relative",
            "files": {"search_results.csv": f"use-cases/files/{case}/search_results.csv"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, what=what, args=dated_source(args, TODAY[case])), encoding="utf-8")
    rundate.today = TODAY[case]
    importlib.reload(audit)
    mine = audit.expected(case, audit.scenario(facts["traveler_category"], facts["trip_purpose"], facts["origin"], facts["destination"],
                                   facts["departure_date"], facts["request_date"], facts["booking_date"], flights,
                                   facts["proposed_cabin"]))
    student = rules.oracle(WORLD, facts)
    assert mine == ([f"Entitled cabin: {student['entitled_cabin']}"] + [f"Violation: {LABELS[v]}" for v in student["violations"]]
                    + [f"Compliant: {'yes' if student['compliant'] else 'no'}"]), (mine, student)
    print(case, sid, mine)
    for broken in json.loads((SUB / "tests/cases" / f"{sid}.json").read_text())["broken"]:
        print("    broken:", broken["why"], broken["change"])
