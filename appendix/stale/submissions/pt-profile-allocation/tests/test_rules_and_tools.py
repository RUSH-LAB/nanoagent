import itertools
import random

import pytest

from contract import AllocateInput, Case, Status
from plugin import IMPLEMENTATIONS, rules
from plugin.data import CASES, case
from plugin.tools import get_universe, pin_optimum


def tiny(rows, max_position, max_sector, min_cash):
    return case((max_position, max_sector, min_cash), rows)


def test_hand_computed_optimum() -> None:
    # budget 0.9: A = 0.4, B = 0.2 (Tech cap 0.6), C = 0.3 (what is left), D never (negative score)
    inp = tiny([("A", "Tech", 0.9), ("B", "Tech", 0.8), ("C", "Health", 0.5), ("D", "Health", -0.2)], 0.4, 0.6, 0.1)
    weights, cash, objective = rules.best(inp)
    assert weights == pytest.approx({"A": 0.4, "B": 0.2, "C": 0.3}) and cash == pytest.approx(0.1)
    assert objective == pytest.approx(0.4 * 0.9 + 0.2 * 0.8 + 0.3 * 0.5)  # 0.67


def brute_force(inp, step=0.05):
    """Try every allocation on a 5% grid: an independent check that the greedy fill is optimal."""
    uni = inp["universe"]
    levels = [i * step for i in range(round(inp["max_position"] / step) + 1)]
    best = 0.0
    for combo in itertools.product(levels, repeat=len(uni)):
        if sum(combo) > 1 - inp["min_cash"] + 1e-9:
            continue
        sectors = {}
        for weight, row in zip(combo, uni, strict=True):
            sectors[row["sector"]] = sectors.get(row["sector"], 0) + weight
        if any(total > inp["max_sector"] + 1e-9 for total in sectors.values()):
            continue
        best = max(best, sum(weight * row["score"] for weight, row in zip(combo, uni, strict=True)))
    return best


def test_greedy_equals_brute_force_on_random_small_cases() -> None:
    rng = random.Random(7)
    for _ in range(6):
        rows = [(f"T{i}", rng.choice(["X", "Y"]), round(rng.uniform(-0.3, 1.0), 2)) for i in range(4)]
        inp = tiny(rows, rng.choice([0.2, 0.3, 0.4]), rng.choice([0.3, 0.5, 0.6]), rng.choice([0.0, 0.1, 0.2]))
        assert rules.best(inp)[2] == pytest.approx(brute_force(inp), abs=1e-9)


def test_the_fixed_cases() -> None:
    assert rules.best(CASES["moderate"])[2] == pytest.approx(0.628)
    assert rules.best(CASES["conservative"])[2] == pytest.approx(0.456)
    assert rules.best(CASES["aggressive"])[2] == pytest.approx(0.783)
    assert rules.best(CASES["all-negative"]) == ({}, 1.0, 0.0)
    assert rules.best(CASES["bad-limits"]) is None


@pytest.mark.parametrize(
    "inp",
    [
        tiny([("A", "X", 0.5)], 0.5, 0.5, 1.2),  # cash floor above 1
        tiny([("A", "X", 0.5)], 0.5, 0.5, -0.1),
        tiny([("A", "X", 0.5), ("A", "Y", 0.4)], 0.5, 0.5, 0.0),  # duplicate ticker
        tiny([("A", "X", 0.5)], 0.0, 0.5, 0.0),  # zero cap
        tiny([("A", "X", 0.5)], 0.5, 1.5, 0.0),  # cap above 1
    ],
)
def test_invalid_limits(inp) -> None:
    assert rules.is_valid(inp) is False


def test_capacity_below_the_budget_leaves_extra_cash() -> None:
    weights, cash, _ = rules.best(tiny([("A", "X", 0.9)], 0.3, 0.3, 0.0))
    assert weights == {"A": 0.3} and cash == pytest.approx(0.7)


def test_tools() -> None:
    assert len(IMPLEMENTATIONS) == 2
    out = get_universe(AllocateInput(case=Case.MODERATE), None)
    assert (out.max_position, out.max_sector, out.min_cash) == (0.2, 0.4, 0.1) and len(out.universe) == 10
    pin = pin_optimum(AllocateInput(case=Case.MODERATE), None)
    assert pin.status == Status.OK and pin.best_objective == pytest.approx(0.628)
    bad = pin_optimum(AllocateInput(case=Case.BAD_LIMITS), None)
    assert bad.status == Status.INVALID_INPUT and bad.best_objective is None
