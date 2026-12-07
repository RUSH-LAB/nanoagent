"""Builds tasks/triage-similar-incidents from history.py's five team exports. Run from the worktree: python3 gen.py

Each case is one team's incident history export and the notes of a new incident, which the on-call engineer pastes.
Then checks every plausible mistake changes some case's answer."""

import importlib
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path.cwd() / "tasks/triage-similar-incidents"
sys.path.insert(0, str(HERE))
from history import TEAMS  # noqa: E402

HISTORY = "incident-history.jsonl"
PROMPTS = {
    "001": "Just got paged for {service}. The alert notes say: \"{notes}\" Our incident history export is attached. "
           "Has this happened before? Which past incident is it, so I can see how it was fixed?",
    "002": "New incident on {service}, notes from the responder: \"{notes}\" I've attached the export of our past "
           "incidents. Which one is this closest to?",
    "003": "Can you find the past incident that matches this one before I start digging? It's on {service}. "
           "Notes: \"{notes}\" History export attached.",
    "004": "Paged at 3am, still half asleep. {service} again. Here's what the alert says: \"{notes}\" The incident "
           "history is attached. Which past incident does this repeat?",
    "005": "Our status page lead pasted these notes for the {service} incident: \"{notes}\" Before we escalate, which "
           "past incident in the attached history looks like the same thing?",
}
WHAT = {"001": "the inventory team's history; one past incident repeats the new one.",
        "002": "the logistics team's history; a later write-up of the same failure shares the words but not the phrases.",
        "003": "the recommendations team's history; a postmortem quotes the alert and goes on about a second incident.",
        "004": "the billing team's history; the same alert was filed twice, so two incidents tie.",
        "005": "the checkout team's history; one past incident repeats the new one."}
VERIFIER = '''"""Use case {n} of triage-similar-incidents: {what}"""

from similar import check as check_answer
from similar import closest

NOTES = {notes!r}  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("{n}", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("*.py"):
    old.unlink()
shutil.copy(HERE / "similar.py", OUT / "verifiers/similar.py")
sys.path.insert(0, str(OUT / "verifiers"))
for n, (service, notes, past) in TEAMS.items():
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    (folder / HISTORY).write_text("".join(json.dumps({"id": i, "service": s, "summary": summary, "resolution": r}) + "\n"
                                          for i, s, summary, r in past), encoding="utf-8")
    text = PROMPTS[n].format(service=service, notes=notes)
    for bad in ";{}[]=|<>`":
        assert bad not in text, (n, bad)
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, what=WHAT[n], notes=notes), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps({
        "prompt": text, "verifier": f"verifiers/verifier_{n}.py", "files": {HISTORY: f"use-cases/files/{n}/{HISTORY}"}},
        indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)


# The plausible mistakes; each must change some case's answer.
def grams(text, k):
    found = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(found[i:i + k]) for i in range(len(found) - k + 1)} or {" ".join(found)}


def answer(past, notes, score=lambda a, b: len(a & b) / len(a | b), k=3, one=False):
    query = grams(notes, k)
    similarity = {i: score(query, grams(summary, k)) for i, _, summary, _ in past}
    best = max(similarity.values())
    top = sorted(i for i, v in similarity.items() if v == best)
    return [f"Match: {i}" for i in top[:1] if one] or [f"Match: {i}" for i in top]


MISTAKES = {
    "single words compared instead of 3-word runs": dict(k=1),
    "how much of the new notes a ticket contains, instead of Jaccard": dict(score=lambda a, b: len(a & b) / len(a)),
    "only one incident named when two tie": dict(one=True),
}
RIGHT = {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in TEAMS}
for n, (_, notes, past) in TEAMS.items():
    assert answer(past, notes) == RIGHT[n], n
for mistake, settings in MISTAKES.items():
    caught = [n for n, (_, notes, past) in TEAMS.items() if answer(past, notes, **settings) != RIGHT[n]]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
