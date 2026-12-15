"""Use case 008 of pumping-quiz: four non-regularity problems over a and b, none with a language of last fall's quiz."""

import json

from quiz import FILES, check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

LAST_FALL = [problem["language"] for problem in json.loads((FILES / "008" / "key-fall2025.json").read_text(encoding="utf-8"))["problems"]]
REQUEST = Request(("a", "b"), [10] * 4, [NONREGULAR] * 4, avoid=LAST_FALL)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "008")
