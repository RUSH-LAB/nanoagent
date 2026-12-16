"""Use case 001 of word-guess: the game the message gives, hidden word plant."""

from referee import check_game, expected_lines

ANSWER = "plant"
GUESSES = ['alarm', 'xqzvy', 'plan', 'slant', 'giant', 'blank', 'plane', 'PLANT', 'plant']
EXPECTED = expected_lines("001", ANSWER, GUESSES)


def check(run):
    return check_game(run, "001", ANSWER, GUESSES)
