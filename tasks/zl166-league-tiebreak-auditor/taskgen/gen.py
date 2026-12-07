"""Build zl166-league-tiebreak-auditor: the student's standings.py copied into verifiers/ with its contract trimmed to plain
dataclasses, and per case a rec league's results, in the organizer's message for a short season or as the league
app's CSV export for a longer one, with the points system the message states. Seeded results are drawn until every
case's required mistake shows; an independent table with a switch per plausible mistake checks every verifier and
that each mistake changes some case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import csv
import importlib
import io
import json
import random
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

TASK = "zl166-league-tiebreak-auditor"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
(OUT / "use-cases").mkdir(exist_ok=True)
shutil.copy(SUB / "src/plugin/standings.py", OUT / "verifiers/standings.py")
(OUT / "verifiers/contract.py").write_text('''"""The student's contract types that standings.py uses, as plain dataclasses."""

from dataclasses import dataclass


@dataclass
class Match:
    home: str
    away: str
    home_score: int
    away_score: int


@dataclass
class StandingsInput:
    teams: list[str]
    matches: list[Match]
    win_points: int
    draw_points: int
    loss_points: int


@dataclass
class Standing:
    rank: int
    team: str
    played: int
    points: int
    goals_for: int
    goals_against: int
    goal_difference: int


@dataclass
class StandingsOutput:
    standings: list[Standing]
''', encoding="utf-8")

MISTAKES = ["gf-before-gd", "name-descending", "standard-points", "drop-idle-team", "draw-zero", "away-swapped"]
# case: (teams, matches, (win, draw, loss), export?, idle team, required mistakes)
CASES = {
    "001": (["Athletic", "Borough", "Celtic", "Dynamo", "Eagles", "Falcons"], 10, (3, 1, 0), False, None, ["gf-before-gd", "name-descending"]),
    "002": (["Harbor Rovers", "Mill Lane", "Northside", "Old Boys", "Park Rangers", "Quarry United", "Riverside", "St. Jude's"], 22, (3, 1, 0), True, "St. Jude's", ["drop-idle-team", "away-swapped"]),
    "003": (["Bluebirds", "Comets", "Hornets", "Lions", "Tigers"], 8, (2, 1, 0), False, None, ["standard-points"]),
    "004": (["Ashford", "Brookvale", "Castleton", "Denby", "Elmwood", "Fairfield", "Glenmore"], 18, (3, 1, 0), True, None, ["gf-before-gd", "draw-zero"]),
    "005": (["Cobras", "Jets", "Orcas", "Pumas", "Vipers", "Wolves"], 12, (3, 2, 1), False, None, ["standard-points", "name-descending"]),
}


def season(rng, teams, count, idle):
    playing = [t for t in teams if t != idle]
    pairs = [(a, b) for a in playing for b in playing if a != b]
    rng.shuffle(pairs)
    chosen, seen = [], set()
    for a, b in pairs:
        if frozenset((a, b)) not in seen and len(chosen) < count:
            seen.add(frozenset((a, b)))
            chosen.append((a, b, rng.choice([0, 0, 1, 1, 1, 2, 2, 3, 4]), rng.choice([0, 0, 1, 1, 1, 2, 2, 3])))
    return chosen


def table(teams, matches, points, mistake=None):
    """The answer lines by an independent table; ``mistake`` switches one plausible error on."""
    win, draw, loss = (3, 1, 0) if mistake == "standard-points" else points
    if mistake == "draw-zero":
        draw = 0
    rows = {t: [0, 0, 0, 0] for t in teams}
    for home, away, hs, as_ in matches:
        if mistake == "away-swapped":
            hs, as_ = as_, hs
        for team, mine, theirs in ((home, hs, as_), (away, as_, hs)):
            row = rows[team]
            row[0] += 1
            row[2] += mine
            row[3] += theirs
            row[1] += win if mine > theirs else draw if mine == theirs else loss
    names = [t for t in teams if rows[t][0] or mistake != "drop-idle-team"]
    if mistake == "gf-before-gd":
        names.sort(key=lambda t: (-rows[t][1], -rows[t][2], -(rows[t][2] - rows[t][3]), t))
    else:
        names.sort(key=lambda t: t, reverse=mistake == "name-descending")
        names.sort(key=lambda t: (-rows[t][1], -(rows[t][2] - rows[t][3]), -rows[t][2]))
    return [f"{rank}. {t}: played {rows[t][0]}, points {rows[t][1]}, for {rows[t][2]}, against {rows[t][3]}, "
            f"difference {rows[t][2] - rows[t][3]}" for rank, t in enumerate(names, 1)]


def said(home, away, hs, as_):
    if hs > as_:
        return f"{home} beat {away} {hs}-{as_}"
    if hs < as_:
        return f"{away} beat {home} {as_}-{hs}"
    return f"{home} and {away} drew {hs}-{as_}"


def listing(items):
    return ", ".join(items[:-1]) + " and " + items[-1]


chosen = {}
for n, (teams, count, points, export, idle, required) in CASES.items():
    rng = random.Random(int(n) * 101)
    while True:
        matches = season(rng, teams, count, idle)
        right = table(teams, matches, points)
        if all(table(teams, matches, points, m) != right for m in required):
            chosen[n] = matches
            break

PROMPTS = {
    "001": lambda m: ("Can you work out the table for our five-a-side league? Teams are Athletic, Borough, Celtic, Dynamo, Eagles "
                      f"and Falcons. Results so far: {listing([said(*x) for x in m])}. Usual 3 points for a win, 1 for a draw."),
    "002": lambda m: ("I run the Sunday league and the website's standings page is broken, so I exported the results from the app "
                      "(attached). Can you give me the current table? 3 for a win, 1 for a draw. St. Jude's joined late and "
                      "haven't played yet, but they still go in the table."),
    "003": lambda m: ("Kids' league table please! We give 2 points for a win and 1 for a draw, nothing for a loss. Teams: Bluebirds, "
                      f"Comets, Hornets, Lions, Tigers. Results: {listing([said(*x) for x in m])}."),
    "004": lambda m: ("Attached is the results export for the county under-14 division. Before I post the standings, can you "
                      "work them out? Win 3, draw 1, loss 0."),
    "005": lambda m: ("Our futsal league gives 3 points for a win, 2 for a draw and 1 for a loss (you get a point just for turning "
                      "up). Teams are Cobras, Jets, Orcas, Pumas, Vipers and Wolves, and the results are "
                      f"{listing([said(*x) for x in m])}. What's the table?"),
}
VERIFIER = '''"""Use case {n} of zl166-league-tiebreak-auditor: the league's results{where}, {win}/{draw}/{loss} points."""

from league import check_table, expected_lines

TEAMS = {teams!r}
POINTS = ({win}, {draw}, {loss})
{matches_line}
EXPECTED = expected_lines("{n}", TEAMS, MATCHES, POINTS)


def check(run):
    return check_table(run, "{n}", TEAMS, MATCHES, POINTS)
'''
for old in (OUT / "use-cases").glob("files/*"):
    shutil.rmtree(old)
for n, (teams, count, points, export, idle, required) in CASES.items():
    matches = chosen[n]
    spec = {"prompt": PROMPTS[n](matches), "verifier": f"verifiers/verifier_{n}.py"}
    if export:
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["Date", "Home", "Home Score", "Away Score", "Away"])
        for index, (home, away, hs, as_) in enumerate(matches):  # one match a Sunday from September 6, 2026
            writer.writerow([(date(2026, 9, 6) + timedelta(weeks=index)).isoformat(), home, hs, as_, away])
        folder = OUT / "use-cases/files" / n
        folder.mkdir(parents=True)
        (folder / "results.csv").write_text(out.getvalue(), encoding="utf-8")
        spec["files"] = {"results.csv": f"use-cases/files/{n}/results.csv"}
        line = "MATCHES = None  # read from the attached export"
    else:
        line = f"MATCHES = {[list(m) for m in matches]!r}"
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, where=" (the attached export)" if export else " in the message", teams=teams, win=points[0], draw=points[1],
        loss=points[2], matches_line=line), encoding="utf-8")

sys.path.insert(0, str(OUT / "verifiers"))
league = importlib.import_module("league")
for n, (teams, count, points, export, idle, required) in CASES.items():
    want = league.expected_lines(n, teams, None if export else [list(m) for m in chosen[n]], points)
    assert table(teams, chosen[n], points) == want, n
    print(n, want[:3], "...")
print("the independent table agrees with the student's standings on every case")
for mistake in MISTAKES:
    hits = [n for n, c in CASES.items() if table(c[0], chosen[n], c[2], mistake) != table(c[0], chosen[n], c[2])]
    print(f"{mistake:16} caught by {', '.join(hits) or 'NONE'}")
    assert hits, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
