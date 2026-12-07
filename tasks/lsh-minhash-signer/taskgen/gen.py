"""Writes lsh-minhash-signer's cases (shingles.json, use case, verifier) and checks that every plausible misreading
of the scheme changes some case's answer. Run from the repo root."""

import hashlib
import json
import random
import sys
from pathlib import Path

TASK = Path("tasks/lsh-minhash-signer")
sys.path.insert(0, str(TASK / "verifiers"))
from signer import PRIME, answer  # noqa: E402


def word_shingles(text, k=3):
    words = text.split()
    return [" ".join(words[i:i + k]) for i in range(len(words) - k + 1)]


rng = random.Random(13)
VOCAB = "the a of to and in shipment order customer invoice refund delayed warehouse carrier label tracking".split()
LONG = " ".join(rng.choice(VOCAB) for _ in range(240))
# case: (shingles as the pipeline dumped them, hashes, seed)
CASES = {
    "001": (word_shingles("the order was delayed at the warehouse and the order was then shipped by the carrier and "
                          "the order was delivered"), 4, 42),
    "002": (word_shingles("le café de la gare a fermé ses portes après quarante ans à Montréal") + ["東京 の 天気", "über die Brücke"],
            6, 2024),
    "003": (["The quick brown", "the quick brown", "quick brown fox", "quick brown fox ", "brown fox jumps",
             "Brown fox jumps"], 3, 7),
    "004": (["lorem ipsum dolor"] * 5, 5, 0),
    "005": (word_shingles(LONG), 8, 13),
}
PROMPTS = {
    "001": "Our Spark dedup job and the Python reference disagree on doc 4812. I dumped its shingles to shingles.json. "
           "Can you compute what its MinHash signature should be? 4 hashes, seed 42.",
    "002": "Need the reference MinHash signature for the shingles in shingles.json (French doc with a couple of stray "
           "shingles from another page). We run 6 hash functions with seed 2024.",
    "003": "I'm digging into why two near-duplicate docs don't collide. Here's the first one's shingles, 3 hash functions, seed 7. What's "
           "the signature and how many distinct shingles does it have?",
    "004": "Weird edge case: a doc that's the same phrase repeated (shingles.json). What signature should it get with "
           "5 hashes and seed 0?",
    "005": "Can you compute the MinHash signature for the shingles in shingles.json? Production config: 8 hashes, seed 13.",
}
VERIFIER = '''"""Use case {case} of lsh-minhash-signer: the MinHash signature of its shingles.json with {hashes} hash functions and
seed {seed}."""

from signer import answer, check_answer

EXPECTED = answer("{case}", {hashes}, {seed})


def check(run):
    return check_answer(run, EXPECTED)
'''


def misread(name, shingles, hashes, seed):
    def code(text, little=False):
        digest = hashlib.sha256(text.encode("utf-8")).digest()[:8]
        return int.from_bytes(digest, "little" if little else "big")
    little = name == "little endian"
    if name == "shingles normalized":
        shingles = [s.strip().lower() for s in shingles]
    codes = {code(s, little) % PRIME for s in shingles}
    lines = [f"Distinct shingles: {len(shingles) if name == 'duplicates counted' else len(set(shingles))}"]
    for index in range(hashes):
        i = index + 1 if name == "1-based index" else index
        a = code(f"a:{seed}:{i}", little) % (PRIME - 1) + 1 if name != "a mod p" else code(f"a:{seed}:{i}") % PRIME
        b = code(f"b:{seed}:{i}", little) % PRIME
        lines.append(f"h{index}: {min((a * x + b) % PRIME for x in codes)}")
    return lines


MISTAKES = ["little endian", "shingles normalized", "duplicates counted", "1-based index", "a mod p"]
caught = {m: [] for m in MISTAKES}
for case, (shingles, hashes, seed) in CASES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "shingles.json").write_text(json.dumps(shingles, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
            "files": {"shingles.json": f"use-cases/files/{case}/shingles.json"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, hashes=hashes, seed=seed),
                                                            encoding="utf-8")
    right = answer(case, hashes, seed)
    print(case, len(shingles), right[0])
    for m in MISTAKES:
        if misread(m, shingles, hashes, seed) != right:
            caught[m].append(case)
print(caught)
