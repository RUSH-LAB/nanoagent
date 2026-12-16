"""What every course-schedule-builder verifier shares: a case's term listing (the registrar's CSV export) made into
the student's catalog, the student's schedule.schedule_facts deciding whether a schedule exists (and giving one),
schedule.problems judging the answer, and the check of the final reply's last <answer> block."""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

import schedule
from contract import ScheduleInput

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
NONE = "No schedule"


def clock(text):
    """'09:25AM' as the student's 24-hour 'HH:MM'."""
    return datetime.strptime(text, "%I:%M%p").strftime("%H:%M")


def use_listing(listing):
    """Fill the student's CATALOG and SECTIONS from the listing at use-cases/files/<listing>."""
    catalog = {}
    with open(FILES / listing, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            course = f"{row['Subject']} {row['Course']}"
            start, end = row["Time"].split("-")
            entry = catalog.setdefault(course, {"title": row["Title"], "credits": int(row["Credits"]), "sections": [],
                                                "prereqs": [p.strip() for p in row["Prerequisites"].split(" and ") if p.strip()]})
            entry["sections"].append({"section_id": f"{course}-{row['Section']}", "days": row["Days"],
                                      "start": clock(start), "end": clock(end)})
    schedule.CATALOG.clear()
    schedule.CATALOG.update(catalog)
    schedule.SECTIONS.clear()
    schedule.SECTIONS.update({s["section_id"]: {**s, "course": c, "credits": e["credits"]}
                              for c, e in catalog.items() for s in e["sections"]})


def plan(listing, courses, completed, max_credits=18):
    """EXPECTED: one valid schedule's section ids in course order, or "No schedule"."""
    use_listing(listing)
    facts = schedule.schedule_facts(ScheduleInput(courses=courses, completed=completed, max_credits=max_credits), None)
    return sorted(facts.example) if facts.feasible else [NONE]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_plan(run, expected, listing, courses, completed, max_credits=18):
    """Any schedule the rules allow is right: one section of each wanted course, in course order, with no problem."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if expected == [NONE] or lines == [NONE]:
        right = lines == expected
        return {"correct": right, "reason": "right" if right else f"the answer is {lines}, not {expected}"}
    use_listing(listing)
    picked = [line.rsplit("-", 1)[0] for line in lines]
    if picked != sorted(courses):
        return {"correct": False, "reason": f"the answer's courses are {picked}, not one section each of {sorted(courses)} in order"}
    found = schedule.problems(lines, completed, max_credits)
    if found:
        return {"correct": False, "reason": f"the schedule {lines} breaks a rule: {found[0]}"}
    return {"correct": True, "reason": f"{lines} is a valid schedule"}
