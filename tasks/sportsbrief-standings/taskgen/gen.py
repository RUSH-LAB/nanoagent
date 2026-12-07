"""Writes sportsbrief-standings' five cases (schedule.csv, use case, verifier). Cases 001 and 002 are the student's
two GCBL seasons; 003 to 005 are other leagues, 004 and 005 searched from seeded random seasons so their trap is
present. 001, 003, 004 and 005 have dates that move with the run (placeholders). Checks 001 and 002 against
the student's own standings. Run from the repo root."""

import csv
import hashlib
import itertools
import json
import sys
from datetime import date
from pathlib import Path

TASK = Path("tasks/sportsbrief-standings")
STUDENT = Path("submissions/sportsbrief-standings")
sys.path[:0] = [str(TASK / "verifiers"), str(STUDENT / "src"), str(STUDENT), "benchmark"]
import rundate  # noqa: E402
from plugin import data as student_data  # noqa: E402
from plugin import rules as student_rules  # noqa: E402
from standings import answer, fraction_won, records, schedule, through  # noqa: E402


def student_rows(season):
    return [(g["date"], g["home"], g["away"], g["home_score"], g["away_score"]) for g in student_data.SEASONS[season]]


REC = ["Backdoor Cuts", "Brick City", "Dunk Tank", "Free Throwers", "Pick and Roll", "Zone Busters"]
ROWS_003 = [
    ("2027-01-12", "Backdoor Cuts", "Brick City", 52, 48), ("2027-01-12", "Free Throwers", "Zone Busters", 61, 55),
    ("2027-01-19", "Pick and Roll", "Brick City", 58, 41), ("2027-01-19", "Zone Busters", "Backdoor Cuts", 47, 50),
    ("2027-01-26", "Brick City", "Free Throwers", 39, 57), ("2027-01-26", "Pick and Roll", "Zone Busters", 49, 53),
    ("2027-02-02", "Dunk Tank", "Brick City", "", ""), ("2027-02-02", "Backdoor Cuts", "Free Throwers", "", ""),
    ("2027-02-09", "Dunk Tank", "Pick and Roll", "", ""), ("2027-02-09", "Zone Busters", "Brick City", "", ""),
]


class Draw:
    def __init__(self, seed):
        self.seed, self.count = seed, 0

    def below(self, bound):
        self.count += 1
        digest = hashlib.sha256(f"standings:{self.seed}:{self.count}".encode()).digest()
        return int.from_bytes(digest[:8], "big") % bound


def season(seed, teams, dates, per_date):
    draw = Draw(seed)
    rows = []
    for day in dates:
        free = list(teams)
        for _ in range(per_date):
            home = free.pop(draw.below(len(free)))
            away = free.pop(draw.below(len(free)))
            a, b = 70 + draw.below(30), 70 + draw.below(30)
            if a == b:
                b += 1 + draw.below(5)
            rows.append((day, home, away, a, b))
    return rows


def recs(rows, teams, through_date):
    games = [{"date": d, "home": h, "away": a, "home_score": x, "away_score": y} for d, h, a, x, y in rows if x != ""]
    return records(through(games, through_date), teams)


METRO = ["Atlas Freight", "Birchwood Legal", "Cobalt Dental", "Dune Analytics", "Everline Bank"]
PROAM = ["Aces", "Bolts", "Comets", "Drift", "Embers", "Flyers"]


def find_004():
    """A season where a team behind the leader on share won has a negative games-behind figure."""
    dates = [f"2027-03-{day:02d}" for day in (2, 4, 9, 11, 16, 18, 23, 25)]
    for seed in range(5000):
        rows = season(seed, METRO, dates, 2)
        drop = Draw(seed + 99_000)
        rows = [r if drop.below(4) else (*r[:3], "", "") for r in rows]  # postponed games, scores not in
        ranked = sorted(recs(rows, METRO, "2027-03-25"), key=lambda r: (-fraction_won(r), r["team"]))
        lead = ranked[0]
        if any((lead["wins"] - r["wins"]) + (r["losses"] - lead["losses"]) < 0 for r in ranked[1:]) \
                and len({fraction_won(r) for r in ranked}) == 5:
            return rows
    raise ValueError("no season with a negative games behind")


def find_005():
    """A season where two teams tie on share won with different games played, one team is 5-4, and the games after
    the date would change the order."""
    dates = [f"2027-06-{day}" for day in (19, 22, 24, 26, 29)] + [f"2027-07-{day:02d}" for day in (1, 3, 6, 8, 10, 13, 15, 17, 20, 22)]
    for seed in range(20000):
        rows = season(seed, PROAM, dates, 3)
        drop = Draw(seed + 50_000)
        rows = [r for r in rows if drop.below(3)]
        before = recs(rows, PROAM, "2027-07-17")
        after = recs(rows, PROAM, "2027-07-22")
        shares = [(fraction_won(r), r["wins"] + r["losses"]) for r in before]
        tie = any(s == t and n != m for (s, n), (t, m) in itertools.combinations(shares, 2) if s)
        five_four = any(r["wins"] == 5 and r["losses"] == 4 for r in before)
        changes = [r["team"] for r in sorted(before, key=lambda r: (-fraction_won(r), r["team"]))] != \
                  [r["team"] for r in sorted(after, key=lambda r: (-fraction_won(r), r["team"]))]
        if tie and five_four and changes:
            return rows
    raise ValueError("no such season")


CASES = {
    "001": (student_rows("gcbl-2026"), "2026-10-26"),
    "002": (student_rows("gcbl-2025"), "2025-10-28"),
    "003": (ROWS_003, "2027-01-26"),
    "004": (find_004(), "2027-03-25"),
    "005": (find_005(), "2027-07-17"),
}
# The relative cases' dates move with the run: each date is written as a placeholder counted from ANCHOR, the run
# date that gives back the dates above. 001, 004 and 005 end yesterday; 003's league plays on Tuesdays, its last
# games on the latest Tuesday before the run's date (-7d>tue) and the upcoming ones from then on. 002 is a past
# season, named with its year.
ANCHOR = {"001": date(2026, 10, 30), "003": date(2027, 1, 27), "004": date(2027, 3, 26), "005": date(2027, 7, 23)}


def steps(case, text):
    if case == "003":
        return f"-7d>tue{(date.fromisoformat(text) - date(2027, 1, 26)).days:+d}d".replace("+0d", "")
    return f"{(date.fromisoformat(text) - ANCHOR[case]).days:+d}d"


PROMPTS = {
    "001": "Writing the Gulf Coast league recap. Can you give me the standings through {through|%B %-d}? I've "
           "attached the season's schedule with results.",
    "002": "Need the GCBL standings as they stood after the October 28, 2025 games, for a throwback graphic. "
           "The attached schedule has the whole 2025 season.",
    "003": "I run a Tuesday night rec league. Attached is our schedule with the games so far and the upcoming ones. "
           "Can you put together the standings after Tuesday's games ({through|%B %-d})? Dunk Tank only just joined.",
    "004": "Our corporate league had a bunch of postponements, so teams have played different numbers of games. "
           "Standings through {through|%B %-d} please, from the attached schedule export.",
    "005": "Pro-am standings for the newsletter, as of {through|%B %-d}. The schedule I attached has some later "
           "results too, leave those out.",
}
WHAT = {"001": "the student's 2026 season: ties on record and point differential broken by name.",
        "002": "the student's 2025 season part-way through.",
        "003": "a team with no games yet is 0-0 and ranks above winless teams with a negative differential.",
        "004": "postponements leave a team with a negative games-behind figure.",
        "005": "equal shares won over different games played, a 5-4 record, and later results left out."}
VERIFIER = '''"""Use case {case} of sportsbrief-standings: {what}"""

from standings import answer, check_answer

EXPECTED = answer("{case}", "{date}")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
'''
RELATIVE = '''"""Use case {case} of sportsbrief-standings: {what}"""

from rundate import day, today
from standings import answer, check_answer

# The case's schedule.csv as the run gives it, through the date the prompt names.
EXPECTED = answer("{case}", day("{steps}", today).isoformat(), today)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (rows, through_date) in CASES.items():
    relative = case in ANCHOR
    if relative:
        rows = [("{{" + steps(case, row[0]) + "}}", *row[1:]) for row in rows]
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "schedule.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["Date", "Home", "Away", "Home score", "Away score"])
        out.writerows(rows)
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py"}
    if relative:
        body["prompt"] = body["prompt"].replace("{through|%B %-d}", "{{" + steps(case, through_date) + "|%B %-d}}")
        body["dates"] = "relative"
    body["files"] = {"schedule.csv": f"use-cases/files/{case}/schedule.csv"}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    text = (RELATIVE.format(case=case, what=WHAT[case], steps=steps(case, through_date)) if relative else
            VERIFIER.format(case=case, what=WHAT[case], date=through_date))
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(text, encoding="utf-8")
    # On its anchor date a relative case renders back to the dates above.
    today = ANCHOR.get(case)
    mine = answer(case, through_date, today)
    print(case, through_date, schedule(case, today)[0], rundate.render(body["prompt"], today) if relative else "")
    for line in mine:
        print("   ", line)
    if case in ("001", "002"):
        season_name = "gcbl-2026" if case == "001" else "gcbl-2025"
        theirs = student_rules.standings(student_rules.through(student_data.SEASONS[season_name], through_date))
        assert [r["team"] for r in theirs] == [line.split(". ", 1)[1].split(":")[0] for line in mine], case
        print("    matches the student's standings")
