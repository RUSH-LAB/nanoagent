"""A case's answer from its message and the key it was encoded with, using the student's cipher code (cipher.py),
and the check of a run's answer.

A key is a 26-letter mapping (each plaintext letter's code letter, in alphabet order) or a list of shifts that
repeats, the n-th letter moved forward by shifts[n % len(shifts)], non-letters skipped.
"""

import json
import re
from pathlib import Path

from cipher import LOWER, affine_mapping, encode, pattern_shift, substitute_text

CASES = Path(__file__).resolve().parent.parent / "use-cases"


def method(mapping, shifts):
    """The skill's name for the key: the most specific method that produces it."""
    if mapping:
        offsets = {(LOWER.index(code) - n) % 26 for n, code in enumerate(mapping)}
        if len(offsets) == 1:
            return "caesar"
        if mapping == LOWER[::-1]:
            return "atbash"
        affine = [affine_mapping(a, b) for a in range(1, 26, 2) if a != 13 for b in range(26)]
        return "affine" if mapping in affine else "substitution"
    if len(set(shifts)) == 1:
        return "caesar"
    steps = {(shifts[(n + 1) % len(shifts)] - shifts[n]) % 26 for n in range(len(shifts))}
    return "progressive_shift" if len(shifts) == 26 and len(steps) == 1 else "vigenere"


def solve(ciphertext, mapping="", shifts=()):
    """The skill's answer lines: the method, then the message decoded, which must encode back to ``ciphertext``."""
    if mapping:
        plaintext = substitute_text(ciphertext, "".join(LOWER[mapping.index(letter)] for letter in LOWER))
    else:
        plaintext = pattern_shift(ciphertext, [(-shift) % 26 for shift in shifts])
    if encode(plaintext, mapping, list(shifts)) != ciphertext:
        raise ValueError("the key does not encode the decoded message back to the ciphertext")
    return [f"Method: {method(mapping, shifts)}", plaintext]


def told(case, ciphertext):
    """``ciphertext``, after checking that case ``case``'s prompt gives it."""
    if ciphertext not in json.loads((CASES / f"{case}.json").read_text(encoding="utf-8"))["prompt"]:
        raise ValueError(f"case {case}'s prompt does not give this message")
    return ciphertext


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    if len(lines) != 2:
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not 2 (the method, then the message)"}
    if re.sub(r"\s+", " ", lines[0]) != expected[0]:
        return {"correct": False, "reason": f"got {lines[0]!r}, expected {expected[0]!r}"}
    got, want = lines[1].split(" "), expected[1].split(" ")
    for n, (word, right) in enumerate(zip(got, want), 1):
        if word != right:
            return {"correct": False, "reason": f"word {n} of the message is {word!r}, expected {right!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the message has {len(got)} words, expected {len(want)}"}
    return {"correct": True, "reason": "the method and the message are right"}
