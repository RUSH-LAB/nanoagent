"""Writes prereq-semester-planner's files: each case's remaining_courses.csv, the degree planner's export of the
courses a student still needs, in the audit's order, with credits and prerequisites.

    python3 gen.py <repo root>
"""

import csv
import io
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/prereq-semester-planner/use-cases/files"

# case -> [(code, title, credits, [prerequisites])], in the audit's order
CASES = {
    # A part-time computer science minor, 8 credits a term.
    "001": [("MATH 101", "Single Variable Calculus I", 3, []), ("COMP 140", "Computational Thinking", 4, []),
            ("MATH 102", "Single Variable Calculus II", 3, ["MATH 101"]),
            ("COMP 182", "Algorithmic Thinking", 4, ["COMP 140", "MATH 102"]),
            ("PHYS 101", "Mechanics", 3, ["MATH 101"]), ("COMP 215", "Introduction to Program Design", 4, ["COMP 182"]),
            ("STAT 210", "Probability and Statistics", 3, ["MATH 102"]),
            ("COMP 321", "Introduction to Computer Systems", 3, ["COMP 215", "STAT 210"])],
    # A data science certificate at 10 credits a term, where a 4-credit course does not fit but a later 3 does.
    "002": [("DSCI 101", "Introduction to Data Science", 3, []), ("STAT 280", "Statistical Computing", 4, []),
            ("MATH 211", "Linear Algebra", 3, []), ("DSCI 201", "Data Wrangling", 4, ["DSCI 101"]),
            ("STAT 310", "Regression Analysis", 4, ["STAT 280", "MATH 211"]),
            ("DSCI 220", "Data Visualization", 3, ["DSCI 101"]),
            ("DSCI 303", "Machine Learning", 4, ["STAT 310", "DSCI 201"]),
            ("DSCI 435", "Data Science Capstone", 3, ["DSCI 303", "DSCI 220"]),
            ("DSCI 210", "Data Ethics Seminar", 1, ["DSCI 101"])],
    # A planner export where two electrical engineering courses each list the other as a prerequisite.
    "003": [("ELEC 220", "Fundamentals of Computer Engineering", 4, []),
            ("ELEC 242", "Fundamentals of Electrical Engineering II", 4, ["ELEC 220"]),
            ("ELEC 326", "Digital Logic Design", 4, ["ELEC 220", "ELEC 327"]),
            ("ELEC 327", "Digital Systems Laboratory", 1, ["ELEC 326"]),
            ("ELEC 305", "Introduction to Physical Electronics", 3, ["ELEC 242"])],
    # A part-time nursing student capped at 6 credits, with an 8-credit clinical practicum.
    "004": [("NURS 301", "Health Assessment", 3, []), ("NURS 310", "Pathophysiology", 3, []),
            ("NURS 320", "Pharmacology", 3, ["NURS 310"]), ("NURS 410", "Clinical Practicum", 8, ["NURS 301", "NURS 320"]),
            ("NURS 420", "Community Health", 3, ["NURS 301"])],
    # A full-time economics major, 16 credits a term.
    "005": [("ECON 100", "Principles of Economics", 3, []), ("MATH 101", "Single Variable Calculus I", 3, []),
            ("STAT 280", "Statistical Computing", 4, []), ("ECON 200", "Intermediate Microeconomics", 4, ["ECON 100", "MATH 101"]),
            ("ECON 203", "Intermediate Macroeconomics", 4, ["ECON 100"]),
            ("ECON 209", "Applied Econometrics", 4, ["STAT 280", "ECON 200"]),
            ("MATH 212", "Multivariable Calculus", 3, ["MATH 101"]), ("ECON 400", "Game Theory", 3, ["ECON 200", "MATH 212"]),
            ("ECON 446", "Senior Seminar", 3, ["ECON 209", "ECON 203"])],
}

for case, courses in CASES.items():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["Course", "Title", "Credits", "Prerequisites"])
    for code, title, credits, prereqs in courses:
        writer.writerow([code, title, credits, "; ".join(prereqs)])
    (ROOT / case).mkdir(parents=True, exist_ok=True)
    (ROOT / case / "remaining_courses.csv").write_text(out.getvalue(), encoding="utf-8")
