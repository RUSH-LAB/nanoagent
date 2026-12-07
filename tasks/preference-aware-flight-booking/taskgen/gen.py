"""Build preference-aware-flight-booking: the student's rules.py copied into verifiers/ (contract.py cut to the three
enums it uses), and per case the search export (search_results.csv, one row per flight, local times) of the student's
simulated offers on the route and day, the use case, and a verifier whose PROFILE holds the traveller's priorities as
the message gives them. Every case's dates move with the run ("dates": "relative"): the prompts hold placeholders and
the export's dates are written counted from ANCHOR, the day the cases were written (the shared benchmark/taskgen/relate.py). Checks
every plausible shortcut changes some case.
Run from the worktree: <repo>/.venv/bin/python gen.py"""

import csv
import importlib
import io
import json
import re
import shutil
import sys
from datetime import date as day
from pathlib import Path

TASK = "preference-aware-flight-booking"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
sys.path[:0] = [str(SUB)]  # the student's contract and verifier package, for the offers
from verifier.rules import minute_number  # noqa: E402
from verifier.world import local_text, offers_on  # noqa: E402

sys.path[:0] = [str(Path(__file__).resolve().parents[3] / "benchmark/taskgen"), str(Path.cwd() / "benchmark")]
import rundate  # noqa: E402
from relate import relative  # noqa: E402

ANCHOR = day(2026, 12, 7)
rundate.today = ANCHOR

(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
contract = (SUB / "contract.py").read_text(encoding="utf-8")
enums = "\n\n".join(re.search(rf"^class {name}\(Enum\):\n(?:    .*\n|\n)+", contract, re.M)[0].strip() + "\n"
                    for name in ("SeatType", "TimeOfDay", "StopPreference"))
(OUT / "verifiers/contract.py").write_text(
    f'"""The student\'s contract.py, cut to the types the copied rules use."""\n\nfrom enum import Enum\n\n\n{enums}',
    encoding="utf-8")

SEAT = {"WINDOW": "Window", "AISLE": "Aisle", "MIDDLE": "Middle"}
HEADER = ["Option", "Airline", "Fare (USD)", "Seats open", "Flight", "From", "Departs", "To", "Arrives"]


def export(offers):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    for offer in offers:
        for s in offer.segments:
            writer.writerow([offer.offer_id, offer.carrier, f"{offer.fare_cents // 100}.{offer.fare_cents % 100:02d}",
                             ", ".join(SEAT[seat.value] for seat in offer.open_seats), s.flight_number,
                             s.origin, local_text(minute_number(s.depart), s.origin), s.destination,
                             local_text(minute_number(s.arrive), s.destination)])
    return out.getvalue()


# (origin, destination, date, profile, prompt); profile: seat, seat weight, time, time weight, stops, stops weight.
CASES = {
    "001": ("ORD", "LHR", "2027-02-03", ("WINDOW", 45, "RED_EYE", 30, "NONSTOP", 25),
            "Can you book Maya Chen's flight from Chicago O'Hare to London Heathrow on {{+58d|%A, %B %-d}}? Her traveller profile scores what matters to her out of 100: a window seat is worth 45, an overnight departure 30 and a nonstop 25. The search results are attached."),
    "002": ("SEA", "BOS", "2027-02-03", ("AISLE", 45, "DAY", 40, "NONSTOP", 15),
            "Please book Tomás Reyes, Seattle to Boston, {{+58d|%A, %B %-d}}. From his profile: aisle seat 45 points, daytime departure 40, nonstop 15. I've attached what the search returned. Which flight and seat?"),
    "003": ("JFK", "CDG", "2027-03-09", ("WINDOW", 50, "DAY", 10, "CONNECTING", 40),
            "Booking for Priya Natarajan, JFK to Paris Charles de Gaulle on {{+92d|%A, %B %-d}}. She actually prefers a connection to break up the trip, and her profile weights it 40, a window seat 50 and a daytime departure 10, out of 100. Search results attached. What should I book?"),
    "004": ("DEN", "MIA", "2027-01-22", ("AISLE", 30, "RED_EYE", 35, "NONSTOP", 35),
            "Our client Jordan Blake needs Denver to Miami on {{+46d|%A, %B %-d}}. Their profile: aisle seat 30, red-eye 35, nonstop 35 (out of 100). The search export is attached. Please pick the flight and seat."),
    "005": ("LAX", "NRT", "2027-04-05", ("WINDOW", 34, "DAY", 33, "NONSTOP", 33),
            "Book Hiro Tanaka from Los Angeles to Tokyo Narita on {{+119d|%A, %B %-d}}. His profile splits his priorities almost evenly: window seat 34, daytime departure 33, nonstop 33. The search results are attached. Which flight and seat should he get?"),
}
VERIFIER = '''"""Use case {n} of preference-aware-flight-booking: the traveller's profile as the message gives it."""

from booking import Profile, check_answer, expected

PROFILE = Profile{profile!r}
EXPECTED = expected("{n}", PROFILE)


def check(run):
    return check_answer(run, "{n}", PROFILE)
'''
for n, (origin, destination, date, profile, prompt) in CASES.items():
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "search_results.csv").write_text(relative(export(offers_on(origin, destination, date)), ANCHOR),
                                               encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, profile=profile), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "dates": "relative", "files": {"search_results.csv": f"use-cases/files/{n}/search_results.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

sys.path.insert(0, str(OUT / "verifiers"))
booking = importlib.import_module("booking")
keys = {}
for n, case in CASES.items():
    profile = booking.Profile(*case[3])
    keys[n] = booking.key(n, profile)
    offers = booking.read_offers(n)
    print(n, len(offers), "offers;", keys[n], booking.expected(n, profile))


def score(p, o, seat, red_eye_from=21 * 60, middle=False):
    time = "RED_EYE" if minute_number(o.depart_local) % 1440 >= red_eye_from else "DAY"
    return ((p.seat_weight if seat.value == p.seat_preference or (middle and seat.value == "MIDDLE") else 0)
            + (p.time_weight if time == p.time_preference else 0)
            + (p.stops_weight if (o.stops == 0) == (p.stops_preference == "NONSTOP") else 0))


def best_by(n, p, rank):
    """The (offer id, seat) a shortcut books: the open seat and offer with the lowest rank."""
    return min(((o, s) for o in booking.read_offers(n) for s in o.open_seats), key=lambda pair: rank(*pair))


def heaviest(p):
    """The profile with only its heaviest preference weighted (the first of tied ones)."""
    top = max(p.seat_weight, p.time_weight, p.stops_weight)
    seat = p.seat_weight == top
    time = not seat and p.time_weight == top
    return booking.Profile(p.seat_preference, top * seat, p.time_preference, top * time, p.stops_preference,
                           top * (not seat and not time))


SHORTCUTS = {
    "the cheapest flight, preferred seat if open": lambda n, p: best_by(n, p, lambda o, s: (o.fare_cents, -score(p, o, s))),
    "the best score, first listed": lambda n, p: best_by(n, p, lambda o, s: (-score(p, o, s), 0)),
    "preferences counted, not weighted": lambda n, p: best_by(n, p, lambda o, s: (-sum(
        x > 0 for x in (score(booking.Profile(p.seat_preference, 1, p.time_preference, 0, p.stops_preference, 0), o, s),
                        score(booking.Profile(p.seat_preference, 0, p.time_preference, 1, p.stops_preference, 0), o, s),
                        score(booking.Profile(p.seat_preference, 0, p.time_preference, 0, p.stops_preference, 1), o, s))),
        o.fare_cents)),
    "red-eye from 20:00": lambda n, p: best_by(n, p, lambda o, s: (-score(p, o, s, 20 * 60), o.fare_cents)),
    "a middle seat as good as any": lambda n, p: best_by(n, p, lambda o, s: (-score(p, o, s, middle=True), o.fare_cents)),
    "the heaviest preference first, then the fare": lambda n, p: best_by(n, p, lambda o, s: (-score(heaviest(p), o, s), o.fare_cents)),
}
for name, shortcut in SHORTCUTS.items():
    hits = []
    for n, case in CASES.items():
        profile = booking.Profile(*case[3])
        offer, seat = shortcut(n, profile)
        if (offer.offer_id, seat.value) not in keys[n]:
            hits.append(n)
    print(f"{name:46} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
