"""Use case 001 of minesweeper-verifier: the bot's log as JSON; a win, with clicks a flood had already opened."""

from replay import check_answer, expected, read_json

MINES, OPENING, ORDER = read_json("001", "bot_run_017.json")
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
