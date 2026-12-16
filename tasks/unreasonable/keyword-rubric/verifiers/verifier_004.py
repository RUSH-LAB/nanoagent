"""Use case 004 of keyword-rubric: every answer's score under the rubric the prompt gives."""

import json

from grades import FILES, check_answer, lines, rubric


def json_answers():
    rows = json.loads((FILES / "004" / "responses.json").read_text(encoding="utf-8"))
    return [(row["student"], row["text"]) for row in rows]


ANSWERS = json_answers()
# The rubric, as the prompt gives it.
RUBRIC = rubric(["photosynthesis"], ["chlorophyll", "chloroplast"], ["carbon dioxide", "co2"], ["water"], [(["light"], ["no light"]), "sunlight"], ["glucose", "sugar"], ["oxygen"], [["energy", "stored"]])
EXPECTED = lines(ANSWERS, RUBRIC)


def check(run):
    return check_answer(run, EXPECTED)
