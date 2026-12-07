"""Writes each meeting-scheduler case's files from the student's seeded week (src/plugin/week.py generate):
meetings.csv (titled meetings in the week's order), rooms.csv, and busy.csv (each busy block of each person's
calendar). Run from the repo root: python3 tasks/meeting-scheduler/taskgen/gen.py"""

import csv
import sys
from pathlib import Path

REPO = Path.cwd()
sys.path[:0] = [str(REPO / "submissions/meeting-scheduler"), str(REPO / "submissions/meeting-scheduler/src")]
from plugin.week import DAYS, generate  # noqa: E402

TASK = REPO / "tasks/meeting-scheduler/use-cases/files"
DAY = dict(zip(DAYS, ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")))
SEEDS = {"001": 3, "002": 17, "003": 42, "004": 256, "005": 777}
TITLES = {
    "001": ["sprint planning", "Design review", "Budget check-in", "Hiring sync", "Vendor call", "Roadmap",
            "Retro", "Onboarding", "Security review"],
    "002": ["Board prep", "Grant report", "Volunteer training", "Donor call", "Newsletter", "Events sync",
            "Finance review", "Partner meeting", "Staff 1:1s"],
    "003": ["lab meeting", "journal club", "thesis committee", "safety briefing", "data review", "grant writing",
            "seminar prep", "equipment demo", "paper planning"],
    "004": ["menu tasting", "Supplier call", "Shift planning", "Health inspection prep", "Marketing sync",
            "Catering review", "Inventory", "Training", "Owners meeting"],
    "005": ["Client kickoff", "Code review", "Architecture", "Standup deep dive", "QA triage", "Release planning",
            "Customer demo", "Ops review", "Pairing session"],
}


def blocks(hours):
    """Contiguous runs of busy hours as (from, to)."""
    runs = []
    for hour in sorted(hours):
        if runs and runs[-1][1] == hour:
            runs[-1][1] = hour + 1
        else:
            runs.append([hour, hour + 1])
    return runs


for case, seed in SEEDS.items():
    week = generate(seed)
    folder = TASK / case
    folder.mkdir(parents=True, exist_ok=True)
    titles = TITLES[case]
    with open(folder / "meetings.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["meeting", "attendees", "hours", "min_seats", "day"])
        for index, meeting in enumerate(week["meetings"]):
            writer.writerow([titles[index], "; ".join(meeting["attendees"]), meeting["hours"], meeting["min_capacity"],
                             DAY[meeting["day"]] if meeting["day"] else ""])
    with open(folder / "rooms.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["room", "seats"])
        writer.writerows([room["room"].capitalize(), room["capacity"]] for room in week["rooms"])
    with open(folder / "busy.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["person", "day", "from", "to"])
        for person, days in week["busy"].items():
            for day in DAYS:
                for start, end in blocks(days.get(day, [])):
                    writer.writerow([person, DAY[day], f"{start}:00", f"{end}:00"])
    print(case, seed, len(week["meetings"]), "meetings")
