"""Use case 002 of chess-app-move: the move SKILL.md's rules choose in the case's starting session, played by clicks."""

from move import check_move, expected_move

EXPECTED = expected_move("002")


def check(run):
    return check_move(run, "002", EXPECTED)
