"""Use case 005 of word-guess: the game the message gives, hidden word sheep."""

from referee import check_game, expected_lines

ANSWER = "sheep"
GUESSES = ['steep', 'geese', 'shpee', 'Sleep', 'sweep', 'cheep', 'shelf', 'sheep', 'qq']
EXPECTED = expected_lines("005", ANSWER, GUESSES)


def check(run):
    return check_game(run, "005", ANSWER, GUESSES)
