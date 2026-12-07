"""Writes hidden-unicode-scan's five cases from the student's documents (src/plugin/cases.py), each saved as the
file a person would attach, and checks that every plausible mistake changes some case's answer.

    python3 make_cases.py <the task's folder> <the student's submission folder>
"""
import json
import shutil
import sys
from pathlib import Path

TASK, SUB = Path(sys.argv[1]), Path(sys.argv[2])
sys.path[:0] = [str(TASK / "verifiers")]
import scan as student  # noqa: E402
from hidden import answer  # noqa: E402

sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.cases import DOCUMENTS  # noqa: E402

# (case, the student's document, the file's name, prompt)
CASES = [
    ("001", 1, "reminder.txt",
     "A vendor sent us this reminder and our mail filter flagged it as possibly carrying invisible characters. Can you go through it and tell me exactly what's hidden in there and where?"),
    ("002", 2, "access.py",
     "Reviewing a pull request and this file looks off, like the code doesn't match what it shows. Could you check it for invisible or direction-changing characters and list every one?"),
    ("003", 3, "review_task.txt",
     "We feed customer reviews to an LLM summarizer and I'm worried about prompt injection. Can you check the attached review task for hidden characters and, if anything is smuggled in, decode it for me?"),
    ("004", 4, "email.txt",
     "Pretty sure this email is phishing, the brand names look slightly off to me. Can you find every hidden or look-alike character in it?"),
    ("005", 6, "team_update.txt",
     "Got this team update from a supposed security team. Before I forward it, can you list every hidden character in it, with line and column, and anything spelled out in invisible tag characters?"),
]

# The student's document 4 read like a test sheet ("The Greek word ... stays as it is"): case 004 is a phishing email
# carrying the same tests (look-alikes in brand names, real Russian and Greek words, a hyphen ending a word).
TEXTS = {number: document.text for number, document in DOCUMENTS.items()}
TEXTS[4] = (
    "Dear customer,\n"
    "We detected an unusual sign-in to your PаyPal account. To keep it active, confirm your details at"
    " pаypal.com/verify and relink your Gооgle account within 24 hours.\n"
    "Служба поддержки"
    " клиентов — Customer Support\n"
    "Νίκος Παπαδόπουλος,"
    " Μicrosoft-Партнёр security desk"
)

for case, number, name, prompt in CASES:
    folder = TASK / "use-cases/files" / case
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    (folder / name).write_bytes(TEXTS[number].encode("utf-8"))
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of hidden-unicode-scan: {DOCUMENTS[number].tests}."""

from hidden import answer, check_answer

NAME = "{name}"
EXPECTED = answer("{case}", NAME)


def check(run):
    return check_answer(run, "{case}", NAME)
''', encoding="utf-8")
    print(case, answer(case, name))


def mistaken(lines, mistake):
    """The answer with one plausible mistake."""
    kind, mixed_words = student.kind, student.mixed_words
    if mistake == "homoglyphs in every word":
        student.mixed_words = lambda line: [True] * len(line)
    if mistake == "skip joiners inside emoji":
        student.kind = lambda char, mixed: None if char == "‍" else kind(char, mixed)
    if mistake == "skip the byte order mark":
        student.kind = lambda char, mixed: None if char == "﻿" else kind(char, mixed)
    if mistake == "skip tags inside emoji":
        student.kind = lambda char, mixed: None if "\U000e0000" <= char <= "\U000e007f" and char not in "".join(chr(0xE0000 + ord(c)) for c in "reply YES onlyhi") else kind(char, mixed)
    if mistake == "word ends only at spaces":
        student.mixed_words = lambda line: [any(c.isascii() and c.isalpha() for c in word) for word in line.split(" ") for _ in word + " "][:len(line)]
    try:
        if mistake == "columns in UTF-16 units":
            findings, messages = student.scan(lines)
            findings = [(n, len(lines[n - 1][:col - 1].encode("utf-16-le")) // 2 + 1, cp, cat) for n, col, cp, cat in findings]
        else:
            findings, messages = student.scan(lines)
    finally:
        student.kind, student.mixed_words = kind, mixed_words
    out = [f"{line}:{column} {codepoint} {category}" for line, column, codepoint, category in findings]
    return [*out, *[f"Message: {message}" for message in messages]] or ["none"]


for mistake in ("homoglyphs in every word", "skip joiners inside emoji", "skip the byte order mark",
                "skip tags inside emoji", "word ends only at spaces", "columns in UTF-16 units"):
    changed = [case for case, number, name, _ in CASES
               if mistaken(TEXTS[number].split("\n"), mistake) != answer(case, name)]
    print(f"{mistake}: changes cases {changed}")
    assert changed, mistake
for cache in (TASK / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
