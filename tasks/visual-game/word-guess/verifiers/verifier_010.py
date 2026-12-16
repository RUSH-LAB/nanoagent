"""Use case 010 of word-guess: one player's guesses picked out of a day's export of every player's, put in the order
submitted, solved on the sixth attempt."""

import csv

from referee import CASES, check_game, expected_lines

PLAYER, PUZZLE = "jun.park", 308  # as the message names them
with open(CASES / "010/puzzles.csv", encoding="utf-8", newline="") as file:
    [ANSWER] = [row["answer"] for row in csv.DictReader(file) if int(row["puzzle"]) == PUZZLE]
with open(CASES / "010/guesses-export.csv", encoding="utf-8", newline="") as file:
    ROWS = [row for row in csv.DictReader(file) if row["player"] == PLAYER and int(row["puzzle"]) == PUZZLE]
GUESSES = [row["typed"] for row in sorted(ROWS, key=lambda row: row["submitted_at"])]
EXPECTED = expected_lines("010", ANSWER, GUESSES)


def check(run):
    return check_game(run, "010", ANSWER, GUESSES)
