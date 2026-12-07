"""The shared solver and check of prereq-semester-planner: the degree planner's export read into the submission's
Courses; its check_catalog for a blocker, else the plan its instructions give (each term, the ready_courses in the
audit's order, skipping any that would pass the cap), confirmed by its check_plan."""

import csv
import json
import re
from pathlib import Path

from check_catalog import check_catalog
from check_plan import check_plan
from contract import Blocker, CatalogInput, Course, PlanInput, ReadyInput, Semester
from ready import ready_courses

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
WORDS = {Blocker.UNKNOWN_PREREQUISITE: "unknown prerequisite", Blocker.COURSE_OVER_CAP: "over the cap",
         Blocker.CYCLE: "prerequisite loop"}


def courses(case: str) -> list[Course]:
    with (FILES / case / "remaining_courses.csv").open(encoding="utf-8", newline="") as handle:
        return [Course(row["Course"], int(row["Credits"]), [p.strip() for p in row["Prerequisites"].split(";") if p.strip()])
                for row in csv.DictReader(handle)]


def expected(case: str, cap: int) -> list[str]:
    catalog = courses(case)
    found = check_catalog(CatalogInput(catalog, cap), None)
    if found.blocker:
        return [f"Blocked: {WORDS[found.blocker]}: {', '.join(found.courses)}"]
    credits = {course.code: course.credits for course in catalog}
    semesters, done = [], []
    while len(done) < len(catalog):
        term, total = [], 0
        for code in ready_courses(ReadyInput(catalog, done), None).ready:
            if total + credits[code] <= cap:
                term.append(code)
                total += credits[code]
        semesters.append(term)
        done += term
    if not check_plan(PlanInput(catalog, cap, [Semester(term) for term in semesters]), None).valid:
        raise ValueError("the plan fails check_plan")
    return [f"Semester {n}: {', '.join(term)}" for n, term in enumerate(semesters, 1)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_semesters(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every term's courses, in order" if len(expected) > 1 else "the blocker"}
