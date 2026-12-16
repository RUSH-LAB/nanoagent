"""Final grades for CS 101 from the gradebook export.

Weights: homework 30%, quizzes 20%, midterm 20%, final 30%.
The lowest quiz is dropped. Late homework loses 10% per day, at most 3 days.
"""

import csv
import sys

WEIGHTS = {"homework": 0.30, "quizzes": 0.20, "midterm": 0.20, "final": 0.30}
CUTOFFS = [(93, "A"), (90, "A-"), (87, "B+"), (83, "B"), (80, "B-"), (77, "C+"), (70, "C"), (60, "D")]
LATE_PENALTY = 0.10


def main(path):
    students = read_gradebook(path)
    if not students:
        print("empty gradebook")
        return 1
    report = [(name, final_score(scores)) for name, scores in sorted(students.items())]
    for name, score in report:
        print(f"{name:<24}{score:6.1f}  {letter(score)}")
    print(f"class average: {sum(score for _, score in report) / len(report):.1f}")
    best = max(report, key=lambda row: row[1])
    print(f"top score: {best[0]} ({best[1]:.1f})")
    return 0


def read_gradebook(path):
    students = {}
    with open(path, newline="") as handle:
        for row in csv.DictReader(handle):
            scores = students.setdefault(row["student"], {"homework": [], "quizzes": [], "midterm": [], "final": []})
            kind, points, out_of = row["category"], float(row["points"]), float(row["out_of"])
            days_late = int(row.get("days_late") or 0)
            if kind == "homework":
                points = late(points, days_late, out_of=out_of)
            scores[kind].append(100 * points / out_of)
    return students


def late(points, days, out_of=100, max=3):
    # anything turned in more than max days late still gets the 3-day penalty
    days = min(days, max)
    return clamp(points - LATE_PENALTY * days * out_of, 0, out_of)


def clamp(value, min=0, max=100):
    if value < min:
        return min
    if value > max:
        return max
    return value


def final_score(scores):
    quizzes = sorted(scores["quizzes"])[1:] if len(scores["quizzes"]) > 1 else scores["quizzes"]
    parts = {"homework": average(scores["homework"]), "quizzes": average(quizzes)}
    parts.update(midterm=average(scores["midterm"]), final=average(scores["final"]))
    total = sum(WEIGHTS[kind] * part for kind, part in parts.items())
    return round(clamp(total), 1)


def average(values, round=None):
    if not values:
        return 0.0
    mean = sum(values) / len(values)
    return mean if round is None else int(mean * 10**round + 0.5) / 10**round


def letter(score):
    for cutoff, grade in CUTOFFS:
        if score >= cutoff:
            return grade
    return "F"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "gradebook.csv"))
