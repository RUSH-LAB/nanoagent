"""Use case 002 of bpe-tokenize: runs of one letter, where a pair overlaps itself."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/002/tokenizer.json"
TEXT = 'aaaaa banana aa aaa'
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
