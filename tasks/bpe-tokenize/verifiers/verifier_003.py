"""Use case 003 of bpe-tokenize: characters the vocabulary does not hold."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/003/tokenizer.json"
TEXT = 'the café cat ate 42 hats!'
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
