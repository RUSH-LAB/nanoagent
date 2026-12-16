"""The table from the student's compute_standings, over the results the message gives or the league app's attached export
(results.csv: Date, Home, Home Score, Away Score, Away), written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from contract import Match, StandingsInput
from standings import compute_standings

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def read_export(case):
    with open(CASES / case / "results.csv", newline="", encoding="utf-8") as handle:
        return [[row["Home"], row["Away"], int(row["Home Score"]), int(row["Away Score"])] for row in csv.DictReader(handle)]


def expected_lines(case, teams, matches, points):
    """``matches`` as [home, away, home goals, away goals], or None to read the case's export."""
    rows = read_export(case) if matches is None else matches
    value = StandingsInput(teams, [Match(*row) for row in rows], *points)
    return [f"{s.rank}. {s.team}: played {s.played}, points {s.points}, for {s.goals_for}, against {s.goals_against}, "
            f"difference {s.goal_difference}" for s in compute_standings(value, None).standings]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_table(run, case, teams, matches, points):
    expected, got = expected_lines(case, teams, matches, points), answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for number, want in enumerate(expected):
        given = got[number] if number < len(got) else None
        if given != want:
            return {"correct": False, "reason": f"answer line {number + 1} is {given!r}, expected {want!r}"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"extra answer lines {got[len(expected):]}"}
    return {"correct": True, "reason": "the table is right, in order"}
