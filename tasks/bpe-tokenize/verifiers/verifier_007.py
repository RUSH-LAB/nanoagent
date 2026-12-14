"""Use case 007 of bpe-tokenize: repeated-letter non-overlapping cascade."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/007/tokenizer.json"
TEXT = "assessing ssssss sassiness assess"
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
