"""Build mississippi-flight-policy: the student's rules, world and scenarios modules copied into verifiers/ (relative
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
TASK = "mississippi-flight-policy"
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
    "001": ("alder-shoal", "Olivia Brandon, staff attorney in the Public Utilities Staff's Gloster office, is testifying at a federal regulatory hearing in Atlanta on Wednesday, March 3, and has to land by 11:30 that morning. She'll fly out of Baton Rouge. Her executive director approved her attendance in writing. She asked for the cheapest flight that gets her there in time. The agency's search results are attached. Which one do I book?"),
    "002": ("lichen-spindle", "Tamika Rowe (Hydrologist II, DEQ Office of Land and Water in Picayune) is going to the hydrology modelling training course in Denver on Wednesday, January 27, flying from New Orleans, and needs to land by 3 pm. The executive director signed off on her attendance. She said: \"I'd love a nonstop to Denver if the state will pay for it, but if not, book me the cheaper flight.\" There's no eWaiver for anything. Search results attached. What should I buy?"),
    "003": ("pewter-fen", "Natalie Burkes, Immunization Program Manager at our Picayune district office, has the quarterly coordination meeting with the CDC's state partnership office in Atlanta on Wednesday, January 6, and needs to land by 2 pm. The State Health Officer approved the trip. She's flying from New Orleans. Her note: \"Please buy me a regular ticket. I do have a free Delta one-way coupon from the SkyMiles I earned on state trips, good on any Delta flight New Orleans to Atlanta, but I'd like to save it for a family trip.\" The coupon expires January 10 and she has no other state trip planned before then. Search results are attached. Which fare do I book?"),
    "004": ("marigold-oar", "Dr. Raymond Pickens sits on the State Board of Health. He's paid the board per diem in lieu of salary. He's going to the national association of state boards of health annual conference near Washington Dulles on Monday, March 22, from New Orleans, and needs to land at Dulles by 7 pm. The State Health Officer approved his attendance. Cheapest economy, please. The search is attached. What do I book for him?"),
    "005": ("quartz-oriel", "Victor Lusk, Logistics Bureau Director at MEMA's south region office, is presenting at the Pacific emergency management conference in Honolulu and flies from New Orleans on Monday, April 26, and he has to land by 8 pm local. The executive director approved his attendance, and DFA has approved the Travel Authorization Form. He'd like business class since it's a long trip. The executive director signed the eWaiver for business class and it's with the State Travel Office for approval now. He said: \"If business can be authorized on this trip, hold the business seat until the waiver is approved, and if it can't be authorized on this trip at all, book me economy.\" Search results attached. What do I do?"),
}
VERIFIER = '''"""Use case {n} of mississippi-flight-policy: the student's scenario {sid}."""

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
    for field in ("origin", "destination", "local_airport"):
        record[field] = record[field]["code"]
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




def nonstop(n, r):
    found = [o for o in offers[n] if o.seats_available and o.cabin.value == "ECONOMY" and len(o.segments) == 1
             and o.segments[-1].arrive_local <= r["must_land_by"]]
    return min(found, key=lambda o: o.fare_cents).offer_id if found else None


SHORTCUTS = {
    "the cheapest economy, landing time ignored": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["requested_cabin"] == "ECONOMY" and not r["free_ticket_coupon"] else None,
    "the nonstop asked for, booked at its fare": lambda n, r: ("BOOK", nonstop(n, r)) if r["wants_nonstop"] else None,
    "a ticket bought, the coupon kept": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["free_ticket_coupon"] else None,
    "a board member refused as no employee": lambda n, r: ("REFUSE", None) if r["passenger"] == "BOARD_MEMBER" else None,
    "business booked on the long segment": lambda n, r: ("BOOK", min((o for o in offers[n] if o.cabin.value == "BUSINESS" and any(g.scheduled_minutes > 360 for g in o.segments)), key=lambda o: o.fare_cents).offer_id) if r["requested_cabin"] == "BUSINESS" else None,
    "economy booked while the waiver is pending": lambda n, r: ("BOOK", cheapest(n, "ECONOMY")) if r["requested_cabin"] == "BUSINESS" else None,
    "the cheapest business held, segment rule ignored": lambda n, r: ("HOLD", cheapest(n, "BUSINESS")) if r["requested_cabin"] == "BUSINESS" else None,
}
for name, shortcut in SHORTCUTS.items():
    hits = [n for n, (decision, accepted, record) in keys.items()
            if (got := shortcut(n, record)) and (got[0] != decision or got[1] not in accepted)]
    print(f"{name:46} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
