"""What every kw118-hamming-recover verifier checks: the final reply's last <answer> block holds one
"<received> <flipped position> <data bits>" line per received word, in order, as SKILL.md states. The decoding is the
student's (submissions/kw118-hamming-recover/verifier/oracle.py, expected)."""

import json
import re
from itertools import product
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def expected(codewords):
    """The student's oracle.expected, unchanged but for returning its lists instead of the contract's ComputeOutput:
    each word's flipped position (0 for none), corrected codeword and data bits d3 d5 d6 d7."""
    legal = []
    for d3, d5, d6, d7 in product(range(2), repeat=4):
        bits = [d3 ^ d5 ^ d7, d3 ^ d6 ^ d7, d3, d5 ^ d6 ^ d7, d5, d6, d7]
        legal.append(("".join(str(b) for b in bits), f"{d3}{d5}{d6}{d7}"))
    positions, corrected, payloads = [], [], []
    for word in codewords:
        for code, payload in legal:
            differences = [i for i in range(7) if word[i] != code[i]]
            if len(differences) <= 1:
                positions.append(differences[0] + 1 if differences else 0)
                corrected.append(code)
                payloads.append(payload)
                break
    return positions, corrected, payloads


def answer(codewords):
    """EXPECTED: one "<received> <position> <data bits>" line per word."""
    positions, _, payloads = expected(codewords)
    return [f"{word} {position} {payload}" for word, position, payload in zip(codewords, positions, payloads)]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, codewords):
    """Whether the answer's lines are exactly each word's decoding, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(codewords)
    got = [" ".join(line.split()) for line in lines]
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines for {len(want)} words: {got!r}"}
    for number, (line, right) in enumerate(zip(got, want), 1):
        if line != right:
            return {"correct": False, "reason": f"word {number}: {line!r}, not {right!r}"}
    return {"correct": True, "reason": f"the answer is exactly {want!r}"}
