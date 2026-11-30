"""The two tools: get_universe (what the agent sees) and pin_optimum (the answer key, out of its sight)."""

from pathlib import Path

from contract import AllocateInput, Candidate, PinOutput, Status, UniverseOutput
from plugin import rules
from plugin.data import CASES


def get_universe(given: AllocateInput, workspace: Path) -> UniverseOutput:
    case = CASES[given.case.value]
    return UniverseOutput(
        case=given.case,
        max_position=case["max_position"],
        max_sector=case["max_sector"],
        min_cash=case["min_cash"],
        universe=[Candidate(**row) for row in case["universe"]],
    )


def pin_optimum(given: AllocateInput, workspace: Path) -> PinOutput:
    case = CASES[given.case.value]
    answer = rules.best(case)
    return PinOutput(
        case=given.case,
        status=Status.OK if answer else Status.INVALID_INPUT,
        max_position=case["max_position"],
        max_sector=case["max_sector"],
        min_cash=case["min_cash"],
        universe=[Candidate(**row) for row in case["universe"]],
        best_objective=answer[2] if answer else None,
    )
