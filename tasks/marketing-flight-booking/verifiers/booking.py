"""The case input as the solver (rules.solve) takes it: the fare search read into Offers and the
request's facts into a Trip, and the answer compared in the skill's form. Every case's dates move with the run: the
request is written on the run's date (rundate.today) and its other dates are counted from it."""

import csv
import json
import re
from datetime import date
from pathlib import Path

from rules import Offer, Trip, solve
from rundate import day, render, today

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
EPOCH = date(1970, 1, 1)


def minute(on, clock):
    """Minutes since 1970-01-01 of a date and an HH:MM time."""
    hours, minutes = clock.split(":")
    return (on - EPOCH).days * 1440 + int(hours) * 60 + int(minutes)


def minutes(text):
    hours, rest = text.split("h ")
    return int(hours) * 60 + int(rest.rstrip("m"))


def read_offers(case):
    """Every option of the case's fare_search.csv as the run gives it (its dates rendered for the run's date)."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "fare_search.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [Offer(option, rows[0]["Service"], rows[0]["Cabin"], int(rows[0]["Aircraft cabins"]), rows[0]["Fare type"],
                  round(float(rows[0]["Fare (USD)"]) * 100),
                  [(r["From"], r["To"], r["Departs"][:10], minutes(r["Air time"])) for r in rows],
                  minute(date.fromisoformat(rows[0]["Departs"][:10]), rows[0]["Departs"][11:]))
            for option, rows in groups.items()]


def trip(origin, destination, steps, departure, *, long_haul_region=False, wants_business=False, class_exception=False,
         travellers=1, division=(0, 0), reports=(0, 0), destination_rating=1, destination_approved=False):
    """A Trip from what the request says: the day as placeholder steps, the requested departure as HH:MM that day; a
    division or a manager's reports as (travelling, in all), (0, 0) when the request names none."""
    on = day(steps, today)
    return Trip(origin, destination, minute(on, departure), on.isoformat(), long_haul_region, wants_business,
                class_exception, travellers, division, reports, destination_rating, destination_approved)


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
