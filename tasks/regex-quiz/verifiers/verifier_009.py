"""Use case 009 of regex-quiz: three write problems and two equivalence questions over a and b, none repeating last fall's quiz."""

import json

from quiz import FILES, check_run, expected, language_dfa, regex_dfa, Request

LAST_FALL = json.loads((FILES / "009" / "key-fall2025.json").read_text(encoding="utf-8"))["problems"]
REQUEST = Request(
    ("a", "b"),
    [("write", 10)] * 3 + [("equivalence", 10)] * 2,
    avoid_languages=[language_dfa(p["language"]) for p in LAST_FALL if p["kind"] == "write"],
    avoid_pairs=[(regex_dfa(p["left"], "ab"), regex_dfa(p["right"], "ab")) for p in LAST_FALL if p["kind"] == "equivalence"],
)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "009")
