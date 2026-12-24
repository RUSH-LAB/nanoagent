"""The two tools: get_trades (what the agent sees) and pin_replay (the answer key, out of its sight)."""

from pathlib import Path

from contract import PinOutput, ReplayInput, ReplayOutput, Status, Trade, TradesOutput
from plugin import rules
from plugin.data import CASES


def get_trades(given: ReplayInput, workspace: Path) -> TradesOutput:
    case = CASES[given.case.value]
    return TradesOutput(
        case=given.case,
        initial_cash=case["initial_cash"],
        final_prices=dict(case["final_prices"]),
        trades=[Trade(**trade) for trade in case["trades"]],
    )


def pin_replay(given: ReplayInput, workspace: Path) -> PinOutput:
    answer = rules.replay(CASES[given.case.value])
    answer["status"] = Status(answer["status"])
    return PinOutput(case=given.case, expected=ReplayOutput(case=given.case, **answer))
