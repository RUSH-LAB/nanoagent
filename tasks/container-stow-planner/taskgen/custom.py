"""Random drafts in the student's case shape for the misreadings its generator never isolates (the centreline
neighbours, anywhere above). Run from the repo root with .venv/bin/python."""

from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import profile, swaps  # noqa: E402
from contract import Container, Kind, Placement, Slot, PinnedStowageOutput  # noqa: E402
from verifier.rules import broken_rules  # noqa: E402


def random_case(rng):
    shape = rng.choice([(3, 1, 1, 1), (3, 2, 1, 0), (2, 2, 1, 1), (1, 2, 2, 1), (3, 1, 2, 0)])
    shape = list(shape)
    rng.shuffle(shape)
    kinds = [Kind.REEFER, Kind.HAZMAT] + [Kind.DRY] * 4
    rng.shuffle(kinds)
    containers, draft = [], []
    for stack, height in zip((1, 2, 3, 4), shape):
        for tier in range(1, height + 1):
            i = len(draft)
            containers.append(Container(f"C{i + 1}", rng.randint(14, 30), kinds[i], rng.randint(1, 4)))
            draft.append(Placement(f"C{i + 1}", stack, tier))
    plugs = {(p.stack, p.tier) for p, c in zip(draft, containers) if c.kind is Kind.REEFER}
    plugs |= {(rng.randint(1, 4), rng.randint(1, 3)) for _ in range(2)}
    box = {c.id: c for c in containers}
    weights = [sum(box[p.container].weight for p in draft if p.stack == k) for k in (1, 2, 3, 4)]
    case = PinnedStowageOutput(0, containers, [Slot(*s) for s in sorted(plugs)],
                               max(weights) + rng.randint(-4, 6),
                               abs(weights[0] + weights[1] - weights[2] - weights[3]) + rng.randint(-6, 6),
                               [], draft, [])
    return case


def search(mistake, seed=0, tries=20000):
    rng = random.Random(seed)
    for _ in range(tries):
        case = random_case(rng)
        if not broken_rules(case, case.draft):
            continue
        right, caught = profile(case)
        if 1 <= len(right) <= 3 and mistake in caught:
            return case, right, caught
    return None


if __name__ == "__main__":
    for mistake in ("centreline_apart", "directly_above"):
        found = search(mistake)
        print(mistake, found)
    _ = swaps
