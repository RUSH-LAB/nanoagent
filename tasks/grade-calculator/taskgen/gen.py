"""Builds tasks/grade-calculator from the old task's five courses (old-versions/grade-calculator, read before it is
removed, or from the copy beside this script). Run from the worktree: python3 gen.py

Copies the student's verifier/rules.py unchanged and grades.py beside it, writes each course's grading policy as a
syllabus section (syllabus.txt) and its gradebook as the LMS exports it (gradebook.csv, one row per assignment), the use
cases and verifiers, and checks that every plausible mistake changes some case's answer. BIO 101 gains one student,
Noah, whose exact total is 85.875 but whose 6-decimal category values give 85.87."""

import csv
import json
import shutil
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/grade-calculator"
OUT = Path.cwd() / "tasks/grade-calculator"
OLD = HERE / "old"
if not OLD.is_dir():
    shutil.copytree(Path.cwd() / "old-versions/grade-calculator/use-cases", OLD)
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
shutil.copy(HERE / "grades.py", OUT / "verifiers/grades.py")
sys.path.insert(0, str(OUT / "verifiers"))
import grades  # noqa: E402
import rules  # noqa: E402

LABEL = {"quiz": "Quizzes", "lab": "Labs", "exam": "Exams", "homework": "Homework", "essay": "Essays",
         "participation": "Participation"}
TITLE = {"BIO 101": "BIO 101: Introduction to Biology", "COMP 480": "COMP 480: Machine Learning",
         "HIST 210": "HIST 210: The Early Modern World", "MATH 150": "MATH 150: Calculus I",
         "CHEM 330": "CHEM 330: Physical Chemistry"}
NOAH = {"student": "Noah", "items": [
    {"category": "quiz", "name": "q1", "earned": "8", "possible": "10", "days_late": 0},
    {"category": "quiz", "name": "q2", "earned": "7", "possible": "10", "days_late": 0},
    {"category": "quiz", "name": "q3", "earned": "9", "possible": "10", "days_late": 0},
    {"category": "lab", "name": "lab1", "earned": "27", "possible": "30", "days_late": 0},
    {"category": "lab", "name": "lab2", "earned": "23", "possible": "30", "days_late": 0},
    {"category": "exam", "name": "midterm", "earned": "43", "possible": "50", "days_late": 0},
    {"category": "exam", "name": "final", "earned": "89.5", "possible": "100", "days_late": 0}]}
VERIFIER = '''"""Use case {n} of grade-calculator: {course}."""

from grades import check as check_grades
from grades import solve

EXPECTED = solve("{n}")


def check(run):
    return check_grades(run, EXPECTED)
'''


def policy_text(data):
    lines = [TITLE[data["course"]], "", "Grading", "", "Your final grade is weighted as follows:", ""]
    for c in data["categories"]:
        drop = c["drop_lowest"]
        note = "" if not drop else " (your lowest score is dropped)" if drop == 1 else f" (your lowest {drop} scores are dropped)"
        lines.append(f"{LABEL[c['name']]}: {c['weight']}%{note}")
    cut = data["cutoffs"]
    lines += ["", f"Late work loses {data['late_points_per_day']} percentage points for each day it is late, up to a "
              f"maximum of {data['late_points_max']} points.", "",
              f"Letter grades: A for {cut['A']} and above, B for {cut['B']} and above, C for {cut['C']} and above, "
              f"D for {cut['D']} and above, and F below {cut['D']}.", ""]
    return "\n".join(lines)


sources = {}
for n in ("001", "002", "003", "004", "005"):
    syllabus = json.loads((OLD / f"files/{n}/syllabus.json").read_text(encoding="utf-8"))
    book = json.loads((OLD / f"files/{n}/gradebook.json").read_text(encoding="utf-8"))
    if n == "001":
        book["students"].append(NOAH)
    sources[n] = (syllabus, book)
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "syllabus.txt").write_text(policy_text(syllabus), encoding="utf-8")
    with open(folder / "gradebook.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Student", "Category", "Assignment", "Score", "Out of", "Days late"])
        for student in book["students"]:
            for item in student["items"]:
                writer.writerow([student["student"], LABEL[item["category"]], item["name"], item["earned"] or "",
                                 item["possible"], item["days_late"]])
    prompt = json.loads((OLD / f"{n}.json").read_text(encoding="utf-8"))["prompt"]
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {"gradebook.csv": f"use-cases/files/{n}/gradebook.csv", "syllabus.txt": f"use-cases/files/{n}/syllabus.txt"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, course=syllabus["course"]), encoding="utf-8")
    # The case's files give what the student's rules give on the original data.
    policy, _ = rules.parse_syllabus(syllabus)
    students, _ = rules.parse_gradebook(book, policy)
    answers = rules.expected(policy, students)
    want = [[s["student"], "", "INC"] if answers[s["student"]]["incomplete"] else
            [s["student"], answers[s["student"]]["percent"], answers[s["student"]]["letter"]] for s in students]
    got = grades.rows(n)
    assert got == want, (n, got, want)
    print(n, got)


# The plausible mistakes, each a change to one rule; each must change some case's answer.
def graded(n, change):
    saved = {name: getattr(rules, name) for name in ("item_percent", "category_percent", "cut6", "letter_for", "round2")}
    change()
    try:
        return grades.solve(n)
    finally:
        for name, value in saved.items():
            setattr(rules, name, value)


def late_as_share():
    def item(item, syllabus):
        earned = Fraction(0) if item["earned"] is None else item["earned"]
        percent = 100 * earned / item["possible"]
        share = min(syllabus["late_points_per_day"] * item["days_late"], syllabus["late_points_max"])
        return max(percent * (100 - share) / 100, Fraction(0))
    rules.item_percent = item


def uncapped():
    def item(item, syllabus):
        earned = Fraction(0) if item["earned"] is None else item["earned"]
        return max(100 * earned / item["possible"] - syllabus["late_points_per_day"] * item["days_late"], Fraction(0))
    rules.item_percent = item


def below_zero():
    original = rules.item_percent
    def item(item, syllabus):
        earned = Fraction(0) if item["earned"] is None else item["earned"]
        if not item["days_late"]:
            return original(item, syllabus)
        return 100 * earned / item["possible"] - min(syllabus["late_points_per_day"] * item["days_late"],
                                                     syllabus["late_points_max"])
    rules.item_percent = item


def skip_ungraded():
    original = rules.category_percent
    def category(student, category, syllabus):
        kept = {**student, "items": [item for item in student["items"] if item["earned"] is not None]}
        return original(kept, category, syllabus)
    rules.category_percent = category


def drop_all():
    original = rules.category_percent
    def category(student, category, syllabus):
        items = [item for item in student["items"] if item["category"] == category["name"]]
        if items and len(items) <= category["drop_lowest"]:
            return rules.cut6(Fraction(0)), [], 0
        return original(student, category, syllabus)
    rules.category_percent = category


def exact_total():
    rules.cut6 = lambda value: value


def standard_scale():
    rules.letter_for = lambda percent, syllabus: next(
        (letter for letter, low in zip("ABCD", (90, 80, 70, 60)) if Fraction(percent) >= low), "F")


MISTAKES = {
    "the late penalty as a share of the score": late_as_share,
    "the late penalty not capped": uncapped,
    "a late item below 0": below_zero,
    "a missing score skipped, not 0": skip_ungraded,
    "drops taking every item of a short category": drop_all,
    "the final total from exact category values": exact_total,
    "letters on the standard 90/80/70/60 scale": standard_scale,
}
for mistake, change in MISTAKES.items():
    cases = []
    for n in sources:
        try:
            if graded(n, change) != grades.solve(n):
                cases.append(n)
        except (ZeroDivisionError, TypeError, ValueError):
            cases.append(n)
    print(f"{mistake}: {cases}")
    assert cases, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
