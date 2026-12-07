"""Writes tasks/zl166-ranked-choice-recounter: python3 gen.py <repo>. The five elections of the old task, the ballots
said in the message (case 005: the co-op's ballot export, ballots.csv). The verifier recounts with rcv.py; this
script checks it against the student's recount_election and that each plausible mistake changes some case."""

import csv
import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/zl166-ranked-choice-recounter"
OUT = REPO / "tasks/zl166-ranked-choice-recounter"
HERE = Path(__file__).resolve().parent


def numbered(ballots, joiner=", "):
    return "\n".join(f"{i}. {joiner.join(b)}" for i, b in enumerate(ballots, 1))


GARDEN = [["oak", "pine"], ["oak", "maple"], ["oak"], ["pine", "maple"], ["pine", "oak"], ["maple", "pine"],
          ["maple", "willow", "pine"], ["willow", "maple"], ["pine", "willow"]]
COUNCIL = [["Ortiz", "Hughes"], ["Ortiz"], ["Nakamura", "Ortiz"], ["Ortiz", "Nakamura"], ["Hughes"],
           ["Ortiz", "Hughes", "Nakamura"], ["Ortiz"]]
CLASS = [["anna", "cal"], ["anna", "dirk"], ["anna"], ["bea", "cal"], ["bea", "dirk"], ["bea"], ["cal", "bea"],
         ["cal", "bea"], ["dirk", "anna"], ["dirk", "anna"]]
JERSEY = [["red"], ["red"], ["red"], ["green"], ["green"], ["blue", "green"], ["blue", "green"], ["blue"], ["blue"],
          ["green"], ["red", "blue"]]
COOP = [["kim"], ["park"], ["park", "lee"], ["kim"], ["kim", "park"], ["lee"], ["lee"], ["lee"], ["park", "lee"],
        ["kim", "park"], ["lee"], ["lee"], ["park", "lee"], ["park"], ["lee"]]

CASES = {
    "001": {"candidates": ["maple", "oak", "pine", "willow"], "ballots": GARDEN,
            "prompt": "We just ran our garden club's vote for which tree to plant by the entrance, ranked choice. "
                      "Options were maple, oak, pine and willow. Nine members voted:\n\n" + numbered(GARDEN)
                      + "\n\nCould you do the instant-runoff count and tell me which tree won and who got knocked out "
                        "along the way?"},
    "002": {"candidates": ["Hughes", "Nakamura", "Ortiz"], "ballots": COUNCIL,
            "prompt": "Can you count our student council vote? It's ranked choice between Hughes, Nakamura and Ortiz. "
                      "The seven ballots, first choice first:\n\n" + numbered(COUNCIL, " then ")
                      + "\n\nWho won?"},
    "003": {"candidates": ["anna", "bea", "cal", "dirk"], "ballots": CLASS,
            "prompt": "Need a ranked-choice recount for our class rep election, I think it comes down to a tie "
                      "somewhere. Candidates: anna, bea, cal, dirk. Ten ballots (first choice listed first):\n\n"
                      + numbered(CLASS) + "\n\nWho wins, and in what order were people eliminated?"},
    "004": {"candidates": ["blue", "green", "red"], "ballots": JERSEY,
            "prompt": "Quick one: three-way ranked-choice vote between red, green and blue for the team jersey. "
                      "Eleven people voted, some only gave a first choice:\n\n" + numbered(JERSEY, " then ")
                      + "\n\nRun it as instant runoff and give me the winner and the elimination order."},
    "005": {"candidates": ["kim", "lee", "park"], "file": "ballots.csv",
            "prompt": "The ballots from our co-op board election are attached, exported from the voting form: one row "
                      "per ballot, first to third choice, blanks where someone didn't rank more. It's ranked choice, "
                      "instant runoff. Who won, and who was eliminated?"},
}

VERIFIER = '''"""Verifier for zl166-ranked-choice-recounter case {n}: the instant-runoff count (rcv.py)."""

from rcv import {imports}

CANDIDATES = {candidates!r}
BALLOTS = {ballots}
EXPECTED = answer(CANDIDATES, BALLOTS)


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "rcv.py", OUT / "verifiers/rcv.py")
sys.path[:0] = [str(OUT / "verifiers"), str(STUDENT), str(STUDENT / "src")]
import rcv  # noqa: E402
from plugin.recount import recount_election  # noqa: E402

for n, spec in CASES.items():
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    case = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py"}
    if "file" in spec:
        folder.mkdir(parents=True)
        with open(folder / spec["file"], "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["ballot", "first", "second", "third"])
            writer.writerows([i, *(b + [""] * (3 - len(b)))] for i, b in enumerate(COOP, 1))
        case["files"] = {spec["file"]: f"use-cases/files/{n}/{spec['file']}"}
        imports, ballots = "answer, ballots_file, check_answer", f'ballots_file("{n}", "{spec["file"]}")'
        spec["ballots"] = rcv.ballots_file(n, spec["file"])
    else:
        imports, ballots = "answer, check_answer", repr(spec["ballots"])
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(
        VERIFIER.format(n=n, imports=imports, candidates=spec["candidates"], ballots=ballots), encoding="utf-8")
    got = rcv.recount(spec["candidates"], spec["ballots"])
    out = recount_election(SimpleNamespace(candidates=spec["candidates"],
                                           ballots=[SimpleNamespace(rankings=b) for b in spec["ballots"]]), None)
    assert got == ([r.eliminated for r in out.rounds if r.eliminated], out.winner), (n, got, out)
    print(n, rcv.answer(spec["candidates"], spec["ballots"]))


def wrong(candidates, ballots, *, first_alpha=False, all_ballots=False, half=False):
    active, eliminated = set(candidates), []
    while True:
        ordered = sorted(active)
        counts = {c: 0 for c in ordered}
        for b in ballots:
            choice = next((c for c in b if c in active), None)
            if choice:
                counts[choice] += 1
        base = len(ballots) if all_ballots else sum(counts.values())
        winner = next((c for c in ordered if (counts[c] * 2 >= base if half else counts[c] * 2 > base)), None)
        if winner or len(active) == 1:
            return [f"Eliminated: {', '.join(eliminated) or 'none'}", f"Winner: {winner or ordered[0]}"]
        tied = [c for c in ordered if counts[c] == min(counts.values())]
        out = min(tied) if first_alpha else max(tied)
        eliminated.append(out)
        active.remove(out)


for mistake in ["first_alpha", "all_ballots", "half"]:
    changed = [n for n, s in CASES.items() if wrong(s["candidates"], s["ballots"], **{mistake: True})
               != rcv.answer(s["candidates"], s["ballots"])]
    print(f"{mistake}: changes cases {changed}")
    assert changed, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
