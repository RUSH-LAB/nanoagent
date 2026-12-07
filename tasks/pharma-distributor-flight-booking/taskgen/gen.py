"""Writes pharma-distributor-flight-booking's five cases (search_results.csv, use case, verifier). Run from the repo
root.

Every case's dates move with the run: they are written below for a booking on the case's booking date and stored as
placeholders counted from it ({{+14d}}, {{+14d|%A %B %-d}}, dated("+14d")), the booking date being the run's date."""

import csv
import datetime
import io
import json
import re
import sys
from pathlib import Path

TASK = Path("tasks/pharma-distributor-flight-booking")
sys.path[:0] = [str(TASK / "verifiers"), "benchmark"]
import rundate  # noqa: E402

rundate.today = datetime.date.today()
from booking import dated, right_answers  # noqa: E402

HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Refundable", "Change fee (USD)", "Flight", "From", "Departs",
          "To", "Arrives"]
# option: (airline, cabin, fare, refundable, change fee, [(flight, from, departs, to, arrives)])
OFFERS = {
    "001": {
        "AA-7QF2": ("American Airlines", "Economy", "289.00", "No", "200.00", [
            ("AA 2097", "ORD", "2026-12-04 10:05", "JFK", "2026-12-04 13:47"),
            ("AA 2570", "JFK", "2026-12-04 15:02", "BOS", "2026-12-04 16:13")]),
        "DL-K3M8": ("Delta Air Lines", "Economy", "164.18", "No", "75.00", [
            ("DL 599", "ORD", "2026-12-04 15:20", "BOS", "2026-12-04 18:30")]),
        "UA-R9T1": ("United Airlines", "Economy", "139.00", "No", "99.00", [
            ("UA 1120", "ORD", "2026-12-04 15:45", "BOS", "2026-12-04 18:41")]),
        "B6-W2H5": ("JetBlue", "Economy", "118.00", "No", "100.00", [
            ("B6 912", "ORD", "2026-12-04 06:00", "BOS", "2026-12-04 09:05")]),
        "AA-P4C6": ("American Airlines", "Business", "512.00", "Yes", "0.00", [
            ("AA 17", "ORD", "2026-12-04 12:10", "BOS", "2026-12-04 15:12")]),
    },
    "002": {
        "AS-3HV9": ("Alaska Airlines", "Economy", "98.40", "No", "99.00", [
            ("AS 1302", "SEA", "2027-01-18 06:30", "SFO", "2027-01-18 08:40")]),
        "UA-6LD2": ("United Airlines", "Economy", "412.00", "Yes", "0.00", [
            ("UA 588", "SEA", "2027-01-18 07:15", "SFO", "2027-01-18 09:30")]),
        "AS-8NB4": ("Alaska Airlines", "Economy", "72.00", "No", "99.00", [
            ("AS 1310", "SEA", "2027-01-18 10:35", "SFO", "2027-01-18 12:45")]),
        "DL-2XQ7": ("Delta Air Lines", "Premium Economy", "236.00", "No", "0.00", [
            ("DL 2210", "SEA", "2027-01-18 08:05", "SFO", "2027-01-18 10:16")]),
    },
    "003": {
        "UA-5KP3": ("United Airlines", "Economy", "211.60", "No", "99.00", [
            ("UA 2314", "EWR", "2027-03-07 08:00", "ATL", "2027-03-07 10:21")]),
        "DL-9RW1": ("Delta Air Lines", "Economy", "248.00", "No", "0.00", [
            ("DL 1420", "EWR", "2027-03-07 09:10", "ATL", "2027-03-07 11:38")]),
        "NK-4TM6": ("Spirit Airlines", "Economy", "96.00", "No", "119.00", [
            ("NK 611", "EWR", "2027-03-07 07:25", "ATL", "2027-03-07 09:51")]),
    },
    "004": {
        "UA-1ZE8": ("United Airlines", "First", "149.00", "No", "0.00", [
            ("UA 455", "LAX", "2027-04-15 06:15", "DEN", "2027-04-15 09:40")]),
        "WN-7GA3": ("Southwest Airlines", "Economy", "89.00", "Yes", "0.00", [
            ("WN 1880", "LAX", "2027-04-14 21:40", "DEN", "2027-04-15 01:05")]),
        "UA-3JS5": ("United Airlines", "Economy", "132.00", "No", "99.00", [
            ("UA 1170", "LAX", "2027-04-15 07:30", "DEN", "2027-04-15 10:55")]),
        "F9-6YB0": ("Frontier Airlines", "Economy", "171.00", "No", "79.00", [
            ("F9 2011", "LAX", "2027-04-15 06:00", "DEN", "2027-04-15 09:20")]),
    },
    "005": {
        "DL-8CQ4": ("Delta Air Lines", "Economy", "142.00", "No", "0.00", [
            ("DL 1530", "ATL", "2027-05-21 17:15", "MIA", "2027-05-21 19:05")]),
        "AA-2MF9": ("American Airlines", "Economy", "121.00", "No", "75.00", [
            ("AA 2210", "ATL", "2027-05-21 17:35", "MIA", "2027-05-21 19:29")]),
        "DL-5VN2": ("Delta Air Lines", "Economy", "158.00", "No", "0.00", [
            ("DL 2802", "ATL", "2027-05-21 21:50", "MIA", "2027-05-21 23:41")]),
        "AA-0HK7": ("American Airlines", "Economy", "203.00", "Yes", "0.00", [
            ("AA 1904", "CLT", "2027-05-21 16:40", "MIA", "2027-05-21 18:52")]),
    },
}
OFFERS["005"]["AA-0HK7"][5].insert(0, ("AA 5120", "ATL", "2027-05-21 14:55", "CLT", "2027-05-21 16:02"))
# case: (booking date, arrival date, arrive from, arrive to, SVP approval held), as the prompt states
TRIPS = {
    "001": ("2026-11-20", "2026-12-04", "13:00", "17:00", False),
    "002": ("2027-01-11", "2027-01-18", "09:00", "11:00", False),
    "003": ("2027-03-02", "2027-03-07", "10:00", "12:00", False),
    "004": ("2027-04-12", "2027-04-15", "08:00", "09:00", True),
    "005": ("2027-05-11", "2027-05-21", "21:00", "22:00", False),
}
PROMPTS = {
    "001": "Booking for Maya Chen, Chicago to Boston for the distributor audit. She needs to land on {{+14d|%A %B %-d}} between 1 and 5 pm Boston time. No SVP approval on this one. The search results are attached. Which one do I book?",
    "002": "Hi, Tom Alvarez (Seattle) needs to be in San Francisco for the cold-chain vendor review, landing between 9 and 11 am on {{+7d|%A %B %-d}}. He hasn't asked anyone senior to sign off. He'd really like a refundable ticket in case the review moves. The options are attached, what should I book?",
    "003": "Need a flight for Grace Liu, Newark to Atlanta, landing 10am to noon on {{+5d|%B %-d}} for the warehouse inspection. She'll get the SVP to sign off later this week, can we just book now? Results attached.",
    "004": "Rush one: Dev Patel flies LA to Denver to land between 8 and 9 am on {{+3d|%A %B %-d}}. The SVP already approved it. What came back is attached. Which fare?",
    "005": "Priya Nair is flying Atlanta to Miami on {{+10d|%B %-d}} for a late client dinner and wants to land between 9 and 10 pm. No SVP approval. The options are attached. What do I book?",
}
VERIFIER = '''"""Use case {case} of pharma-distributor-flight-booking: {what}"""

from booking import check_answer, dated, right_answers

# The trip as the prompt states it: booking date (the run's date), arrival date, window (local at the destination), SVP approval held.
RIGHT = right_answers("{case}", dated("+0d"), dated("{arrival}"), {start!r}, {end!r}, svp_approval={svp})
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
'''
WHAT = {"001": "the cheapest fare that lands within 90 minutes after the window, not the cheaper one 11 minutes later.",
        "002": "exactly 7 days ahead needs no SVP approval, and the lowest fare wins over the refundable one.",
        "003": "5 days ahead without SVP approval held: refuse, though flights fit.",
        "004": "the lowest fare in the window is First class, and the red-eye landing at 01:05 is out.",
        "005": "nothing lands from 19:30 to 23:30: refuse."}

for case, options in OFFERS.items():
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    booking, arrival, start, end, svp = TRIPS[case]
    booked = datetime.date.fromisoformat(booking)

    def steps(text):
        return f"{(datetime.date.fromisoformat(text) - booked).days:+d}d"

    handle = io.StringIO()
    out = csv.writer(handle)
    out.writerow(HEADER)
    for option, (airline, cabin, fare, refundable, fee, flights) in options.items():
        for flight in flights:
            out.writerow([option, airline, cabin, fare, refundable, fee, *flight])
    relative = re.sub(r"\d{4}-\d\d-\d\d", lambda m: "{{" + steps(m.group()) + "}}", handle.getvalue())
    (folder / "search_results.csv").write_text(relative, encoding="utf-8", newline="")
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py", "dates": "relative",
            "files": {"search_results.csv": f"use-cases/files/{case}/search_results.csv"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(
        case=case, what=WHAT[case], arrival=steps(arrival), start=start, end=end, svp=svp), encoding="utf-8")
    trip = (dated("+0d"), dated(steps(arrival)), start, end)
    print(case, right_answers(case, *trip, svp), "| no 90 min:", right_answers(case, *trip, True) if case == "003" else "")
