"""Use case 008 of bpe-tokenize: greedy-longest-match trap where vocab holds unreachable whole-word entries."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/008/tokenizer.json"
TEXT = "restate restated statement state states"
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
