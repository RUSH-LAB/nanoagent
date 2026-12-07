"""Checks that no tool-index case is degenerate: each plausible mistake, a change to one of the student's rules,
changes at least one case's answer. Run from tasks/tool-index/verifiers."""

import importlib
import re
import sys
from collections import Counter

sys.path.insert(0, ".")
import index  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {case: importlib.import_module(f"verifier_{case}").EXPECTED for case in CASES}
original = {name: getattr(index, name) for name in ("collapse", "first_sentence", "shortened", "summary", "duplicates",
                                                    "index")}


def mistake(name, **patches):
    for attr, value in patches.items():
        setattr(index, attr, value)
    try:
        changed = [case for case in CASES if index.expected(case) != RIGHT[case]]
    finally:
        for attr, value in original.items():
            setattr(index, attr, value)
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


def ends_at(pattern, keep=1):
    def first(text):
        found = re.search(pattern, text)
        return text[: found.start() + keep] if found else text
    return first


def hard_cut(text):
    return text if len(text) <= 100 else text[:99] + "…"


def cut_at_100(text):
    if len(text) <= 100:
        return text
    words, kept = text.split(" "), ""
    for word in words:
        if len((kept + " " + word).strip()) > 100:
            break
        kept = (kept + " " + word).strip()
    return kept + "…"


def sorted_by(key):
    def build(tools):
        twice = original["duplicates"]([name for name, _ in tools])
        if twice:
            return False, twice, []
        ordered = sorted(tools, key=key)
        return True, [], [f"{name}: {index.summary(description)}" for name, description in ordered]
    return build


results = [
    mistake("? and ! end a sentence too", first_sentence=ends_at(r"[.?!] [A-Z]")),
    mistake("any period and space ends a sentence", first_sentence=ends_at(r"\. ")),
    mistake("the sentence's period dropped", first_sentence=ends_at(r"\. [A-Z]", keep=0)),
    mistake("whitespace not collapsed", collapse=lambda text: text.strip()),
    mistake("long summaries cut mid-word", shortened=hard_cut),
    mistake("long summaries cut to 100 before the ellipsis", shortened=cut_at_100),
    mistake("no ellipsis on a cut", shortened=lambda text: original["shortened"](text).rstrip("…")),
    mistake("an empty description left empty",
            summary=lambda d: original["shortened"](original["first_sentence"](original["collapse"](d or "")))),
    mistake("sorted by exact name (capitals first)", index=sorted_by(lambda tool: tool[0])),
    mistake("names differing in case kept in file order", index=sorted_by(lambda tool: tool[0].lower())),
    mistake("lowercase before uppercase on a tie", index=sorted_by(lambda tool: (tool[0].lower(), tool[0].swapcase()))),
    mistake("names compared ignoring case for duplicates",
            duplicates=lambda names: sorted({n.lower() for n, c in Counter(n.lower() for n in names).items() if c > 1})),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
