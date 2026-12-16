"""What every sportsbrief-standings verifier shares: the case's schedule.csv (every team's games, with scores once
played), the student's rules (src/plugin/rules.py: through, records, win_pct, order_key, games_behind, standings,
copied below with the teams taken from the schedule), and the reply's one line per team checked. A case whose dates
move with the run (all but 002) passes the run's date, and its schedule is read as the run gives it (rundate.render)."""

import csv
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
PCT = Decimal("0.001")


def through(games, through_date):
    return [game for game in games if game["date"] <= through_date]


def records(games, teams):
    tally = {team: {"team": team, "wins": 0, "losses": 0, "points_for": 0, "points_against": 0} for team in teams}
    for game in games:
        home, away = tally[game["home"]], tally[game["away"]]
        home["points_for"] += game["home_score"]
        home["points_against"] += game["away_score"]
        away["points_for"] += game["away_score"]
        away["points_against"] += game["home_score"]
        winner, loser = (home, away) if game["home_score"] > game["away_score"] else (away, home)
        winner["wins"] += 1
        loser["losses"] += 1
    return [tally[team] for team in teams]


def fraction_won(record):
    played = record["wins"] + record["losses"]
    return Fraction(record["wins"], played) if played else Fraction(0)


def win_pct(record):
    fraction = fraction_won(record)
    exact = Decimal(fraction.numerator) / Decimal(fraction.denominator)
    return exact.quantize(PCT, rounding=ROUND_HALF_UP)


def point_diff(record):
    return record["points_for"] - record["points_against"]


def order_key(record):
    return (-fraction_won(record), -point_diff(record), record["team"])


def games_behind(leader, record):
    return ((leader["wins"] - record["wins"]) + (record["losses"] - leader["losses"])) / 2


def schedule(case, today=None):
    """(every team A to Z, the played games) of the case's schedule.csv; unplayed games have no scores."""
    text = (FILES / case / "schedule.csv").read_text(encoding="utf-8")
    if today:
        from rundate import render  # only a relative case's verifier has the module rundate

        text = render(text, today)
    rows = list(csv.DictReader(text.splitlines()))
    teams = sorted({row["Home"] for row in rows} | {row["Away"] for row in rows})
    games = [{"date": row["Date"], "home": row["Home"], "away": row["Away"], "home_score": int(row["Home score"]),
              "away_score": int(row["Away score"])} for row in rows if row["Home score"]]
    return teams, games


def answer(case, through_date, today=None):
    teams, games = schedule(case, today)
    ranked = sorted(records(through(games, through_date), teams), key=order_key)
    leader = ranked[0]
    return [f"{rank}. {r['team']}: {r['wins']}-{r['losses']}, {win_pct(r)}, GB {games_behind(leader, r):.1f}, "
            f"{f'{point_diff(r):+d}' if point_diff(r) else '0'}" for rank, r in enumerate(ranked, 1)]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "every team's line is right"}
