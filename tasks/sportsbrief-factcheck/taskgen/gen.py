"""Build sportsbrief-factcheck from its old version: the student's rules.py (render, evaluate) copied into verifiers/,
the old natural prompts and box-score files kept (case 003's pasted table moved into a CSV file), and per case a
verifier whose CLAIMS are the meanings of the message's claims, parsed here and checked to render back to the
message's exact sentences with the student's render; the labels are the student's evaluate on the box score. Checks
every plausible misreading changes some case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import importlib
import json
import re
import shutil
import sys
from pathlib import Path

TASK = "sportsbrief-factcheck"
OLD = Path.cwd() / "old-versions" / TASK
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
sys.path.insert(0, str(OUT / "verifiers"))
rules = importlib.import_module("rules")

specs = {n: json.loads((OLD / f"use-cases/{n}.json").read_text(encoding="utf-8")) for n in ("001", "002", "003", "004", "005")}
# Case 003 pasted its box score as a table; it becomes the CSV export the editor has.
table = specs["003"]["prompt"]
rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in table.splitlines() if line.startswith("| ") and "---" not in line]
csv_text = "player,team,minutes,points,rebounds,assists\n" + "".join(",".join(row) + "\n" for row in rows[1:])
specs["003"]["prompt"] = ("Fact-checking a recap of Delta Otters 101, Ridge Wolves 95 (Otters at home). The box score is "
                          "attached. The writer's claims:\n\n" + table.split("The writer's claims:\n", 1)[1])
specs["003"]["files"] = {"otters_wolves_box.csv": "use-cases/files/003/otters_wolves_box.csv"}
# The messages name no files: the box score is just attached.
for n, (old, new) in {"001": ("The box score is in lynx_herons_box.csv.", "The box score is attached."),
                      "002": ("box score: foxes_bison.json", "box score attached"),
                      "004": ("Box score is in box_score.csv.", "Box score attached."),
                      "005": ("stats in otters_wolves.csv:", "box score attached:")}.items():
    assert old in specs[n]["prompt"], n
    specs[n]["prompt"] = specs[n]["prompt"].replace(old, new)
# What each message says about the game a CSV box score leaves out: the teams and the final score.
GAMES = {
    "001": {"home_team": "Harbor Lynx", "away_team": "Bayou Herons", "home_score": 104, "away_score": 97},
    "002": None,
    "003": {"home_team": "Delta Otters", "away_team": "Ridge Wolves", "home_score": 101, "away_score": 95},
    "004": {"home_team": "Harbor Lynx", "away_team": "Bayou Herons", "home_score": 104, "away_score": 97},
    "005": {"home_team": "Delta Otters", "away_team": "Ridge Wolves", "home_score": 101, "away_score": 95},
}
CLAIM = re.compile(r"^(\d+)\. (?:(The) )?(.+?) (scored|grabbed|handed out|played) (at least|more than|exactly|at most|fewer than) "
                   r"(\d+) (points|rebounds|assists|minutes)\.$", re.M)
WORD = {phrase: key for key, phrase in rules.PHRASE.items()}
VERIFIER = '''"""Use case {n} of sportsbrief-factcheck: the claims in the message, as their meanings, checked against the box score."""

from factcheck import check_claims, expected_lines

BOX = "{box}"
GAME = {game!r}
CLAIMS = {claims!r}
EXPECTED = expected_lines("{n}", BOX, GAME, CLAIMS)


def check(run):
    return check_claims(run, "{n}", BOX, GAME, CLAIMS)
'''
for old in (OUT / "use-cases").glob("files/*"):
    shutil.rmtree(old)
claims_of = {}
for n, spec in specs.items():
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    if n == "003":
        (folder / "otters_wolves_box.csv").write_text(csv_text, encoding="utf-8")
    else:
        for name, path in spec["files"].items():
            shutil.copy(OLD / path, folder / name)
    found = CLAIM.findall(spec["prompt"])
    claims = [{"subject_kind": "team" if the else "player", "subject": subject, "stat": stat,
               "comparator": WORD[phrase], "value": int(value)} for _, the, subject, _, phrase, value, stat in found]
    sentences = re.findall(r"^\d+\. (.+)$", spec["prompt"], re.M)
    assert [rules.render(claim) for claim in claims] == sentences, n
    claims_of[n] = claims
    box = next(iter(spec["files"]))
    spec["verifier"] = f"verifiers/verifier_{n}.py"
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, box=box, game=GAMES[n], claims=claims), encoding="utf-8")

factcheck = importlib.import_module("factcheck")
for n, claims in claims_of.items():
    box = next(iter(specs[n]["files"]))
    print(n, factcheck.expected_lines(n, box, GAMES[n], claims))


def variant(change):
    """Lines from a misreading: ``change(box_score, claim)`` gives (label, number), or None for the right reading."""
    def lines(n):
        box_score = factcheck.read_box(n, next(iter(specs[n]["files"])), GAMES[n])
        out = []
        for index, claim in enumerate(claims_of[n], 1):
            label, observed = change(box_score, claim) or rules.evaluate(box_score, claim)
            out.append(factcheck.line(index, label, observed))
        return out
    return lines


def summed(box_score, claim):
    if claim["subject_kind"] == "team" and claim["stat"] != "points":
        total = sum(p[claim["stat"]] for p in box_score["players"] if p["team"] == claim["subject"])
        if total:
            return ("supported" if rules.compare(total, claim["comparator"], claim["value"]) else "contradicted"), total
    return None


def inclusive(box_score, claim):
    label, observed = rules.evaluate(box_score, claim)
    if observed is not None and observed == claim["value"] and claim["comparator"] in ("more_than", "fewer_than"):
        return "supported", observed
    return None


def absent_contradicted(box_score, claim):
    label, observed = rules.evaluate(box_score, claim)
    return ("contradicted", None) if label == "not_found" else None


MISREADINGS = {"team stats added up from the players": summed, "more than and fewer than read as inclusive": inclusive,
               "a claim with no number marked contradicted": absent_contradicted}
for name, change in MISREADINGS.items():
    hits = [n for n in claims_of if variant(change)(n) != factcheck.expected_lines(n, next(iter(specs[n]["files"])), GAMES[n], claims_of[n])]
    print(f"{name:44} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
