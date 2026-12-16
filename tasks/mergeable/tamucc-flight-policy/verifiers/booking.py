"""The case input as the solver (rules.solve) takes it: the Concur search export read into Offers and the request's
facts into a Trip, and the answer compared in the skill's form. Every case's dates move with the run: the request is
written on the run's date (rundate.today) and its other dates are counted from it."""

import csv
import json
import re
from datetime import date
from pathlib import Path

from rules import Flight, Offer, Trip, solve
from rundate import day, render, today

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
AIRPORTS = {"Houston": ("IAH", "HOU"), "Dallas": ("DFW", "DAL"), "Austin": ("AUS",), "Denver": ("DEN",),
            "Mexico City": ("MEX",), "London": ("LHR", "LGW", "LCY", "STN"), "Chicago": ("ORD", "MDW"),
            "Corpus Christi": ("CRP",), "El Paso": ("ELP",), "Washington": ("DCA", "IAD"), "Panama City": ("PTY",),
            "Nashville": ("BNA",)}


def clock(text):
    """(date, minute of the day) of a 'YYYY-MM-DD HH:MM' time."""
    hours, minutes = text[11:].split(":")
    return date.fromisoformat(text[:10]), int(hours) * 60 + int(minutes)


def read_offers(case):
    """Every option of the case's search_results.csv as the run gives it (its dates rendered for the run's date)."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [Offer(option, rows[0]["Airline"], rows[0]["Cabin"], round(float(rows[0]["Fare (USD)"]) * 100),
                  rows[0]["Fare type"] == "Refundable", rows[0]["Availability"] == "Available",
                  rows[0]["Contract"] == "STMP contract",
                  [Flight(r["Flight"].split()[0], r["From"], r["To"], clock(r["Departs"]), clock(r["Arrives"]))
                   for r in rows])
            for option, rows in groups.items()]


def trip(origin, destination, steps, *, arrive_by=None, **facts):
    """A Trip from what the request says: cities by name, the day to fly as placeholder steps, and the time to land
    by as (placeholder steps, HH:MM)."""
    if arrive_by:
        hours, minutes = arrive_by[1].split(":")
        arrive_by = (day(arrive_by[0], today), int(hours) * 60 + int(minutes))
    return Trip(AIRPORTS[origin], AIRPORTS[destination], day(steps, today), arrive_by=arrive_by, **facts)


def key(case, request):
    """(reasons, every right booking) for the case."""
    return solve(request, read_offers(case))


def expected(case, request):
    found, right = key(case, request)
    return [f"Refused: {', '.join(found)}"] if found else [f"Booked: {right[0]}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, case, request):
    """One line: a right booking, or the refusal's reasons as a set, in any order."""
    found, right = key(case, request)
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if len(lines) != 1:
        return {"correct": False, "reason": f"the answer is {lines}, not one line"}
    kind, _, rest = lines[0].partition(":")
    if found:
        given = [part.strip() for part in rest.split(",")] if kind.strip() == "Refused" else None
        if given is None or len(given) != len(set(given)) or set(given) != set(found):
            return {"correct": False, "reason": f"the answer is {lines[0]!r}, expected a refusal for exactly {sorted(found)}"}
        return {"correct": True, "reason": f"refused for {sorted(found)}"}
    if kind.strip() != "Booked" or rest.strip() not in right:
        return {"correct": False, "reason": f"the answer is {lines[0]!r}, expected Booked: one of {right}"}
    return {"correct": True, "reason": f"booked {rest.strip()}"}
