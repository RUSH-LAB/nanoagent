"""Writes tasks/sportsbrief-budget from the old version's cases: python3 gen.py <repo>.
Every case gives the old case's snippets in the message, numbered as a person pastes them, one "3. (9) text" line
each (the old id s03 is item 3). Each verifier holds its snippets and budget and solves with brief.py, which
is checked against the student's rules.best; each plausible mistake must change some case's answer."""

import csv
import itertools
import json
import re
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OLD = REPO / "old-versions/sportsbrief-budget"
OUT = REPO / "tasks/sportsbrief-budget"
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(REPO / "submissions/sportsbrief-budget")]
from verifier.rules import best as student_best  # noqa: E402


def old_prompt(n):
    return json.loads((OLD / f"use-cases/{n}.json").read_text())["prompt"]


def inline(n):
    """The snippets an old prompt lists, as (id, importance, text)."""
    text = old_prompt(n)
    found = re.findall(r"^(s\d\d) \((\d+)\) (.+)$", text, re.M)
    found = found or re.findall(r"^\| (s\d\d) \| (\d+) \| (.+?) \|$", text, re.M)
    found = found or re.findall(r'^- (s\d\d), importance (\d+): "(.+)"$', text, re.M)
    return [(i, int(w), t) for i, w, t in found]


def lines(snippets):
    return "\n".join(f"{i}. ({w}) {t}" for i, w, t in snippets)


def numbered(snippets):
    return [(int(i[1:]), w, t.replace("; ", ". ")) for i, w, t in snippets]  # a period for a semicolon: the same words


with open(OLD / "use-cases/files/001/weekend_candidates.csv", newline="", encoding="utf-8") as handle:
    WEEKEND = numbered([(r["id"], int(r["importance"]), r["text"]) for r in csv.DictReader(handle)])
MORNING = numbered([(s["id"], s["importance"], s["text"]) for s in json.loads((OLD / "use-cases/files/002/morning_snippets.json").read_text())])
LATE = numbered(inline("004"))
PUSH = numbered(inline("005"))

CASES = {
    "001": {"snippets": WEEKEND, "budget": 60, "prompt": (
        "Here are this weekend's candidate items for the Gulf Coast league newsletter, with the editor's importance "
        "(1 to 10) in brackets. The weekend brief has room for 60 words. Which items should go in to get the most "
        "importance?\n\n" + lines(WEEKEND))},
    "002": {"snippets": MORNING, "budget": 40, "prompt": (
        "Morning brief candidates below, importance in brackets. Budget is 40 words, max out the importance. Which "
        "ones?\n\n" + lines(MORNING))},
    "003": {"snippets": LATE[:4], "budget": 18, "prompt": (
        "The late-night slot got squeezed to 18 words tonight because of the playoff special. What can I fit from "
        "these? Number in brackets is the editor's importance.\n\n" + lines(LATE[:4]))},
    "004": {"snippets": LATE, "budget": 75, "prompt": (
        "Hey! Doing the late-night brief and I've got 75 tokens to fill. Here are the eight candidates, importance "
        "score in brackets:\n\n" + lines(LATE) + "\n\nWhat should go in?")},
    "005": {"snippets": PUSH, "budget": 18, "prompt": (
        "Tiny push alert, only 18 tokens. My gut says lead with the coaching news since it's the biggest story, but "
        "tell me what packs best:\n\n" + lines(PUSH))},
}

VERIFIER = '''"""Verifier for sportsbrief-budget case {n}: the best selection of these snippets within {budget} words (brief.py)."""

from brief import answer, check_answer

# (item number, importance, text), as the message lists them
SNIPPETS = {snippets!r}
BUDGET = {budget}
EXPECTED = answer(SNIPPETS, BUDGET)


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "brief.py", OUT / "verifiers/brief.py")
sys.path.insert(0, str(OUT / "verifiers"))
import brief  # noqa: E402

for n, spec in CASES.items():
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py"}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, budget=spec["budget"], snippets=spec["snippets"]), encoding="utf-8")
    got = brief.answer(spec["snippets"], spec["budget"])
    worth, used, ids = student_best([{"id": f"s{i:02d}", "importance": w, "tokens": len(t.split())} for i, w, t in spec["snippets"]],
                                    spec["budget"])
    assert got == [f"Selected: {', '.join(str(int(i[1:])) for i in ids) or 'none'}", f"Tokens: {used}", f"Importance: {worth}"], (n, got)
    print(n, got, [(i, w, len(t.split())) for i, w, t in spec["snippets"]])


def greedy(snippets, budget, key):
    chosen, room = [], budget
    for i, w, t in sorted(snippets, key=key):
        if len(t.split()) <= room:
            chosen.append(i)
            room -= len(t.split())
    return sorted(chosen)


def exhaustive(snippets, budget, size, ties):
    sets = [c for k in range(len(snippets) + 1) for c in itertools.combinations(snippets, k)
            if sum(size(t) for _, _, t in c) <= budget]
    top = max(sum(w for _, w, _ in c) for c in sets)
    sets = [c for c in sets if sum(w for _, w, _ in c) == top]
    return sorted(i for i, _, _ in ties(sets))


def ids(n):
    return brief.answer(CASES[n]["snippets"], CASES[n]["budget"])[0].removeprefix("Selected: ")


MISTAKES = {
    "most important first": lambda s, b: greedy(s, b, lambda x: (-x[1], x[0])),
    "best importance per word first": lambda s, b: greedy(s, b, lambda x: (-x[1] / len(x[2].split()), x[0])),
    "words by the regex \\w+": lambda s, b: exhaustive(s, b, lambda t: len(re.findall(r"\w+", t)),
                                                       lambda sets: min(sets, key=lambda c: (sum(len(t.split()) for *_, t in c), sorted(i for i, *_ in c)))),
    "ties to the most tokens": lambda s, b: exhaustive(s, b, lambda t: len(t.split()),
                                                       lambda sets: max(sets, key=lambda c: (sum(len(t.split()) for *_, t in c), [-i for i in sorted(i for i, *_ in c)]))),
    "ties to the last ids": lambda s, b: exhaustive(s, b, lambda t: len(t.split()),
                                                    lambda sets: min(sets, key=lambda c: (sum(len(t.split()) for *_, t in c), [-i for i in sorted(i for i, *_ in c)]))),
}
for name, mistake in MISTAKES.items():
    changed = [n for n, spec in CASES.items() if (", ".join(map(str, mistake(spec["snippets"], spec["budget"]))) or "none") != ids(n)]
    print(f"{name}: changes cases {changed}")
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
