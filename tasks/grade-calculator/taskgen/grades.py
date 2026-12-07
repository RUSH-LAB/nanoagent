"""The five cases' shared solver (copied into tasks/grade-calculator/verifiers/grades.py): reads a course's grading
policy (syllabus.txt) and its gradebook export (gradebook.csv), grades every student with the student's rules, and
checks the grades.csv the run leaves."""

import csv
import io
import re
from pathlib import Path

from rules import expected, parse_gradebook, parse_syllabus

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CATEGORY = re.compile(r"^(\w[\w ]*): (\d+)%(?: \(your lowest (?:(\d+) )?scores? (?:is|are) dropped\))?$", re.M)
LATE = re.compile(r"loses (\d+) percentage points for each day it is late, up to a maximum of (\d+) points")
CUTOFF = re.compile(r"\b([ABCD]) for (\d+) and above")


def syllabus(case):
    text = (FILES / case / "syllabus.txt").read_text(encoding="utf-8")
    late = LATE.search(text)
    data = {
        "course": text.splitlines()[0],
        "categories": [{"name": name, "weight": weight, "drop_lowest": int(drop or (1 if "lowest score" in line else 0))}
                       for line, name, weight, drop in ((m[0], m[1], m[2], m[3]) for m in CATEGORY.finditer(text))],
        "late_points_per_day": late[1],
        "late_points_max": late[2],
        "cutoffs": dict(CUTOFF.findall(text)),
    }
    parsed, problem = parse_syllabus(data)
    assert problem is None, problem
    return parsed


def gradebook(case, policy):
    students = {}
    with open(FILES / case / "gradebook.csv", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            students.setdefault(row["Student"], []).append({
                "category": row["Category"], "name": row["Assignment"], "earned": row["Score"].strip() or None,
                "possible": row["Out of"], "days_late": int(row["Days late"].strip() or 0)})
    parsed, problem = parse_gradebook({"students": [{"student": s, "items": i} for s, i in students.items()]}, policy)
    assert problem is None, problem
    return parsed


def rows(case):
    """The rows of grades.csv after its header, in the gradebook's order of students."""
    policy = syllabus(case)
    students = gradebook(case, policy)
    answers = expected(policy, students)
    return [[s["student"], "", "INC"] if answers[s["student"]]["incomplete"]
            else [s["student"], answers[s["student"]]["percent"], answers[s["student"]]["letter"]] for s in students]


def solve(case):
    """The files the run must leave: grades.csv's text."""
    return {"grades.csv": "".join(",".join(row) + "\n" for row in [["student", "percent", "letter"], *rows(case)])}


def check(run, expected):
    """Whether the workspace's grades.csv holds the header student,percent,letter and exactly the expected rows in order,
    whitespace around cells, a BOM and blank lines ignored."""
    expected_rows = list(csv.reader(io.StringIO(expected["grades.csv"])))[1:]
    path = Path(run) / "workspace" / "grades.csv"
    if not path.is_file():
        return {"correct": False, "reason": "there is no grades.csv"}
    try:
        rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig")))
                if any(cell.strip() for cell in row)]
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"grades.csv is not a readable CSV: {error}"}
    if not rows or rows[0] != ["student", "percent", "letter"]:
        return {"correct": False, "reason": f"grades.csv's header is {rows[0] if rows else None}, not ['student', 'percent', 'letter']"}
    for got, want in zip(rows[1:], expected_rows):
        if got != want:
            return {"correct": False, "reason": f"grades.csv has the row {','.join(got)} where {','.join(want)} belongs"}
    if len(rows) - 1 != len(expected_rows):
        return {"correct": False, "reason": f"grades.csv has {len(rows) - 1} rows, not {len(expected_rows)}"}
    return {"correct": True, "reason": "grades.csv holds every student's right percentage and letter"}
