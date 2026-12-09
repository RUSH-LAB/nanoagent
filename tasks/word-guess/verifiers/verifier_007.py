"""Use case 007 of word-guess: a support ticket's guesses for a puzzle whose answer is not in the allowed-word list,
so typing it is invalid and the game runs out of attempts."""

import csv
import re

from referee import CASES, check_game, expected_lines

TICKET = (CASES / "007/ticket-58213.txt").read_text(encoding="utf-8")
PUZZLE = int(re.search(r"today's puzzle \(#(\d+)\)", TICKET).group(1))
with open(CASES / "007/puzzles.csv", encoding="utf-8", newline="") as file:
    [ANSWER] = [row["answer"] for row in csv.DictReader(file) if int(row["puzzle"]) == PUZZLE]
# The guesses: the indented lines the player pasted from their history screen.
GUESSES = [line.strip() for line in TICKET.splitlines() if line.startswith("  ") and line.strip()]
EXPECTED = expected_lines("007", ANSWER, GUESSES)


def check(run):
    return check_game(run, "007", ANSWER, GUESSES)
