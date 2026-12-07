"""Finds decoy sprites for caption-writer's cases: for each base sprite, random small edits until the case's
condition holds. Run from tasks/caption-writer/verifiers with the repo's .venv python."""

import random
import sys

sys.path.insert(0, ".")

from captions import COLORS, holds, _every_fact  # noqa: E402


def valid(first, second):
    return {fact for fact in _every_fact() if holds(first, *fact) and not holds(second, *fact)}


def transpose(p):
    return ["".join(p[r][c] for r in range(6)) for c in range(6)]


def vflip(p):
    return p[::-1]


def hflip(p):
    return [row[::-1] for row in p]


MISTAKES = {"transpose": transpose, "vflip": vflip, "hflip": hflip}


def misread(first, second, mistake):
    return valid(MISTAKES[mistake](first), MISTAKES[mistake](second))


def report(first, second):
    right = valid(first, second)
    print("valid:", len(right), "positive:", sum(1 for f in right if not f[0]))
    for name in MISTAKES:
        wrong = misread(first, second, name)
        print(f"  {name}: misread valid {len(wrong)}, overlap {len(wrong & right)}")
    return right


def edit(p, rng, colors):
    grid = [list(row) for row in p]
    for _ in range(rng.randint(1, 3)):
        r, c = rng.randrange(6), rng.randrange(6)
        grid[r][c] = rng.choice(colors)
    return ["".join(row) for row in grid]


def search(target, condition, colors, seed=0, tries=200000):
    rng = random.Random(seed)
    for _ in range(tries):
        decoy = edit(target, rng, colors)
        if decoy != target and valid(target, decoy) and condition(target, decoy):
            return decoy
    return None


if __name__ == "__main__":
    print(list(COLORS))
