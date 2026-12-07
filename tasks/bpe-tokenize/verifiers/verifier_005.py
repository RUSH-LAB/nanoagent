"""Use case 005 of bpe-tokenize: upper case the vocabulary does not hold, and whole words that become one token."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/005/tokenizer.json"
TEXT = 'The THE the theme thee'
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
