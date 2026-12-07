"""Use case 004 of bpe-tokenize: a longer text under 40 rules, where taking the longest token or merging by position goes wrong."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/004/tokenizer.json"
TEXT = 'the merger of rarer tokens is lending common pieces to words'
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
