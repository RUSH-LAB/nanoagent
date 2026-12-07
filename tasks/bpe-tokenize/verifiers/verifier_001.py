"""Use case 001 of bpe-tokenize: the textbook corpus, words seen and unseen in training."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/001/tokenizer.json"
TEXT = 'lowest newer wider low'
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
