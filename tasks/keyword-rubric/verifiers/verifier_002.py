"""Use case 002 of keyword-rubric: every answer's score under the rubric the prompt gives."""

import csv

from grades import FILES, check_answer, lines, rubric


def csv_answers():
    with (FILES / "002" / "answers.csv").open(newline="", encoding="utf-8") as file:
        return [(row["student_id"], row["answer"]) for row in csv.DictReader(file)]


ANSWERS = csv_answers()
# The rubric, as the prompt gives it.
RUBRIC = rubric(["hash function"], ["bucket", "buckets", "slot"], [(["collision"], ["can't happen"]), (["collisions"], ["can't happen"])], ["chaining", "open addressing", "probing"])
EXPECTED = lines(ANSWERS, RUBRIC)


def check(run):
    return check_answer(run, EXPECTED)
