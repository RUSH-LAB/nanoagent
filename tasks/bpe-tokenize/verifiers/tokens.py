"""What every bpe-tokenize verifier checks: the final reply's last <answer> block holds one "token id" line per token
of the text, in order, as SKILL.md states. The tokens come from the student's encoder (bpe.py, a copy of
submissions/bpe-tokenize/src/plugin/bpe.py) with the merge rules, vocabulary and unknown token of the case's
tokenizer.json."""

import json
import re
from pathlib import Path

from bpe import encode_word, word_symbols, words

CASES = Path(__file__).resolve().parent.parent / "use-cases"


def tokenize(tokenizer_json, text):
    """The text's (token, id) pairs under the BPE model of a Hugging Face tokenizer.json."""
    model = json.loads(Path(tokenizer_json).read_text(encoding="utf-8"))["model"]
    ranks = {tuple(merge.split(" ") if isinstance(merge, str) else merge): rank for rank, merge in enumerate(model["merges"], 1)}
    vocab, unk = model["vocab"], model["unk_token"]
    pairs = []
    for word in words(text):
        for symbol in encode_word(word_symbols(word), ranks):
            token = symbol if symbol in vocab else unk
            pairs.append((token, vocab[token]))
    return pairs


def answer(tokenizer_json, text):
    """EXPECTED: one "token id" line per token."""
    return [f"{token} {token_id}" for token, token_id in tokenize(tokenizer_json, text)]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, tokenizer_json, text):
    """Whether the answer's lines are exactly the text's tokens and ids, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(tokenizer_json, text)
    got = [" ".join(line.split()) for line in lines]
    for number, (have, need) in enumerate(zip(got, want), 1):
        if have != need:
            return {"correct": False, "reason": f"token {number} is {have!r}, not {need!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} tokens, not {len(want)}: {want!r}"}
    return {"correct": True, "reason": f"all {len(want)} tokens and ids are right"}
