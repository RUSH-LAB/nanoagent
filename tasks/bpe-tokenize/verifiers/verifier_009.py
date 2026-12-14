"""Use case 009 of bpe-tokenize: hyphenated compounds, multiple spaces, and unseen uppercase letter."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/009/tokenizer.json"
TEXT = "pre-trained   Pre-trained fine-tuning tuned"
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
