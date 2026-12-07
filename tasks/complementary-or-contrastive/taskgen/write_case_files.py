"""Writes complementary-or-contrastive's use-case JSON files and verifiers. Run from the worktree after gen.py has
written the problem-set files."""

import json
import subprocess
import sys
from pathlib import Path

TASK = Path.cwd() / "tasks/complementary-or-contrastive"
lines = subprocess.run([sys.executable, str(Path(__file__).with_name("gen.py")), "inline"], capture_output=True, text=True, check=True).stdout.splitlines()
inline = {lines[i]: (lines[i + 1], lines[i + 2]) for i in (0, 3)}

CASES = {
    "001": (
        "Can you help me with this phonology problem? It's about ʃ and s in a made-up language: I have to say whether "
        "they're contrastive or in complementary distribution, and if they're complementary, fill in the missing sound "
        f"in some extra words. The words are {inline['lang-07'][0]}. The words with a gap to fill are {inline['lang-07'][1]}.",
        None,
        "ʃ",
        "s",
    ),
    "002": (
        "I'm stuck on problem 3 of my phonology problem set, it's in the attached file. Can you work through it with me "
        "and give me the answers?",
        ("LING 210 PS4 problem 3.txt", None),
        "r",
        "d",
    ),
    "003": (
        "here's my phonology homework. what's the answer?",
        ("phonology_hw6.txt", None),
        "s",
        "ʃ",
    ),
    "004": (
        f"e and i in this data, contrastive or complementary? If complementary, fill in the gaps. Data: {inline['lang-10'][0]}. "
        f"Gaps: {inline['lang-10'][1]}.",
        None,
        "e",
        "i",
    ),
    "005": (
        "I already did problem 1 on this problem set, but I can't figure out problem 2. Can you solve problem 2 for me?",
        ("ps5.txt", "Problem 2: Marequi"),
        "s",
        "h",
    ),
}

for case, (prompt, source, a, b) in CASES.items():
    data = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    if source:
        data["files"] = {source[0]: f"use-cases/files/{case}/{source[0]}"}
        words = f'phonology.from_problem_set(phonology.CASES / "files/{case}/{source[0]}"' + (f', "{source[1]}")' if source[1] else ")")
        doc = f"the problem set {source[0]}" + (f", {source[1]}" if source[1] else "")
    else:
        words = f'phonology.from_prompt("{case}")'
        doc = "the words pasted into the message"
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of complementary-or-contrastive: {a} and {b}, from {doc}."""

import phonology

WORDS = {words}
EXPECTED, PAIRS = phonology.solve(*WORDS, "{a}", "{b}")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
''',
        encoding="utf-8",
    )
