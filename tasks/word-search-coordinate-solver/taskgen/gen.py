"""Builds tasks/word-search-coordinate-solver. Run from the worktree: python3 gen.py

Each case is a teacher's word search printout: a title, the grid as spaced capital letters and the WORD BANK. The words
are placed here (some at fixed cells, the rest at seeded positions) in every direction, then the grid is filled with
seeded letters. Traps: words written backwards and diagonally, a bank word the grid lacks, a word placed twice, a word
placed twice from the same cell, palindromes that read both ways. The student's verifier/rules.py, copied unchanged with
its contract types, gives every answer. Then checks every plausible mistake changes some case's answer."""

import importlib
import json
import random
import shutil
import string
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/word-search-coordinate-solver"
OUT = Path.cwd() / "tasks/word-search-coordinate-solver"
STEP = {"N": (-1, 0), "NE": (-1, 1), "E": (0, 1), "SE": (1, 1), "S": (1, 0), "SW": (1, -1), "W": (0, -1),
        "NW": (-1, -1)}

# case -> (file, title, size, placements: (word, direction) or (word, direction, row, column), missing words,
#          word bank order, prompt)
CASES = {
    "001": ("ocean_animals.txt", "OCEAN ANIMALS", 10,
            [("WHALE", "E"), ("OCTOPUS", "S"), ("CRAB", "W"), ("SQUID", "N"), ("SEAL", "SE"), ("TUNA", "NW"),
             ("EEL", "SW"), ("SHRIMP", "NE")],
            ["STARFISH"], ["WHALE", "OCTOPUS", "STARFISH", "CRAB", "SQUID", "SEAL", "TUNA", "EEL", "SHRIMP"],
            "I made this word search for my second graders and need an answer key. For each word in the bank, "
            "where does it start and end, and which way does it run? I have a feeling the generator dropped one of "
            "the words, so tell me if any are missing."),
    "002": ("pets_puzzle.txt", "CLASSROOM PETS", 9,
            [("FROG", "E", 5, 2), ("FROG", "N", 5, 2), ("CAT", "E", 6, 1), ("CAT", "SW", 3, 9), ("DOG", "N"),
             ("FISH", "W"), ("HAMSTER", "SE"), ("BIRD", "NE"), ("MOUSE", "S")],
            [], ["CAT", "DOG", "FISH", "FROG", "HAMSTER", "BIRD", "MOUSE"],
            "Here's a word search I put together by hand for our pets unit. I know I got a little carried away and "
            "some words show up more than once. Can you make me the answer key with just one spot per word?"),
    "003": ("palindromes.txt", "WORDS THAT READ BOTH WAYS", 8,
            [("LEVEL", "W", 4, 8), ("RADAR", "S", 2, 2), ("KAYAK", "SW"), ("NOON", "NW"), ("REFER", "N"),
             ("CIVIC", "E")],
            [], ["LEVEL", "RADAR", "KAYAK", "NOON", "REFER", "CIVIC"],
            "Fun one for the spelling club: every word in this puzzle is a palindrome. I need the answer sheet with "
            "where each word starts and ends and its direction."),
    "004": ("garden_wordsearch.txt", "IN THE GARDEN", 10,
            [("SUN", "E"), ("SUNFLOWER", "S"), ("ROSE", "NE"), ("TULIP", "W"), ("DAISY", "NW"), ("LILY", "SW"),
             ("IRIS", "N"), ("SOIL", "SE")],
            ["ORCHID"], ["SUN", "SUNFLOWER", "ROSE", "TULIP", "DAISY", "LILY", "IRIS", "SOIL", "ORCHID"],
            "Answer key please for the attached garden word search. Start cell, end cell and direction for each "
            "bank word, and flag anything that isn't actually in the grid."),
    "005": ("states_15x15.txt", "FIND THE STATES", 15,
            [("TEXAS", "E"), ("OHIO", "W"), ("UTAH", "S"), ("IOWA", "N"), ("MAINE", "SE"), ("IDAHO", "NW"),
             ("NEVADA", "SW"), ("OREGON", "NE"), ("KANSAS", "W"), ("ALASKA", "S"), ("HAWAII", "E"),
             ("FLORIDA", "N")],
            [], ["ALASKA", "FLORIDA", "HAWAII", "IDAHO", "IOWA", "KANSAS", "MAINE", "NEVADA", "OHIO", "OREGON",
                 "TEXAS", "UTAH"],
            "My students are doing the attached states word search for homework tomorrow. Could you work out the "
            "answer key? I want the row and column where each state begins and ends, counting from the top left, "
            "and the direction."),
}
VERIFIER = '''"""Use case {n} of word-search-coordinate-solver: {title}."""

from wordsearch import check as check_answer
from wordsearch import solve

EXPECTED = solve("{n}", "{file}")


def check(run):
    return check_answer(run, EXPECTED)
'''


def cells(word, direction, row, column):
    dr, dc = STEP[direction]
    return [(row + i * dr, column + i * dc) for i in range(len(word))]


def occurrences(grid, word):
    size = len(grid)
    return [(r, c, d) for r in range(size) for c in range(size) for d in STEP
            if all(0 <= rr < size and 0 <= cc < size and grid[rr][cc] == ch
                   for (rr, cc), ch in zip(cells(word, d, r, c), word))]


def build(size, placements, missing, seed):
    rng = random.Random(seed)
    board = [[None] * size for _ in range(size)]
    for placement in placements:
        word, direction, *fixed = placement
        spots = [tuple(x - 1 for x in fixed)] if fixed else [
            (rng.randrange(size), rng.randrange(size)) for _ in range(500)]
        for row, column in spots:
            spot = cells(word, direction, row, column)
            if all(0 <= r < size and 0 <= c < size and board[r][c] in (None, ch) for (r, c), ch in zip(spot, word)):
                for (r, c), ch in zip(spot, word):
                    board[r][c] = ch
                break
        else:
            return None
    grid = ["".join(ch or rng.choice(string.ascii_uppercase) for ch in row) for row in board]
    # The fill letters must make no word occur anywhere the placed letters alone do not.
    bare = ["".join(ch or "." for ch in row) for row in board]
    if any(occurrences(grid, p[0]) != occurrences(bare, p[0]) for p in placements):
        return None
    if any(occurrences(grid, w) for w in missing):
        return None
    return grid


shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/rules.py", OUT / "verifiers/rules.py")
subprocess.run([sys.executable, str(HERE / "trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers/contract.py"), "Direction", "WordLocation", "WordSearchInput"], check=True)
shutil.copy(HERE / "wordsearch.py", OUT / "verifiers/wordsearch.py")
sys.path.insert(0, str(OUT / "verifiers"))
GRIDS = {}
for n, (file, title, size, placements, missing, bank, prompt) in CASES.items():
    for bad in ";{}[]=|<>`":
        assert bad not in prompt, (n, bad)
    assert sorted(set(bank)) == sorted({p[0] for p in placements} | set(missing)), n
    seed = next(s for s in range(10_000) if build(size, placements, missing, int(n) * 10_000 + s))
    grid = GRIDS[n] = build(size, placements, missing, int(n) * 10_000 + seed)
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    rows = [" ".join(row) for row in grid]
    bank_lines = [" ".join(f"{w:<10}" for w in bank[i:i + 4]).rstrip() for i in range(0, len(bank), 4)]
    (folder / file).write_text(f"{title}\n\nName: ____________________\n\n" + "\n".join(rows) +
                               "\n\nWORD BANK\n" + "\n".join(bank_lines) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, title=title.lower(), file=file),
                                                    encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps({
        "prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
        "files": {file: f"use-cases/files/{n}/{file}"}}, indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)


# The plausible mistakes; each must change some case's answer.
ORDER = list(STEP)


def key(grid, bank, order=ORDER, pick=min, base=1, swap=False, flip=False, normalize=False):
    lines = []
    for word in bank:
        found = [(r, c, d) for r, c, d in occurrences(grid, word)]
        if not found:
            lines.append(f"{word}: not found")
            continue
        r, c, d = pick(found, key=lambda o: (o[0], o[1], order.index(o[2])))
        (er, ec) = cells(word, d, r, c)[-1]
        if normalize and (er, ec) < (r, c):
            r, c, er, ec, d = er, ec, r, c, {"N": "S", "S": "N", "E": "W", "W": "E", "NE": "SW", "SW": "NE",
                                             "SE": "NW", "NW": "SE"}[d]
        if flip:
            d = d.translate(str.maketrans("NS", "SN"))
        if swap:
            r, c, er, ec = c, r, ec, er
        lines.append(f"{word}: row {r + base} col {c + base} to row {er + base} col {ec + base}, {d}")
    return lines


MISTAKES = {
    "rows and columns counted from 0": dict(base=0),
    "rows and columns swapped": dict(swap=True),
    "north and south swapped": dict(flip=True),
    "every word read left to right or top to bottom": dict(normalize=True),
    "the last occurrence of a repeated word": dict(pick=max),
    "directions tried across before up": dict(order=["E", "SE", "S", "SW", "W", "NW", "N", "NE"]),
}
for n, (file, *_rest) in CASES.items():
    assert key(GRIDS[n], CASES[n][5]) == importlib.import_module(f"verifier_{n}").EXPECTED, n
for mistake, settings in MISTAKES.items():
    caught = [n for n in CASES
              if key(GRIDS[n], CASES[n][5], **settings) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
