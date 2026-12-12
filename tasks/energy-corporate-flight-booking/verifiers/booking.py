"""The case input as the solver (rules.solve) takes it: the fare search export read into Offers and the request's
facts into a Trip, and the answer compared in the skill's form. Every case's dates move with the run: the request is
written on the run's date (rundate.today) and its other dates are counted from it."""

import csv
import json
import re
from pathlib import Path

from rules import Offer, Trip, solve
from rundate import day, render, today

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def dated(steps):
    """The date a placeholder's ``steps`` name on this run (``+0d``: the day the request is written)."""
    return day(steps, today)


def read_offers(case):
    """Every option of the case's fare_search.csv as the run gives it (its dates rendered for the run's date)."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "fare_search.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [Offer(option, rows[0]["Ticket"] == "Round trip", rows[0]["Cabin"], rows[0]["Refundable"] == "Yes",
                  round(float(rows[0]["Total fare (USD)"]) * 100),
                  [(r["From"], r["To"], r["Departs"][:10]) for r in rows if r["Direction"] == "Outbound"],
                  [(r["From"], r["To"], r["Departs"][:10]) for r in rows if r["Direction"] == "Return"])
            for option, rows in groups.items()]


def visit(tda, home, start, end, family, keeps_home, last_visit, approved, miles, outbound, back):
    """A Trip from what the request says, its dates as placeholder steps; ``last_visit`` None for a first visit."""
    out = dated(outbound)
    return Trip(tda, home, (dated(end) - dated(start)).days + 1, family, keeps_home, approved,
                None if last_visit is None else (out - dated(last_visit)).days, miles, out.isoformat(),
                dated(back).isoformat(), (out - today).days)


def key(case, trip):
    """(reasons, every right booking) for the case."""
    return solve(trip, read_offers(case))


def expected(case, trip):
    found, right = key(case, trip)
    return [f"Refused: {', '.join(found)}"] if found else [f"Booked: {right[0]}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, case, trip):
    """One line: a right booking, or the refusal's reasons as a set, in any order."""
    found, right = key(case, trip)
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
