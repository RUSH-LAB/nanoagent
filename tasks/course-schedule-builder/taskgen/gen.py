"""Writes course-schedule-builder's term listing (the student's catalog.json, grown to a fuller term, as a registrar's
CSV export), five students' cases and verifiers, and checks that every plausible mistake changes some case:
python3 gen.py <repo>"""

import csv
import itertools
import json
import random
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/course-schedule-builder"
sys.path.insert(0, str(TASK / "verifiers"))

# The student's eleven courses (src/plugin/data/catalog.json), then more of the same term.
COURSES = [
    ("COMP", "140", "Computational Thinking", 4, "", [("001", "MWF", "09:00", "09:50"), ("002", "TR", "10:50", "12:05")]),
    ("COMP", "182", "Algorithmic Thinking", 4, "COMP 140", [("001", "MWF", "10:00", "10:50"), ("002", "MWF", "13:00", "13:50")]),
    ("COMP", "215", "Introduction to Program Design", 4, "COMP 182", [("001", "TR", "09:25", "10:40"), ("002", "MWF", "11:00", "11:50")]),
    ("COMP", "301", "Functional Programming", 3, "COMP 215", [("001", "TR", "13:00", "14:15")]),
    ("COMP", "321", "Introduction to Computer Systems", 4, "COMP 215 and ELEC 220", [("001", "TR", "14:30", "15:45")]),
    ("ELEC", "220", "Fundamentals of Computer Engineering", 4, "COMP 140", [("001", "TR", "09:25", "10:40")]),
    ("MATH", "212", "Multivariable Calculus", 3, "", [("001", "MWF", "09:00", "09:50"), ("002", "TR", "13:00", "14:15")]),
    ("MATH", "355", "Linear Algebra", 3, "MATH 212", [("001", "TR", "10:50", "12:05")]),
    ("STAT", "310", "Probability and Statistics", 3, "MATH 212", [("001", "TR", "10:00", "11:15")]),
    ("PHYS", "101", "Mechanics", 3, "", [("001", "MWF", "11:00", "11:50"), ("002", "TR", "13:00", "14:15")]),
    ("DSCI", "101", "Tools and Models for Data Science", 3, "", [("001", "MWF", "10:50", "11:40")]),
    ("COMP", "310", "Advanced Object-Oriented Programming", 4, "COMP 215", [("001", "MWF", "10:00", "10:50"), ("002", "TR", "14:30", "15:45")]),
    ("COMP", "382", "Reasoning about Algorithms", 4, "COMP 182 and MATH 212", [("001", "TR", "10:50", "12:05")]),
    ("MATH", "211", "Ordinary Differential Equations", 3, "MATH 212", [("001", "MWF", "13:00", "13:50"), ("002", "TR", "09:25", "10:40")]),
    ("ECON", "100", "Principles of Economics", 3, "", [("001", "TR", "09:25", "10:40"), ("002", "MWF", "12:00", "12:50")]),
    ("HIST", "117", "American History since 1877", 3, "", [("001", "TR", "16:00", "17:15")]),
    ("CHEM", "121", "General Chemistry I", 3, "", [("001", "MWF", "08:00", "08:50"), ("002", "TR", "08:00", "09:15")]),
    ("PSYC", "101", "Introduction to Psychology", 3, "", [("001", "MWF", "14:00", "14:50")]),
    ("ELEC", "305", "Introduction to Physical Electronics", 4, "ELEC 220 and PHYS 101", [("001", "MWF", "11:00", "11:50")]),
    ("MUSI", "100", "Music Theory Fundamentals", 3, "", [("001", "MWF", "13:00", "13:50")]),
    ("BIOS", "201", "Introductory Biology I", 4, "", [("001", "MWF", "15:00", "15:50")]),
]
LISTING = "spring_2027_schedule.csv"
INSTRUCTORS = ["Rixner", "Nakhleh", "Wong", "Joyner", "Warren", "Hewlett", "Cox", "Sarkar", "Burns", "Mayer", "Ensor",
               "Chaudhuri", "Riedi", "Kalai", "Durand", "Boles", "Ayala", "Tsai", "Moreno", "Okafor"]
BUILDINGS = ["DCH 1055", "HRZ 212", "KCK 100", "SEW 301", "BRK 101", "HBH 227", "DCH 1070", "MCH 102"]


def ampm(clock):
    h, m = map(int, clock.split(":"))
    return f"{(h - 1) % 12 + 1:02d}:{m:02d}{'AM' if h < 12 else 'PM'}"


rng = random.Random(2027)
rows = []
for subject, number, title, credits, prereqs, sections in COURSES:
    for section, days, start, end in sections:
        rows.append({"CRN": str(rng.randint(20000, 29999)), "Subject": subject, "Course": number, "Section": section,
                     "Title": title, "Credits": str(credits), "Days": days, "Time": f"{ampm(start)}-{ampm(end)}",
                     "Instructor": rng.choice(INSTRUCTORS), "Room": rng.choice(BUILDINGS), "Prerequisites": prereqs})
rows.sort(key=lambda r: (r["Subject"], r["Course"], r["Section"]))

# Each case: (wanted courses, completed courses, the cap the person states or None for the skill's 18, prompt).
CASES = {
    "001": (["COMP 215", "MATH 355", "PHYS 101", "DSCI 101"], ["COMP 140", "COMP 182", "MATH 212"], None,
            "Registration opens tomorrow and I want to take COMP 215, MATH 355, PHYS 101 and DSCI 101 next spring. "
            "So far I've done COMP 140, COMP 182 and MATH 212. The spring schedule is attached, which sections should "
            "I sign up for?"),
    "002": (["COMP 321", "COMP 301", "MATH 355"], ["COMP 140", "COMP 182", "COMP 215", "MATH 212"], None,
            "hey, can you figure out my spring schedule? I want COMP 321, COMP 301 and Linear Algebra. I've finished "
            "COMP 140, 182, 215 and MATH 212. the course list is attached"),
    "003": (["COMP 182", "DSCI 101", "MUSI 100", "ECON 100"], ["COMP 140"], None,
            "I'm trying to fit COMP 182, DSCI 101, MUSI 100 and ECON 100 into next semester. I've already passed "
            "COMP 140. Here's the schedule export from the registrar. What sections work?"),
    "004": (["COMP 310", "COMP 382", "ELEC 220", "BIOS 201", "HIST 117"],
            ["COMP 140", "COMP 182", "COMP 215", "MATH 212"], None,
            "Ambitious plan for spring: COMP 310, COMP 382, ELEC 220, BIOS 201 and HIST 117. Courses I've completed "
            "are COMP 140, COMP 182, COMP 215 and MATH 212. Schedule attached. Can you pick my sections?"),
    "005": (["COMP 215", "ELEC 220", "MATH 211", "BIOS 201", "CHEM 121", "PSYC 101"],
            ["COMP 140", "COMP 182", "MATH 212"], 21,
            "My advisor signed off on an overload, so I can take up to 21 credits this spring. I'd like COMP 215, "
            "ELEC 220, MATH 211, BIOS 201, CHEM 121 and PSYC 101. I've done COMP 140, COMP 182 and MATH 212. The "
            "spring listing is attached, which sections should I register for?"),
}

VERIFIER = '''"""Use case {n} of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "{n}/{listing}"
# What the student says: the courses they want, the courses they have completed{cap_note}.
COURSES = {courses!r}
COMPLETED = {completed!r}{cap_line}
EXPECTED = plan(LISTING, COURSES, COMPLETED{cap_arg})


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED{cap_arg})
'''

import plan  # noqa: E402

for n, (courses, completed, cap, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / LISTING, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, listing=LISTING, courses=courses, completed=completed,
        cap_note=" and the credit cap they state" if cap else "", cap_line=f"\nMAX_CREDITS = {cap}" if cap else "",
        cap_arg=", MAX_CREDITS" if cap else ""), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {LISTING: f"use-cases/files/{n}/{LISTING}"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")

# Plausible mistakes, each a different rule set: does it change some case's answer (feasible or not)?
import schedule  # noqa: E402


def feasible(courses, completed, cap, *, touching_clash=False, ignore_prereqs=False, ignore_cap=False, cap_default=18,
             stated_ignored=False):
    plan.use_listing(f"001/{LISTING}")
    cap = cap if cap is not None and not stated_ignored else cap_default
    options = [[s["section_id"] for s in schedule.CATALOG[c]["sections"]] for c in courses]
    for choice in itertools.product(*options):
        secs = [schedule.SECTIONS[s] for s in choice]
        if not ignore_prereqs and any(p not in completed for s in secs for p in schedule.CATALOG[s["course"]]["prereqs"]):
            continue
        if not ignore_cap and sum(s["credits"] for s in secs) > cap:
            continue
        clash = any(set(a["days"]) & set(b["days"]) and (a["start"] <= b["end"] and b["start"] <= a["end"] if touching_clash
                    else a["start"] < b["end"] and b["start"] < a["end"]) for a, b in itertools.combinations(secs, 2))
        if not clash:
            return True
    return False


MISTAKES = {"back-to-back counted as a clash": {"touching_clash": True}, "prerequisites ignored": {"ignore_prereqs": True},
            "credit cap ignored": {"ignore_cap": True}, "a 20-credit cap": {"cap_default": 20},
            "the stated cap ignored for 18": {"stated_ignored": True}}
bad = False
for n, (courses, completed, cap, _) in CASES.items():
    right = feasible(courses, completed, cap)
    assert (plan.plan(f"{n}/{LISTING}", courses, completed, cap or 18) != [plan.NONE]) == right, n
    print(n, plan.plan(f"{n}/{LISTING}", courses, completed, cap or 18))
for mistake, kw in MISTAKES.items():
    changed = [n for n, (c, d, cap, _) in CASES.items() if feasible(c, d, cap, **kw) != feasible(c, d, cap)]
    print(f"{mistake:36} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
