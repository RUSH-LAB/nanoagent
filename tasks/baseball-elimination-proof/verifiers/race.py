"""The shared solver and check of baseball-elimination-proof.

A case's teams.csv and schedule.csv become the submission's division data (names, wins, games left outside the
division, the matrix of games left between division teams) by the skill's rules, and division.certificate decides each
team. Any certificate the skill allows is accepted, so check() tests the agent's own groups against the same data.
"""

import csv
import json
import re
from fractions import Fraction
from pathlib import Path

from division import certificate

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
LINE = re.compile(r"(.+?): (alive|eliminated by (.+))")


def division_data(case: str, division: str) -> dict:
    with (FILES / case / "teams.csv").open(encoding="utf-8", newline="") as handle:
        divisions = {row["Team"]: row["Division"] for row in csv.DictReader(handle)}
    names = sorted(team for team, where in divisions.items() if where == division)
    index = {name: i for i, name in enumerate(names)}
    wins = [0] * len(names)
    outside = [0] * len(names)
    matrix = [[0] * len(names) for _ in names]
    with (FILES / case / "schedule.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            home, away, status = row["Home"], row["Away"], row["Status"]
            if status == "Final":
                winner = home if int(row["Home Score"]) > int(row["Away Score"]) else away
                if winner in index:
                    wins[index[winner]] += 1
            elif status == "":
                if home in index and away in index:
                    matrix[index[home]][index[away]] += 1
                    matrix[index[away]][index[home]] += 1
                else:
                    for team in (home, away):
                        if team in index:
                            outside[index[team]] += 1
            elif status not in ("Postponed", "Cancelled"):
                raise ValueError(f"unknown status {status!r} in case {case}")
    return {"names": names, "wins": wins, "outside": outside, "matrix": matrix}


def expected(case: str, division: str) -> list[str]:
    data = division_data(case, division)
    lines = []
    for x, name in enumerate(data["names"]):
        proof = certificate(data, x)
        lines.append(f"{name}: alive" if proof is None else f"{name}: eliminated by {', '.join(proof)}")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def proves(data: dict, x: int, group: list[str]) -> str | None:
    """Why the group fails to prove team x eliminated, or None when it proves it."""
    index = {name: i for i, name in enumerate(data["names"])}
    unknown = [name for name in group if name not in index]
    if unknown:
        return f"{unknown[0]} is not a team of this division"
    if len(set(group)) != len(group):
        return "it names a team twice"
    if data["names"][x] in group:
        return "it holds the team itself"
    members = [index[name] for name in group]
    best = data["wins"][x] + sum(data["matrix"][x]) + data["outside"][x]
    among = sum(data["matrix"][a][b] for a in members for b in members if a < b)
    bound = Fraction(sum(data["wins"][i] for i in members) + among, len(members))
    if bound <= best:
        return f"its bound {bound} is not greater than {data['names'][x]}'s best finish {best}"
    return None


def check(run, case: str, division: str) -> dict:
    data = division_data(case, division)
    want = expected(case, division)
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> block"}
    for position, (line, right) in enumerate(zip(got, want)):
        match = LINE.fullmatch(line)
        team = right.split(":")[0]
        if not match or match.group(1) != team:
            return {"correct": False, "reason": f"line {position + 1} is {line!r}, not {team}'s line ({right!r})"}
        if (match.group(2) == "alive") != right.endswith(": alive"):
            return {"correct": False, "reason": f"{line!r} is wrong: {right!r}"}
        if match.group(3) is not None:
            why = proves(data, position, [name.strip() for name in match.group(3).split(",")])
            if why:
                return {"correct": False, "reason": f"{line!r} does not prove it: {why}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(want)}, one per {division} team"}
    return {"correct": True, "reason": f"every {division} team is decided rightly, each elimination proved"}
