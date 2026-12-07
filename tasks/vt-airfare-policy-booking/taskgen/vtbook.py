"""What every vt-airfare-policy-booking verifier shares (copied into tasks/vt-airfare-policy-booking/verifiers/vtbook.py):
the booking tool's export (search_results.csv, one row per flight of each option, an option being one itinerary in one
cabin) read back into the student's segments and itineraries, the travel desk's message (the verifier's facts), both
decided by the student's rules.oracle, unchanged, and the check of the final reply's answer.

Times: the export gives local times and the meeting is given in the destination's local time, so the verifier passes
local times where the student's rules read UTC stamps. The rules only subtract a landing from the meeting (both at the
destination) and compare landings at the same destination, so the differences are the same.

Every case's dates move with the run: the booking day is the run's date (rundate.today) and the others are counted
from it; the export is read as the run gives it."""

import csv
import json
import re
from pathlib import Path

from rules import oracle
from rundate import day, render, today

HERE = Path(__file__).resolve().parent
FILES = HERE.parent / "use-cases" / "files"
CABINS = {"Economy": "economy", "Premium Economy": "premium_economy", "Business": "business", "First": "first"}
DOCUMENTS = {"fly_america_exception_form": "Fly America exception form", "cost_comparison": "cost comparison",
             "bag_justification": "bag justification"}
ITEMS = {"travel_insurance": "travel insurance", "paid_seat_selection": "paid seat selection",
         "first_class": "first class"}


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def stamp(local):
    return local.replace(" ", "T") + "Z"


def minutes(text):
    hours, rest = text.split("h ")
    return int(hours) * 60 + int(rest.rstrip("m"))


def world_of(case):
    """The student's world tables, with the segments and itineraries rebuilt from the case's export."""
    world = {table: {r[key]: r for r in json.loads((HERE / f"{table}.json").read_text(encoding="utf-8"))}
             for table, key in (("airports", "code"), ("carriers", "code"))}
    world["segments"], world["itineraries"] = {}, {}
    options = {}
    for row in csv.DictReader(render((FILES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        options.setdefault(row["Option"], []).append(row)
    for option, rows in options.items():
        segment_ids = []
        for row in rows:
            segment_id = f"{row['Flight']}@{row['Departs']}"
            segment_ids.append(segment_id)
            world["segments"][segment_id] = {
                "segment_id": segment_id, "flight": row["Flight"], "marketing_carrier": row["Flight"].split()[0],
                "origin": row["From"], "destination": row["To"], "depart_local": row["Departs"].replace(" ", "T"),
                "arrive_local": row["Arrives"].replace(" ", "T"), "depart_utc": stamp(row["Departs"]),
                "arrive_utc": stamp(row["Arrives"]), "in_air_minutes": minutes(row["Duration"])}
        itinerary_id = option.rsplit("-", 1)[0]
        itinerary = world["itineraries"].setdefault(itinerary_id, {
            "itinerary_id": itinerary_id, "segment_ids": segment_ids,
            "fares_cents": dict.fromkeys(("economy", "premium_economy", "business", "first"))})
        itinerary["fares_cents"][CABINS[rows[0]["Cabin"]]] = round(float(rows[0]["Fare (USD)"]) * 100)
    return world


def option_of(itinerary_id, cabin):
    return f"{itinerary_id}-{dict(economy='Y', premium_economy='W', business='J', first='F')[cabin]}"


def decide(case, facts):
    """EXPECTED: the answer's lines for the booking the student's rules give."""
    key = oracle(world_of(case), facts)
    if key["decision"] == "needs_exception":
        return ["Decision: needs exception"]
    return ["Decision: book", f"Option: {option_of(key['itinerary_id'], key['cabin'])}",
            f"Reimbursable: ${key['reimbursable_amount_cents'] // 100}.{key['reimbursable_amount_cents'] % 100:02d}",
            "Documents: " + (", ".join(DOCUMENTS[d] for d in key["required_documents"]) or "none"),
            "Not reimbursable: " + (", ".join(ITEMS[i] for i in key["disallowed_items"]) or "none")]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def fields(lines):
    """Each line's label and value, the lists as sets and the amount without thousands separators, case ignored."""
    out = {}
    for line in lines:
        label, _, value = line.partition(":")
        label, value = label.strip().casefold(), value.strip().casefold()
        if label in ("documents", "not reimbursable"):
            out[label] = frozenset(item.strip() for item in value.split(",") if item.strip()) - {"none"}
        else:
            out[label] = value.replace(",", "")
    return out, len(lines)


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if fields(lines) != fields(expected):
        return {"correct": False, "reason": f"the booking is {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "the decision, option, amount, documents and disallowed items are right"}
