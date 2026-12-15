"""Use case 007 of minesweeper-verifier: the third of five games in a bot's overnight log, one JSON object a line;
a loss on the first planned click, after a large opening flood."""

import json

from replay import CASES, check_answer, expected

LINES = (CASES / "007/overnight_games.jsonl").read_text(encoding="utf-8").splitlines()
(GAME,) = [game for game in map(json.loads, filter(str.strip, LINES)) if game["game"] == 3]
MINES = {tuple(cell) for cell in GAME["mines"]}
OPENING = tuple(GAME["first_click"])
EXPECTED = expected(MINES, OPENING, GAME["click_order"])


def check(run):
    return check_answer(run, EXPECTED)
