"""Encodes each case's message with its key using the task's cipher code, writes the use cases (and case 004's
notebook page), and prints each case's ciphertext for its verifier.

python3 gen.py <task folder>
"""

import json
import random
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from cipher import LOWER, affine_mapping, encode, progressive_shifts, vigenere_shifts  # noqa: E402
from crack import method  # noqa: E402

rng = random.Random(7)
while True:
    quote_key = "".join(rng.sample(LOWER, 26))
    if all(a != b for a, b in zip(LOWER, quote_key)) and method(quote_key, []) == "substitution":
        break

CASES = {
    "001": (
        quote_key,
        [],
        "I WENT TO THE WOODS BECAUSE I WISHED TO LIVE DELIBERATELY, TO FRONT ONLY THE ESSENTIAL FACTS OF LIFE, AND"
        " SEE IF I COULD NOT LEARN WHAT IT HAD TO TEACH. - HENRY DAVID THOREAU",
        "Today's cryptoquote in the paper has me beat. Can you crack it?\n\n{}",
    ),
    "002": (
        "",
        vigenere_shifts("cedar"),
        "Well done! The cache is at N 29 43.170 W 095 23.512, inside a hollow log behind the third bench from the"
        " gate. Bring your own pen, the log sheet is tiny.",
        "I'm stuck on a mystery geocache. The cache page has nothing but this block of text and says the final"
        " coordinates are hidden in it:\n\n{}\n\nWhat does it say?",
    ),
    "003": (
        affine_mapping(7, 3),
        [],
        "Take the first letter of every answer in the second round, read them in clockwise order starting from the"
        " owl, and you will find the name of the person who stole the trophy.",
        "Our puzzle hunt team is stuck on the last clue of round three, everything else is solved. It's this:\n\n{}"
        "\n\nAny idea how it's encoded and what it says?",
    ),
    "004": (
        "",
        progressive_shifts(3, 2),
        "Met Ruth at the dance hall on Saturday. She laughed at all my terrible jokes and let me walk her home. I"
        " think I will marry that girl one day.",
        "Going through my grandfather's things I found a notebook with one page written in some kind of code. I typed"
        " it up exactly as it's written, it's in notebook_page.txt. Can you figure out what it says?",
    ),
    "005": (
        LOWER[::-1],
        [],
        "Meet me at the bike shed after lunch and bring the comic you promised.",
        "my friend texted me this and says I'll never figure it out lol\n\n{}",
    ),
}
# No case is degenerate: each overlap the skill settles (affine or atbash called substitution, atbash called affine,
# a progressive shift called vigenere) changes some case's method line.
methods = {method(mapping, shifts) for mapping, shifts, _, _ in CASES.values()}
assert methods == {"substitution", "vigenere", "affine", "progressive_shift", "atbash"}, methods
for case, (mapping, shifts, plaintext, prompt) in CASES.items():
    ciphertext = encode(plaintext, mapping, shifts)
    entry = {"prompt": prompt.format(ciphertext), "verifier": f"verifiers/verifier_{case}.py"}
    if case == "004":
        (task / "use-cases/files/004/notebook_page.txt").write_text(ciphertext + "\n")
        entry["files"] = {"notebook_page.txt": "use-cases/files/004/notebook_page.txt"}
    (task / f"use-cases/{case}.json").write_text(json.dumps(entry, indent=2) + "\n")
    print(case, method(mapping, shifts), repr(mapping), shifts, repr(ciphertext))
