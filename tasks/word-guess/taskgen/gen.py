"""Build word-guess: the student's verifier rules.py (replay, marks) copied into verifiers/ with the contract's Mark and
Status enums, the developer's allowed-word list (the student's words.txt) attached to each case, and per case a
verifier holding the hidden word and the guesses the message gives (the student's four bundled games and one lost
game). An independent replay with a switch per plausible mistake checks every verifier and that each mistake changes
some case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import importlib
import json
import shutil
import sys
from pathlib import Path

TASK = "word-guess"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
DATA = SUB / "src/plugin/data"
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
(OUT / "verifiers/contract.py").write_text('''"""The two enums of the student's contract that rules.py uses."""

from enum import Enum


class Mark(str, Enum):
    HIT = "HIT"
    NEAR = "NEAR"
    MISS = "MISS"


class Status(str, Enum):
    SCORED = "scored"
    INVALID = "invalid"
    UNPLAYED = "unplayed"
''', encoding="utf-8")
WORDS = DATA.joinpath("words.txt").read_text(encoding="utf-8").split()
game = {name: json.loads((DATA / f"games/{name}.json").read_text(encoding="utf-8")) for name in ("plant", "crane", "creep", "hotel")}
CASES = {
    "001": ("plant", game["plant"]["guesses"],
            "I'm writing tests for the word game I'm building and need the expected tiles for one game. The hidden word is plant, "
            "and the guesses were typed in this order: alarm, xqzvy, plan, slant, giant, blank, plane, PLANT, plant. My allowed "
            "word list is attached. What should each guess show, was the game won, and in how many attempts?"),
    "002": ("crane", game["crane"]["guesses"],
            "Can you referee this test game for my word-guess app? Hidden word crane. Guesses, exactly as typed: Llama, TRACE, "
            "cRaNe, zzzzz, crane. The dictionary file the app uses is attached. I want each guess's marks, whether it was "
            "solved and the attempt count."),
    "003": ("creep", game["creep"]["guesses"],
            "Repeated letters are where my scoring code keeps breaking, so I need a reference. Secret word: creep. Guesses in "
            "order: eight, geese, crepe, sweep, creed, cheep, creep. Word list attached. What does each guess get, and how did "
            "the game end?"),
    "004": ("hotel", game["hotel"]["guesses"],
            "One more fixture for the game's test suite: the word is hotel and the player typed llama, hello, hotel, crane. "
            "The allowed words are in the attached list. Expected tiles for each guess, solved or not, and attempts used?"),
    "005": ("sheep", ["steep", "geese", "shpee", "Sleep", "sweep", "cheep", "shelf", "sheep", "qq"],
            "Last test game, the one where the player runs out of tries. Hidden word is sheep. The guesses were steep, geese, "
            "shpee, Sleep, sweep, cheep, shelf, sheep and qq, in that order. The word list is attached. What should each guess "
            "show, and what's the final result?"),
}
for n, (answer, guesses, prompt) in CASES.items():
    assert all(word in prompt for word in guesses), n
VERIFIER = '''"""Use case {n} of word-guess: the game the message gives, hidden word {answer}."""

from referee import check_game, expected_lines

ANSWER = "{answer}"
GUESSES = {guesses!r}
EXPECTED = expected_lines("{n}", ANSWER, GUESSES)


def check(run):
    return check_game(run, "{n}", ANSWER, GUESSES)
'''
for old in (OUT / "use-cases").glob("files/*"):
    shutil.rmtree(old)
for n, (answer, guesses, prompt) in CASES.items():
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    shutil.copy(DATA / "words.txt", folder / "words.txt")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"words.txt": f"use-cases/files/{n}/words.txt"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, answer=answer, guesses=guesses), encoding="utf-8")

sys.path.insert(0, str(OUT / "verifiers"))
referee = importlib.import_module("referee")


def replay(answer, guesses, mistake=None):
    """The answer lines by an independent replay; ``mistake`` switches one plausible error on."""
    lines, attempts, solved = [], 0, False
    for number, guess in enumerate(guesses, 1):
        word = guess if mistake == "case-sensitive" else guess.lower()
        valid = len(guess) == 5 and guess.isascii() and guess.isalpha() and word in WORDS
        over = (solved and mistake != "play-on-after-win") or (attempts >= 6 and mistake != "no-attempt-limit")
        if over and not (mistake == "junk-after-end-invalid" and not valid):
            lines.append(f"Guess {number}: unplayed")
            continue
        if not valid:
            lines.append(f"Guess {number}: invalid")
            attempts += mistake == "invalid-uses-attempt"
            continue
        attempts += 1
        if mistake == "near-if-anywhere":
            marks = ["HIT" if word[i] == answer[i] else "NEAR" if word[i] in answer else "MISS" for i in range(5)]
        elif mistake == "one-pass":
            left, marks = list(answer), []
            for i in range(5):
                if word[i] == answer[i]:
                    marks.append("HIT")
                    if word[i] in left:
                        left.remove(word[i])
                elif word[i] in left:
                    marks.append("NEAR")
                    left.remove(word[i])
                else:
                    marks.append("MISS")
        else:
            left = [answer[i] for i in range(5) if word[i] != answer[i]]
            marks = []
            for i in range(5):
                if word[i] == answer[i]:
                    marks.append("HIT")
                elif word[i] in left:
                    marks.append("NEAR")
                    left.remove(word[i])
                else:
                    marks.append("MISS")
        lines.append(f"Guess {number}: {' '.join(marks)}")
        solved = solved or word == answer
    return [*lines, f"Solved: {'yes' if solved else 'no'}", f"Attempts: {attempts}"]


for n, (answer, guesses, _) in CASES.items():
    assert replay(answer, guesses) == referee.expected_lines(n, answer, guesses), n
    print(n, answer, referee.expected_lines(n, answer, guesses))
print("the independent replay agrees with the student's rules on every case")
MISTAKES = ["near-if-anywhere", "one-pass", "case-sensitive", "invalid-uses-attempt", "junk-after-end-invalid",
            "play-on-after-win", "no-attempt-limit"]
for mistake in MISTAKES:
    hits = [n for n, (answer, guesses, _) in CASES.items() if replay(answer, guesses, mistake) != replay(answer, guesses)]
    print(f"{mistake:24} caught by {', '.join(hits) or 'NONE'}")
    assert hits, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
