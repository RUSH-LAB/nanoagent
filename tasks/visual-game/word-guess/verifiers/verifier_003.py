"""Use case 003 of word-guess: the game the message gives, hidden word creep."""

from referee import check_game, expected_lines

ANSWER = "creep"
GUESSES = ['eight', 'geese', 'crepe', 'sweep', 'creed', 'cheep', 'creep']
EXPECTED = expected_lines("003", ANSWER, GUESSES)


def check(run):
    return check_game(run, "003", ANSWER, GUESSES)
