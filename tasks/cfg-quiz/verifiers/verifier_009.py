"""Use case 009 of cfg-quiz: four write problems over a and b, none with a language of last spring's quiz."""

import json

from quiz import FILES, check_run, expected, Request

LAST_SPRING = [p["language"] for p in json.loads((FILES / "009" / "key-spring2026.json").read_text(encoding="utf-8"))["problems"]]
REQUEST = Request(("a", "b"), [("write", 10)] * 4, avoid=LAST_SPRING)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "009")
