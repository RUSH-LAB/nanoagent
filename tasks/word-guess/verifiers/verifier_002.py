"""Use case 002 of word-guess: the game the message gives, hidden word crane."""

from referee import check_game, expected_lines

ANSWER = "crane"
GUESSES = ['Llama', 'TRACE', 'cRaNe', 'zzzzz', 'crane']
EXPECTED = expected_lines("002", ANSWER, GUESSES)


def check(run):
    return check_game(run, "002", ANSWER, GUESSES)
