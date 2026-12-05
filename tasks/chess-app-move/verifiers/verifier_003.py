"""Use case 003 of chess-app-move: the move SKILL.md's rules choose in the case's starting session, played by clicks."""

from move import check_move, expected_answer, right_workspace as right_workspace

EXPECTED = expected_answer("003")


def check(run):
    return check_move(run, "003", EXPECTED)
