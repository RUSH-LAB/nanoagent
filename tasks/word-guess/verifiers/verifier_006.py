"""Use case 006 of word-guess: the app's event log of one session, its guesses among other events, and the hidden
word looked up in the puzzle schedule by the puzzle the session loaded."""

import csv
import json

from referee import CASES, check_game, expected_lines

EVENTS = [json.loads(line) for line in (CASES / "006/session-events.jsonl").read_text(encoding="utf-8").splitlines()]
[PUZZLE] = [event["props"]["puzzle"] for event in EVENTS if event["event"] == "puzzle_loaded"]
with open(CASES / "006/puzzles.csv", encoding="utf-8", newline="") as file:
    [ANSWER] = [row["answer"] for row in csv.DictReader(file) if int(row["puzzle"]) == PUZZLE]
GUESSES = [event["props"]["text"] for event in EVENTS if event["event"] == "guess_submitted"]
EXPECTED = expected_lines("006", ANSWER, GUESSES)


def check(run):
    return check_game(run, "006", ANSWER, GUESSES)
