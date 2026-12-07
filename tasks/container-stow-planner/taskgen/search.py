"""Searches the student's stowage cases (plugin.stowage.build_case) for ones where a misread rule changes every
answer: no swap legal under the misreading is legal under the real rules. Run from the repo root with .venv/bin/python."""

import itertools
import sys
from dataclasses import replace

sys.path.insert(0, "submissions/container-stow-planner")
sys.path.insert(0, "submissions/container-stow-planner/src")

from contract import Kind, Placement  # noqa: E402
from plugin.stowage import build_case  # noqa: E402
from verifier.rules import broken_rules  # noqa: E402


def swaps(case):
    draft = case.draft
    for i, j in itertools.combinations(range(len(draft)), 2):
        names = [spot.container for spot in draft]
        names[i], names[j] = names[j], names[i]
        yield tuple(sorted((names[i], names[j]))), [Placement(n, s.stack, s.tier) for n, s in zip(names, draft)]


def mutant_broken(case, plan, mistake):
    """Whether plan breaks a rule as the misreading has it."""
    box = {item.id: item for item in case.containers}
    filled = {(s.stack, s.tier) for s in plan}
    plugs = {(s.stack, s.tier) for s in case.plugs}
    for s in plan:
        if s.tier > 1 and (s.stack, s.tier - 1) not in filled and mistake != "floating_ok":
            return True
        if box[s.container].kind is Kind.REEFER and (s.stack, s.tier) not in plugs:
            return True
    for one, other in itertools.permutations(plan, 2):
        a, b = box[one.container], box[other.container]
        above = one.stack == other.stack and one.tier > other.tier
        if mistake == "directly_above":
            above = one.stack == other.stack and one.tier == other.tier + 1
        if above:
            if mistake == "restow_reversed":
                if a.discharge_port < b.discharge_port:
                    return True
            elif a.discharge_port > b.discharge_port or (mistake == "equal_port_bad" and a.discharge_port == b.discharge_port):
                return True
            if a.weight > b.weight or (mistake == "equal_weight_bad" and a.weight == b.weight):
                return True
        if a.kind is Kind.HAZMAT and b.kind is Kind.REEFER:
            if one.stack == other.stack:
                return True
            near = abs(one.stack - other.stack) == 1
            if mistake == "centreline_apart":
                near = near and {one.stack, other.stack} != {2, 3}
            if near and (one.tier == other.tier or mistake == "any_tier_beside"):
                return True
    weights = [sum(box[s.container].weight for s in plan if s.stack == k) for k in (1, 2, 3, 4)]
    if any(w > case.stack_limit or (mistake == "limit_exclusive" and w == case.stack_limit) for w in weights):
        return True
    gap = abs(weights[0] + weights[1] - weights[2] - weights[3])
    return gap > case.balance_limit or (mistake == "limit_exclusive" and gap == case.balance_limit)


MISTAKES = ["floating_ok", "directly_above", "restow_reversed", "equal_port_bad", "equal_weight_bad",
            "centreline_apart", "any_tier_beside", "limit_exclusive"]


def profile(case):
    right = {pair for pair, plan in swaps(case) if not broken_rules(case, plan)}
    caught = []
    for mistake in MISTAKES:
        wrong = {pair for pair, plan in swaps(case) if not mutant_broken(case, plan, mistake)}
        if wrong != right:
            caught.append(mistake)
    return right, caught


if __name__ == "__main__":
    found = {}
    for seed in range(1, 4000):
        case = build_case(seed)
        right, caught = profile(case)
        if 1 <= len(right) <= 3:
            for mistake in caught:
                found.setdefault(mistake, []).append(seed)
    for mistake in MISTAKES:
        print(mistake, found.get(mistake, [])[:12])
    _ = replace
