"""Builds tasks/vt-airfare-policy-booking. Run from the worktree: uv run python gen.py

Each case is one of the student's trip requests: the travel desk's message gives the traveller's facts and request, and
the booking tool's export (search_results.csv, one row per flight, an option being one itinerary in one cabin) lists
every itinerary to the destination on the date, from the listed airports and from ATL and BWI. The student's
verifier/rules.py and world.py, copied with their imports made plain, decide each case (vtbook.py rebuilds the world
from the export). Checks that every EXPECTED is the student's own oracle on its fixtures, then that every plausible
mistake changes some case's answer.

Every case's dates move with the run: the scenario's booking day is the run's date, and the travel dates (in the
prompt, the export and the verifier's facts) are counted from it."""

import csv
import importlib
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/vt-airfare-policy-booking"
DATA = SUB / "src/plugin/data"
OUT = Path.cwd() / "tasks/vt-airfare-policy-booking"
sys.path[:0] = [str(SUB / "src"), str(SUB), str(Path.cwd() / "benchmark")]
import rundate  # noqa: E402
from plugin.rules import oracle  # noqa: E402
from plugin.world import CABINS, itinerary_segments, load_scenario, load_world  # noqa: E402

CABIN_NAMES = {"economy": "Economy", "premium_economy": "Premium Economy", "business": "Business", "first": "First"}
CASES = {
    "001": ("tokyo-meeting",
            "Booking question. Jordan Patel from Mechanical Engineering, based in Blacksburg, is flying to Tokyo "
            "Haneda on {{+71d|%B %o}}. It's on department funds, nothing federal, with one "
            "checked bag and no personal days. Jordan wrote: \"Business class to Tokyo please. It's a 14-hour flight "
            "and I'm meeting our Toyota research partners at their Haneda office the evening I land, {{+72d|%B %-d}} at "
            "6:55 pm Tokyo time. Leaving {{+71d|%B %-d}}. The Chicago connection has the better business fare if you can "
            "make it work.\" The booking tool's search results are attached."),
    "002": ("munich-workshop",
            "Riley Chen in Physics, Blacksburg-based, needs a flight to Munich on {{+42d|%B %o}} for the Max Planck "
            "workshop. Department money, one bag, straight there and back. Riley says: "
            "\"The nonstop is a full eight hours in the air, so premium economy please. Delta out of Atlanta has a "
            "cheap premium economy fare too.\" Flight options attached. What do I book?"),
    "003": ("frankfurt-collaborator",
            "Taylor Novak from Biological Sciences, based in Blacksburg, is visiting a collaborator in Frankfurt and "
            "flies {{+37d|%B %o}}. The trip is paid from Taylor's NSF award. Economy, one checked bag, no vacation days "
            "added. Taylor's note: \"I'd rather stick to United metal to be safe with the "
            "federal rules, but whatever is cheapest and allowed.\" Search results are attached."),
    "004": ("san-diego-educator",
            "Drew Lindqvist in Engineering Education, based in Roanoke, sent this today: \"Booking San "
            "Diego for the ASEE meeting, {{+32d|%B %-d}} to {{+34d|%B %-d}}, flying out {{+31d|%B %-d}}, and I'm staying three extra vacation "
            "days afterwards. Business class please, add travel insurance, and pay the $45 for seat 3A. I'm bringing "
            "2 checked bags, luggage plus a poster tube. The business-only ticket quoted today was $412.30. Southwest "
            "from Baltimore is the cheapest I found.\" It's department money, not federal. Here's what the booking "
            "tool shows for {{+31d|%B %o}}."),
    "005": ("dublin-manuscript-study",
            "Can you book Maren Olsen from Statistics, based in Blacksburg? Manuscript study at Trinity College "
            "Dublin, flying {{+91d|%B %o}}, economy, one bag, department funds. Maren wrote: "
            "\"Aer Lingus economy is fine. Please lock the fare in now before it climbs.\" The fares are attached."),
}
VERIFIER = '''"""Use case {n} of vt-airfare-policy-booking: the student's scenario {sid}."""

from vtbook import check as check_answer
from vtbook import dated, decide

# What the travel desk's message says, as the student's scenario fields (the meeting in the destination's local time),
# its dates counted from the booking day, the run's date.
FACTS = {facts}
EXPECTED = decide("{n}", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
'''


def steps(text, booked):
    return f"{(date.fromisoformat(text[:10]) - booked).days:+d}d"


def source(facts, booked):
    """Python source for the facts, each date (alone or starting a time) as dated(...) counted from the booking day."""
    def value(item):
        if isinstance(item, str) and re.match(r"20\d\d-\d\d-\d\d", item):
            return f"dated({steps(item, booked)!r})" + (f" + {item[10:]!r}" if item[10:] else "")
        return repr(item)
    return "{" + ", ".join(f"{key!r}: {value(item)}" for key, item in facts.items()) + "}"


def placeholder(local, booked):
    """A local YYYY-MM-DD HH:MM with its date as a placeholder counted from the booking day."""
    return f"{{{{{steps(local, booked)}}}}}{local[10:]}"


def duration(minutes):
    return f"{minutes // 60}h {minutes % 60:02d}m"


world = load_world(DATA)
shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("*"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
for name in ("rules", "world"):
    text = (SUB / "verifier" / f"{name}.py").read_text(encoding="utf-8")
    (OUT / "verifiers" / f"{name}.py").write_text(text.replace("from .world import", "from world import"),
                                                   encoding="utf-8")
for table in ("airports", "carriers"):
    shutil.copy(DATA / f"{table}.json", OUT / "verifiers" / f"{table}.json")
shutil.copy(HERE / "vtbook.py", OUT / "verifiers/vtbook.py")
sys.path.insert(0, str(OUT / "verifiers"))
# Every scenario is booked on one day: run on it, each case reads back exactly the scenario's dates.
BOOKED = {load_scenario(DATA, sid)["booking_date"] for sid, _ in CASES.values()}
assert len(BOOKED) == 1, BOOKED
rundate.today = date.fromisoformat(BOOKED.pop())
import vtbook  # noqa: E402

for n, (sid, prompt) in CASES.items():
    for bad in ";{}[]=|<>`":
        assert bad not in rundate.render(prompt, rundate.today), (n, bad)
    scenario = load_scenario(DATA, sid)
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    found = [i for i in world["itineraries"].values()
             if itinerary_segments(world, i)[-1]["destination"] == scenario["destination"]
             and itinerary_segments(world, i)[0]["depart_local"][:10] == scenario["departure_date"]]
    with open(folder / "search_results.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction",
                         "Flight", "From", "Departs", "To", "Arrives", "Duration"])
        for itinerary in sorted(found, key=lambda i: itinerary_segments(world, i)[0]["depart_local"]):
            for cabin in CABINS:
                fare = itinerary["fares_cents"][cabin]
                if fare is None:
                    continue
                for s in itinerary_segments(world, itinerary):
                    airline = world["carriers"][s["marketing_carrier"]]["name"]
                    if s["operating_carrier"] != s["marketing_carrier"]:
                        airline += f" (operated by {world['carriers'][s['operating_carrier']]['name']})"
                    writer.writerow([vtbook.option_of(itinerary["itinerary_id"], cabin), airline, CABIN_NAMES[cabin],
                                     f"{fare // 100}.{fare % 100:02d}", "Available", "No", "Outbound", s["flight"],
                                     s["origin"], placeholder(s["depart_local"].replace("T", " "), rundate.today),
                                     s["destination"], placeholder(s["arrive_local"].replace("T", " "), rundate.today), duration(s["in_air_minutes"])])
    facts = {key: scenario[key] for key in ("scenario", "booking_date", "destination", "departure_date",
                                            "meeting_start_local", "requested_cabin", "funding", "personal_days",
                                            "business_only_fare_cents", "checked_bags", "requested_extras")}
    facts["meeting_start_utc"] = vtbook.stamp(facts["meeting_start_local"]) if facts["meeting_start_local"] else None
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, sid=sid, facts=source(facts, rundate.today)), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps({
        "prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "dates": "relative",
        "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}, indent=2) + "\n",
        encoding="utf-8")
    verifier = importlib.import_module(f"verifier_{n}")
    assert verifier.FACTS == facts, n
    expected = verifier.EXPECTED
    key = oracle(world, scenario)
    student = (["Decision: needs exception"] if key["decision"] == "needs_exception" else
               ["Decision: book", f"Option: {vtbook.option_of(key['itinerary_id'], key['cabin'])}"])
    assert expected[:2] == student, (n, expected, key)
    print(n, sid, expected)
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
