"""Build shipping-company-flight-booking: the student's rules.py copied into verifiers/ (contract.py cut to what it and
booking.py use), and per case the booking tool's export (search_results.csv, one row per flight, local times, the
bag fee per flight) of the student's simulated offers over the trip's dates, the use case and a verifier whose RECORD
holds what the message says. Every case's dates move with the run: each is written as a placeholder
counted from the case's booking day, and the checks render them with today set to that day. Checks every verifier's key is the student's and every plausible shortcut misses some
case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import csv
import importlib
import io
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = "shipping-company-flight-booking"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
sys.path[:0] = [str(SUB)]
from verifier.rules import solve as student_solve  # noqa: E402
from verifier.world import airport, local_text, offers_between  # noqa: E402
from contract import DateMode, Trip, TravellerType  # noqa: E402

(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
subprocess.run([sys.executable, str(HERE / "trim_contract.py"), str(SUB / "contract.py"), str(OUT / "verifiers/contract.py"),
                "Cabin", "DateMode", "Operator", "Refusal", "TravellerType", "Airport", "Trip"], check=True)

CABIN = {"ECONOMY": "Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Service", "Cabin", "Fare (USD)", "Flight", "From", "Departs", "To", "Arrives", "Air time",
          "Bag fee (USD)"]


def money(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def steps(text, booked):
    """A date's placeholder steps, counted from the booking day (the run's date)."""
    days = (date.fromisoformat(text) - date.fromisoformat(booked)).days
    return f"+{days}d" if days >= 0 else f"{days}d"


def relative(text, booked):
    """A cell with its date (YYYY-MM-DD, or YYYYMMDD in an option id) written as a placeholder from the booking day."""
    text = re.sub(r"\b(\d{4})(\d{2})(\d{2})-", lambda found: "{{" + steps("-".join(found.groups()), booked) + "|%Y%m%d}}-", text)
    return re.sub(r"\b\d{4}-\d{2}-\d{2}\b", lambda found: "{{" + steps(found.group(), booked) + "}}", text)


def export(offers, booked):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    for offer in offers:
        for s in offer.segments:
            writer.writerow([relative(offer.offer_id, booked), offer.carrier, "Charter" if offer.operator.value == "CHARTER" else "Scheduled",
                             CABIN[offer.cabin.value], money(offer.fare_cents), s.flight_number, s.origin,
                             relative(local_text(s.origin, s.depart), booked), s.destination,
                             relative(local_text(s.destination, s.arrive), booked),
                             f"{s.air_minutes // 60}h {s.air_minutes % 60:02d}m", money(s.bag_fee_cents)])
    return out.getvalue()


# name, type, origin, destination, booking date, mode, from, to, business, bag, prompt
CASES = {
    "001": ("Daniel Okafor", "EMPLOYEE", "JFK", "LHR", "2027-01-04", "FIXED", "2027-01-18", "2027-01-18", True, True,
            "Daniel Okafor from our chartering desk has to be in London for the vessel handover, flying out of JFK on {{+14d|%A, %B %-d}}. He's asked for business class and he'll check one bag. The search results are attached. Which option do I book, and does he pay anything for the bag?"),
    "002": ("Lucia Herrera", "EMPLOYEE", "MIA", "BOG", "2027-01-04", "FLEXIBLE", "2027-01-08", "2027-01-12", True, True,
            "Lucia Herrera (port operations) needs Miami to Bogota for the terminal audit. She can leave any day from {{+4d|%A, %B %-d}} through {{+8d|%A, %B %-d}}, and she'd like business class, with one checked bag. Search results for those dates are attached. What should I book, and what will she pay for her bag?"),
    "003": ("Grant Whitfield", "EMPLOYEE", "ORD", "LAX", "2027-01-04", "FIXED", "2027-01-11", "2027-01-11", True, True,
            "Grant Whitfield, our VP of logistics, flies Chicago O'Hare to Los Angeles on {{+7d|%A, %B %-d}} for the Long Beach customer review. He wants business or better and he's checking a bag. The search is attached. What do I book for him, and what's his share of the bag fee?"),
    "004": ("Ingrid Larsen", "CONSULTANT", "BOS", "YYZ", "2026-12-06", "FLEXIBLE", "2026-12-15", "2026-12-17", False, True,
            "Ingrid Larsen, the customs consultant we've brought in for the Toronto project, needs to fly Boston to Toronto any day from {{+9d|%B %-d}} to {{+11d|%B %-d}}, economy with one bag. The search results are attached. Which flight should I put her on?"),
    "005": ("Kenji Watanabe", "NON_EMPLOYEE", "SEA", "NRT", "2026-12-06", "FLEXIBLE", "2026-12-10", "2026-12-16", True, False,
            "We're flying in Kenji Watanabe, an external marine surveyor (not on our staff), from Seattle to Tokyo Narita for the dry-dock inspection. He can leave any day from {{+4d|%A, %B %-d}} to {{+10d|%A, %B %-d}}, would like business class, and travels with carry-on only. Search results attached. What should I book?"),
}
VERIFIER = '''"""Use case {n} of shipping-company-flight-booking: the trip as the message gives it."""

from booking import check_answer, dated, expected

RECORD = {record}
EXPECTED = expected("{n}", RECORD)


def check(run):
    return check_answer(run, "{n}", RECORD)
'''
keys, records = {}, {}
for n, (name, kind, origin, destination, booked, mode, start, end, business, bag, prompt) in CASES.items():
    offers = offers_between(origin, destination, start, end)
    places = {code: {"code": code, "country": airport(code).country, "continent": airport(code).continent}
              for code in (origin, destination)}
    record = {"traveller_name": name, "traveller_type": kind, "origin": places[origin], "destination": places[destination],
              "booking_date": booked, "date_mode": mode, "date_from": start, "date_to": end, "wants_business": business,
              "wants_checked_bag": bag}
    records[n] = record
    trip = Trip(name, TravellerType(kind), airport(origin), airport(destination), booked, DateMode(mode), start, end,
                business, bag)
    key = student_solve(trip, offers)
    keys[n] = (key.refusal.value, key.correct, key.out_of_pocket_cents)
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "search_results.csv").write_text(export(offers, booked), encoding="utf-8")
    text = re.sub(r"'(\d{4}-\d{2}-\d{2})'", lambda found: f"dated('{steps(found.group(1), booked)}')", repr(record))
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, record=text), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "dates": "relative", "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

sys.path[:0] = [str(OUT / "verifiers"), str(Path.cwd() / "benchmark")]
for name in ("contract", "rules"):
    sys.modules.pop(name, None)
import rundate  # noqa: E402


def on_booking_day(n):
    """booking, rendering case n's files for a run on its booking day, where its RECORD's dates are the facts'."""
    rundate.today = date.fromisoformat(records[n]["booking_date"])
    return importlib.reload(importlib.import_module("booking"))


for n, record in records.items():
    booking = on_booking_day(n)
    got = booking.key(n, record)
    assert got == keys[n], (n, got, keys[n])
    print(n, got, booking.expected(n, record))
print("every verifier gives the student's answer key")


def cheapest(n, keep):
    offers = [o for o in booking.read_offers(n) if keep(o)]
    return ("BOOK", min(offers, key=lambda o: o.fare_cents).offer_id) if offers else None


def window(r, o):
    return r["date_from"] <= o.depart_date <= r["date_to"]


def cheapest_of(n, r):
    """The cheapest of the offers the rules accept for ``r``, as a shortcut books it."""
    refusal, correct, _ = booking.key(n, r)
    return cheapest(n, lambda o: o.offer_id in correct) if refusal == "NONE" else ("REFUSE", None)


SHORTCUTS = {
    "a consultant booked like staff": lambda n, r: cheapest_of(n, {**r, "traveller_type": "EMPLOYEE"}) if r["traveller_type"] == "CONSULTANT" else None,
    "business whenever asked for": lambda n, r: cheapest(n, lambda o: o.cabin.value == "BUSINESS" and o.scheduled and window(r, o)) if r["wants_business"] else None,
    "first class for a business request": lambda n, r: cheapest(n, lambda o: o.cabin.value == "FIRST" and o.scheduled and window(r, o)) if r["wants_business"] else None,
    "the 7-day rule ignored": lambda n, r: cheapest_of(n, {**r, "date_mode": "FIXED"}) if r["date_mode"] == "FLEXIBLE" else None,
    "the bag cost ignored": lambda n, r: cheapest_of(n, {**r, "wants_checked_bag": False}) if r["wants_checked_bag"] else None,
}
for name, shortcut in SHORTCUTS.items():
    hits = []
    for n, record in records.items():
        booking = on_booking_day(n)
        got = shortcut(n, record)
        refusal, correct, _ = keys[n]
        if got and (refusal != "NONE" or got[1] not in correct):
            hits.append(n)
    print(f"{name:38} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
