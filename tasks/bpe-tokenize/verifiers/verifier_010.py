"""Use case 010 of bpe-tokenize: larger 43-merge systems vocabulary with unseen letters in a hyphenated word."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/010/tokenizer.json"
TEXT = "caching zero-copy hashed sketches speeds retrieval across clusters"
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
