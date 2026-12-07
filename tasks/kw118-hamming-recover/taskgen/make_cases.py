"""Writes kw118-hamming-recover's five cases and checks that every plausible mistake changes some case's answer.

    python3 make_cases.py <the task's folder>
"""
import importlib
import json
import random
import shutil
import sys
from pathlib import Path

TASK = Path(sys.argv[1])
sys.path[:0] = [str(TASK / "verifiers")]
from hamming import answer, expected  # noqa: E402

rng = random.Random(118)


def encode(data):
    d3, d5, d6, d7 = (int(b) for b in data)
    return "".join(str(b) for b in [d3 ^ d5 ^ d7, d3 ^ d6 ^ d7, d3, d5 ^ d6 ^ d7, d5, d6, d7])


def received(flips):
    """One word per flip position (0: none), each a random codeword with that bit flipped."""
    words = []
    for flip in flips:
        word = list(encode(f"{rng.randrange(16):04b}"))
        if flip:
            word[flip - 1] = "1" if word[flip - 1] == "0" else "0"
        words.append("".join(word))
    return words


# (case, flip positions, files writer or None, prompt)
CASES = [
    ("001", [3, 0, 6, 1], None,
     "Homework check: we use Hamming(7,4) with the bits numbered 1 to 7 from the left, parity in positions 1, 2 and 4 and data in 3, 5, 6 and 7. The received words are {words}. For each one, which bit was flipped, if any, and what are the four data bits?"),
    ("002", [0, 5, 2, 7, 4, 0], "rx_log.txt",
     "Our radio link sends Hamming(7,4) words and I logged what came in, one word per line (attached). Can you correct each word and tell me the data that was actually sent, plus which bit got hit?"),
    ("003", [7, 7, 1, 3, 0, 6, 2, 5], "packets.csv",
     "Got a packet export from the sensor board (attached), one Hamming(7,4) word per packet in the bits column. Assume at most one flipped bit per packet. Please decode them in order and say which position was corrupted in each."),
    ("004", [4, 2, 1, 0], None,
     "Quick one, I keep getting a different answer from my decoder. Received Hamming(7,4) words {words}, at most one error each. Which bit flipped in each, and what's the data nibble?"),
    ("005", [6, 3, 0, 4, 5, 1, 7, 2, 0, 3], "frames.txt",
     "Attached are the Hamming(7,4) frames our UART test captured, with a timestamp before each frame. Decode every frame, fixing a single-bit error where there is one, and tell me the data and the flipped position for each."),
]

for case, flips, name, prompt in CASES:
    words = received(flips)
    assert [p for p in expected(words)[0]] == flips, (case, words)
    folder = TASK / "use-cases/files" / case
    shutil.rmtree(folder, ignore_errors=True)
    files = {}
    if name:
        folder.mkdir(parents=True)
        if name == "packets.csv":
            text = "packet,bits\n" + "".join(f"{k},{w}\n" for k, w in enumerate(words, 1))
        elif name == "frames.txt":
            text = "".join(f"12:04:{10 + 3 * k:02d}.{rng.randrange(1000):03d} {w}\n" for k, w in enumerate(words))
        else:
            text = "".join(f"{w}\n" for w in words)
        (folder / name).write_text(text, encoding="utf-8")
        files = {name: f"use-cases/files/{case}/{name}"}
    else:
        prompt = prompt.format(words=", ".join(words[:-1]) + " and " + words[-1])
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", **({"files": files} if files else {})}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of kw118-hamming-recover: flips at {flips}."""

from hamming import answer, check_answer

WORDS = {words!r}
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
''', encoding="utf-8")
    print(case, answer(words))


def mistaken(words, mistake):
    lines = []
    for word in words:
        bits = [int(b) for b in (word[::-1] if mistake == "numbered from the right" else word)]
        s = (bits[0] ^ bits[2] ^ bits[4] ^ bits[6]) + 2 * (bits[1] ^ bits[2] ^ bits[5] ^ bits[6]) + 4 * (bits[3] ^ bits[4] ^ bits[5] ^ bits[6])
        if s:
            bits[s - 1] ^= 1
        if mistake == "numbered from the right":
            bits = bits[::-1]
            s = 8 - s if s else 0
        data = [bits[i] for i in ((0, 1, 2, 3) if mistake == "data in the first four bits" else (2, 4, 5, 6))]
        if mistake == "data reversed":
            data = data[::-1]
        if mistake == "no correction":
            data = [int(word[i]) for i in (2, 4, 5, 6)]
        lines.append(f"{word} {s} {''.join(map(str, data))}")
    return lines


for mistake in ("numbered from the right", "data in the first four bits", "data reversed", "no correction", "none"):
    verifiers = [importlib.import_module(f"verifier_{case}") for case, *_ in CASES]
    changed = [v.__name__[-3:] for v in verifiers if mistaken(v.WORDS, mistake) != v.EXPECTED]
    print(f"{mistake}: changes cases {changed}")
    assert bool(changed) == (mistake != "none"), mistake
for cache in (TASK / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
