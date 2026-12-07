"""What every pharma-distributor-flight-booking verifier shares: the offers of the case's search_results.csv (the
booking tool's export, local times at each airport), the student's rules (verifier/rules.py: approval_required,
window, solve, copied below with times read as local at the destination), and the reply checked against every
answer the rules accept. Every case's dates move with the run: the booking date is the run's date (rundate.today) and
the others are counted from it."""

import csv
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from rundate import day, render, today

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
APPROVAL_DAYS = 7  # a ticket for travel within 7 days needs Senior VP approval (exactly 7 days ahead does not)
WINDOW_MINUTES = 90  # the agency checks flights 1.5 hours before and after the requested arrival


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking date, today)."""
    return day(steps, today).isoformat()


def offers(case):
    """{option: (fare in cents, final local arrival)} from the case's search_results.csv as the run gives it (its dates
    rendered), one row per flight."""
    rows = list(csv.DictReader(render((FILES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()))
    found = {}
    for row in rows:
        cents = round(float(row["Fare (USD)"]) * 100)
        found[row["Option"]] = (cents, datetime.fromisoformat(row["Arrives"]))  # the option's last flight wins
    return found


def right_answers(case, booking_date, arrival_date, arrive_from, arrive_to, svp_approval):
    """Every right answer block: one per lowest-fare option in the window, or the refusal."""
    if (date.fromisoformat(arrival_date) - date.fromisoformat(booking_date)).days < APPROVAL_DAYS and not svp_approval:
        return [["Decision: refuse", "Reason: no SVP approval"]]
    earliest = datetime.fromisoformat(f"{arrival_date} {arrive_from}") - timedelta(minutes=WINDOW_MINUTES)
    latest = datetime.fromisoformat(f"{arrival_date} {arrive_to}") + timedelta(minutes=WINDOW_MINUTES)
    inside = {option: cents for option, (cents, lands) in offers(case).items() if earliest <= lands <= latest}
    if not inside:
        return [["Decision: refuse", "Reason: no flight in window"]]
    lowest = min(inside.values())
    return [["Decision: book", f"Option: {option}"] for option, cents in inside.items() if cents == lowest]


def check_answer(run, right):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got in right:
        return {"correct": True, "reason": "the answer is " + "; ".join(got)}
    return {"correct": False, "reason": f"the answer is {got}, not {' or '.join(map(str, right))}"}
