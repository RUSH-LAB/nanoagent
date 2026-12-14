"""Use case 006 of bpe-tokenize: custom [UNK] token, string-format merges, unseen digits and punctuation."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/006/tokenizer.json"
TEXT = "playful replayed playback 2026!"
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
