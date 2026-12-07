"""Build lsu-pm13-flight-policy: the student's rules, world and scenarios modules copied into verifiers/ (relative
imports made absolute, contract.py cut to what they use), and per case the booking tool's export (search_results.csv,
one row per flight) of the student's scenario search, the use case and a verifier whose RECORD holds what the
coordinator's message says. Checks every verifier's answer is the student's answer key and every plausible shortcut
changes some case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import csv
import dataclasses
import importlib
import io
import json
import re
import shutil
import subprocess
import sys
from enum import Enum
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = "lsu-pm13-flight-policy"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
todo, done = ["rules", "world", "scenarios"], set()
while todo:
    name = todo.pop()
    if name in done:
        continue
    done.add(name)
    text = (SUB / "verifier" / f"{name}.py").read_text(encoding="utf-8")
    todo += re.findall(r"^from \.(\w+) import", text, re.M)
    text = re.sub(r"^from \.(\w+) import", r"from \1 import", text, flags=re.M)
    (OUT / "verifiers" / f"{name}.py").write_text(text, encoding="utf-8")
used = sorted({name.strip() for module in [*done, "booking"] for line in re.findall(
    r"^from contract import (\([^)]*\)|.+)$", (OUT / "verifiers" / f"{module}.py").read_text(encoding="utf-8"), re.M)
    for name in line.strip("()").split(",") if name.strip()})
subprocess.run([sys.executable, str(HERE / "trim_contract.py"),
                str(SUB / "contract.py"), str(OUT / "verifiers" / "contract.py"), *used], check=True)

CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]


def plain(value):
    if isinstance(value, Enum):
        return value.value
    if dataclasses.is_dataclass(value):
        return {field.name: plain(getattr(value, field.name)) for field in dataclasses.fields(value)}
    if isinstance(value, list):
        return [plain(item) for item in value]
    return value


def export(offers):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    for offer in offers:
        for direction, segments in (("Outbound", offer.segments), ("Return", offer.return_segments)):
            for s in segments:
                writer.writerow([offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents // 100}.{offer.fare_cents % 100:02d}",
                                 "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
                                 direction, s.flight_number, s.origin, s.depart_local, s.destination, s.arrive_local,
                                 f"{s.scheduled_minutes // 60}h {s.scheduled_minutes % 60:02d}m"])
    return out.getvalue()


CASES = {
    "001": ("palmetto-gale", "Camille Doucet (Professor, Oceanography and Coastal Sciences, LSU A&M) is going to Tokyo for the Pacific Rim coastal hazards meeting, flying out of Houston on Tuesday, January 12. She'd like business class on the nonstop if the University will cover it, and she won't pay any of it herself. Her trip authorization from Dana Thibodeaux and the Global Travel office's approval for travel outside the US (Renee Fontenot) are both signed. Search results from the agency are attached. What should I book?"),
    "002": ("sorrel-harbor", "Brenda Savoie, Regional Director with the LSU AgCenter Extension, needs Houston to Atlanta on Friday, December 4, for the extension directors' meeting. Her words: \"Please put me on Delta: I'm chasing Diamond Medallion status this year and this trip would get me there, even if it's a bit more than the others.\" Her supervisor Dana Thibodeaux signed the trip authorization. The agency's search is attached, which one do I buy?"),
    "003": ("plover-cistern", "Isabel Cormier, assistant professor in Plant Pathology on the Baton Rouge campus, is flying Houston to Mexico City on Monday, January 25, then driving to the research plots in Guerrero state for two weeks of field sampling. Economy is fine. Her trip authorization (Dana Thibodeaux) and the Global Travel office's approval for travel outside the US (Renee Fontenot) are signed. Note the State Department has Guerrero at Level 4, Do Not Travel. Search results attached. Can I go ahead and ticket her?"),
    "004": ("willet-copper", "Professor Paul Dupuis in Chemistry is going to the ACS meeting in San Diego on Tuesday, December 15, and his own ticket is already booked and his trip authorized. He's asked us to book his wife, Jennifer, a seat on his flight from Houston so she can come along. I've attached the search. Which fare should I put her on?"),
    "005": ("catalpa-ferry", "Request from Rachel Boudreaux, Director of the Office of Sponsored Programs (LSU A&M): \"Business class to Los Angeles on Tuesday, December 8, please, on the morning United flight from Houston, for the federal research administrators' regional meeting. I know the University only covers coach. I'll pay the difference myself, up to $411.\" Her trip authorization from Dana Thibodeaux is signed. Search results are attached. What do I book?"),
}
VERIFIER = '''"""Use case {n} of lsu-pm13-flight-policy: the student's scenario {sid}."""

from booking import check_answer, expected

# What the coordinator's message says, as the student's trip record.
RECORD = {record}
EXPECTED = expected("{n}", RECORD)


def check(run):
    return check_answer(run, "{n}", RECORD)
'''
keys = {}
for n, (sid, prompt) in CASES.items():
    trip, offers, slots, key = answer_key(scenario(sid))
    record = plain(trip)
    record["origin"], record["destination"] = record["origin"]["code"], record["destination"]["code"]
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "search_results.csv").write_text(export(offers), encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, sid=sid, record=repr(record)), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    keys[n] = ({"BOOK": "BOOK", "FLAG_FOR_APPROVAL": "HOLD", "REFUSE": "REFUSE"}[key["decision"].value], key["offer_ids"], record)
    print(n, sid, keys[n][:2], [slots[o] for o in key["offer_ids"]])

sys.path.insert(0, str(OUT / "verifiers"))
booking = importlib.import_module("booking")
for n, (decision, accepted, record) in keys.items():
    assert booking.key(n, record) == (decision, accepted), (n, booking.key(n, record), decision, accepted)
print("every verifier gives the student's answer key")

# Plausible shortcuts, each as the (decision, offer) it gives for a case; each must miss some case's key.
offers = {n: booking.read_offers(n) for n in CASES}


def cheapest(n, cabin=None, carrier=None):
    found = [o for o in offers[n] if o.seats_available and (cabin is None or o.cabin.value == cabin) and (carrier is None or o.carrier == carrier)]
    return min(found, key=lambda o: o.fare_cents).offer_id if found else None


SHORTCUTS = {
    "business whenever a segment is over 10 hours": lambda n, r: ("BOOK", cheapest(n, "BUSINESS")) if r["requested_cabin"] == "BUSINESS" and any(
        s.scheduled_minutes > 600 for o in offers[n] for s in o.segments) else None,
    "business when the traveller pays something": lambda n, r: ("BOOK", cheapest(n, "BUSINESS")) if r["requested_cabin"] == "BUSINESS" and r["traveller_pays_up_to_cents"] else None,
    "the airline asked for, for its points": lambda n, r: ("BOOK", cheapest(n, "ECONOMY", r["requested_airline"])) if r["requested_airline"] else None,
    "booked once the US-exit approval is signed": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["destination_advisory"] != "NONE" else None,
    "a spouse booked like the employee": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["traveller_kind"].startswith("SPOUSE") else None,
}
for name, shortcut in SHORTCUTS.items():
    hits = [n for n, (decision, accepted, record) in keys.items()
            if (got := shortcut(n, record)) and (got[0] != decision or got[1] not in accepted)]
    print(f"{name:46} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
