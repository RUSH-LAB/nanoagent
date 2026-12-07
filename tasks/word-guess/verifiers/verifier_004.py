"""Use case 004 of word-guess: the game the message gives, hidden word hotel."""

from referee import check_game, expected_lines

ANSWER = "hotel"
GUESSES = ['llama', 'hello', 'hotel', 'crane']
EXPECTED = expected_lines("004", ANSWER, GUESSES)


def check(run):
    return check_game(run, "004", ANSWER, GUESSES)
