"""The box score as the student's rules take it (a CSV or JSON export; for a CSV, the teams and final score from the
message), each claim's label and number from rules.evaluate, written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from rules import evaluate

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
STATS = ("minutes", "points", "rebounds", "assists")


def read_box(case, name, game):
    path = CASES / case / name
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    with open(path, newline="", encoding="utf-8") as handle:
        players = [{"player": row["player"], "team": row["team"], **{stat: int(row[stat]) for stat in STATS}}
                   for row in csv.DictReader(handle)]
    return {**game, "players": players}


def line(number, label, observed):
    return f"Claim {number}: not found" if label == "not_found" else f"Claim {number}: {label} ({observed})"


def expected_lines(case, name, game, claims):
    box_score = read_box(case, name, game)
    return [line(number, *evaluate(box_score, claim)) for number, claim in enumerate(claims, 1)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [text.strip() for text in found[-1].splitlines() if text.strip()] if found else None


def check_claims(run, case, name, game, claims):
    expected, got = expected_lines(case, name, game, claims), answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for number, want in enumerate(expected):
        given = got[number] if number < len(got) else None
        if given != want:
            return {"correct": False, "reason": f"answer line {number + 1} is {given!r}, expected {want!r}"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"extra answer lines {got[len(expected):]}"}
    return {"correct": True, "reason": "every claim's label and number are right"}
